"""Daily entry point: fetch threads -> describe new photos -> build topic graph.

Intended to run on a schedule (see README for Task Scheduler setup). After
this script finishes, the caller (scheduled wrapper) commits & pushes
data/needs-reply.md, data/needs-like.md, data/actions.md, data/topics.md,
data/photo-styles.json, data/photo-ratings.json and docs/graph.json so GitHub Pages and Muse
can read them.
"""
from __future__ import annotations

import datetime as dt
import argparse
import json
import os
import sys
import time
from pathlib import Path

from . import config, threads_client, topic_graph, vision, continuous, photo_styles, photo_ratings
from .cache import load_cache, save_cache
from .vision_retry import VisionRetry


SNAPSHOT_PATH = Path(__file__).resolve().parent.parent / "cache" / "graph-snapshot.json"


def render_outputs(threads, cache, previous_styles, previous_ratings):
    graph = topic_graph.build_topic_graph(threads)
    if (
        os.environ.get("GIT_TERMINAL_PROMPT") == "0"
        and os.environ.get("PHOTO_STYLES_PUBLISHER") != "1"
    ):
        print("Photo-style export deferred until an updated publisher wrapper starts.", flush=True)
    else:
        photo_styles.write_styles(threads, cache, previous_styles)
        print("Wrote data/photo-styles.json.", flush=True)
    if os.environ.get("GIT_TERMINAL_PROMPT") != "0" or os.environ.get("PHOTO_RATINGS_PUBLISHER") == "1":
        if photo_ratings.write_ratings(threads, cache, previous_ratings):
            print("Wrote data/photo-ratings.json.", flush=True)
    else:
        print("Photo-rating export deferred until an updated publisher wrapper starts.", flush=True)
    print(
        f"Wrote data/needs-reply.md, data/needs-like.md, data/actions.md, "
        f"data/topics.md, data/history/ and docs/graph.json "
        f"({len(graph['nodes'])} nodes, {len(graph['edges'])} edges).",
        flush=True,
    )


def main(stage: str = "all") -> int:
    if not continuous.enabled():
        return run(stage)
    try:
        return run(stage)
    except continuous.CycleFailure as exc:
        continuous.write_status(exc.code, exc.reason, retry_at=exc.retry_at)
        print(f"Cycle failed: {exc.reason}", flush=True)
        return exc.code
    except Exception as exc:
        # Unknown/schema/private-state errors fail closed without logging raw secrets.
        print(f"Cycle failed: {type(exc).__name__}; inspect configuration/private state.", flush=True)
        return 1


def run(stage: str = "all") -> int:
    mode = continuous.enabled()
    try:
        if stage != "all" and not os.environ.get("PIPELINE_RUN_ID", "").strip():
            raise ValueError("Staged runs require PIPELINE_RUN_ID")
        config.require("THREADS_ACCESS_TOKEN", config.THREADS_ACCESS_TOKEN)
        config.require("THREADS_USERNAME", config.THREADS_USERNAME)
        if stage != "graph":
            config.validate_vision()
    except (RuntimeError, ValueError) as exc:
        if mode:
            raise continuous.CycleFailure(78, "configuration") from exc
        raise
    before_outputs = continuous.live_hashes() if mode else None

    cache = load_cache()
    previous_styles = photo_styles.load_styles()
    previous_ratings = photo_ratings.load_ratings()
    snapshot = None
    if stage == "vision":
        with SNAPSHOT_PATH.open(encoding="utf-8") as source:
            snapshot = json.load(source)
        if (
            not isinstance(snapshot, dict) or snapshot.get("version") != 1
            or snapshot.get("cycle_id") != os.environ.get("CONTINUOUS_CYCLE_ID")
            or snapshot.get("run_id") != os.environ.get("PIPELINE_RUN_ID")
            or not isinstance(snapshot.get("threads"), list)
            or not all(isinstance(item, dict) for item in snapshot["threads"])
            or continuous.finite_seconds(snapshot.get("vision_deadline")) is None
        ):
            raise ValueError("Invalid graph snapshot")
        if mode:
            before_outputs = snapshot["before_outputs"]
    if stage == "graph":
        vision_duration = continuous.finite_seconds(config.VISION_RUN_TIMEOUT_SECONDS)
        vision_deadline = time.monotonic() + (vision_duration or 0)
        threads = threads_client.collect_threads_with_replies(
            config.LOOKBACK_DAYS, config.MAX_ROOT_THREADS,
        )
        if mode:
            continuous.canonical_threads(threads)
        cached_only = vision.VisionRun(stop_calls=True, deadline=vision_deadline)
        for thread in threads:
            vision.describe_images(
                list(threads_client.iter_visible_replies([thread])),
                cache, 0, state=cached_only,
            )
        continuous.atomic_json(SNAPSHOT_PATH, {
            "version": 1, "cycle_id": os.environ.get("CONTINUOUS_CYCLE_ID"),
            "run_id": os.environ.get("PIPELINE_RUN_ID"), "vision_deadline": vision_deadline,
            "threads": threads, "before_outputs": before_outputs,
        })
        render_outputs(threads, cache, previous_styles, previous_ratings)
        print("Graph ready using cached descriptions; image recognition is deferred.", flush=True)
        return 0

    state = vision.VisionRun(retry=VisionRetry() if mode else None)
    if snapshot is not None:
        state.deadline = min(state.deadline, snapshot["vision_deadline"])
    started = time.monotonic()
    if config.VISION_PROVIDER == "auto" and not config.GEMINI_API_KEY:
        print("Gemini fallback disabled: GEMINI_API_KEY is not configured.", flush=True)
    requests_made = 0
    budget = config.MAX_VISION_REQUESTS_PER_RUN
    # Keep one run state across all root/reply batches and re-fetch passes.
    stop_calls = False
    consecutive_failures = 0
    consecutive_image_fetch_failures = 0
    consecutive_non_retryable_failures = 0
    attempted_media_ids = {}
    budget_exhausted_announced = False
    seen_uncached_photo_ids = set()

    scope = (
        f"last {config.LOOKBACK_DAYS} day(s)"
        if config.MAX_ROOT_THREADS is None
        else f"last {config.LOOKBACK_DAYS} day(s), capped to {config.MAX_ROOT_THREADS} post(s)"
    )

    iterations = 1 if mode or snapshot is not None else config.MAX_ITERATIONS
    for iteration in range(1, iterations + 1):
        cache_at_iteration_start = dict(cache)
        new_recognition_needed = False

        def find_new_uncached_photos(items):
            nonlocal new_recognition_needed
            for item in items:
                for photo in threads_client.photo_items(item):
                    media_id = photo["id"]
                    if media_id not in cache and media_id not in seen_uncached_photo_ids:
                        seen_uncached_photo_ids.add(media_id)
                        new_recognition_needed = True

        print(
            f"Iteration {iteration}/{iterations}: fetching threads ({scope})...",
            flush=True,
        )
        if snapshot is not None and iteration == 1:
            threads = snapshot["threads"]
        else:
            threads = threads_client.collect_threads_with_replies(
                config.LOOKBACK_DAYS, config.MAX_ROOT_THREADS
            )
        state.description_media_ids = set(photo_ratings.eligible_photos(threads))
        state.assessment_media_ids = state.description_media_ids - {
            media_id for media_id, rating in previous_ratings.items() if photo_ratings.validate(rating)
        }
        if mode:
            continuous.canonical_threads(threads)
        print(f"Found {len(threads)} root thread(s).", flush=True)

        def persist_progress():
            # Flush to disk after every single new description, so a slow or
            # interrupted run never has to re-describe an already-processed photo.
            save_cache(cache)

        for i, thread in enumerate(threads, start=1):
            # Root post photo (vision.describe_images expects a list of media items)
            root_items = [] if topic_graph._is_hidden(thread) else [thread]
            find_new_uncached_photos(root_items)
            (
                made,
                stop_calls,
                consecutive_failures,
                consecutive_image_fetch_failures,
                consecutive_non_retryable_failures,
            ) = vision.describe_images(
                root_items,
                cache,
                budget - requests_made,
                persist_progress,
                stop_calls,
                consecutive_failures,
                consecutive_image_fetch_failures,
                consecutive_non_retryable_failures,
                attempted_media_ids=attempted_media_ids,
                state=state,
            )
            requests_made += made
            # Walk the full nested reply tree (not just top-level replies) so
            # every reply-to-a-reply photo gets described too. Newest-first, so
            # a budget/quota-limited run spends its vision requests on the most
            # recent activity (what's actually actionable soon) instead of
            # working through the backlog in arrival order and never reaching
            # the latest replies. Parsed to real datetimes (not raw string
            # comparison) since ISO 8601 strings don't sort correctly across
            # differing UTC offsets.
            def _reply_sort_key(reply: dict) -> dt.datetime:
                raw = reply.get("timestamp")
                if not raw:
                    return dt.datetime.min.replace(tzinfo=dt.timezone.utc)
                try:
                    return threads_client.parse_timestamp(raw)
                except ValueError:
                    return dt.datetime.min.replace(tzinfo=dt.timezone.utc)

            all_replies = sorted(
                threads_client.iter_visible_replies(thread.get("replies", [])) if root_items else [],
                key=_reply_sort_key,
                reverse=True,
            )
            find_new_uncached_photos(all_replies)
            (
                made,
                stop_calls,
                consecutive_failures,
                consecutive_image_fetch_failures,
                consecutive_non_retryable_failures,
            ) = vision.describe_images(
                all_replies,
                cache,
                budget - requests_made,
                persist_progress,
                stop_calls,
                consecutive_failures,
                consecutive_image_fetch_failures,
                consecutive_non_retryable_failures,
                attempted_media_ids=attempted_media_ids,
                state=state,
            )
            requests_made += made
            print(
                f"[{i}/{len(threads)}] thread {thread['id']}: "
                f"{len(all_replies)} replies processed "
                f"({requests_made} Gemini, {state.local_requests} local requests so far)",
                flush=True,
            )
            if requests_made >= budget and not budget_exhausted_announced:
                print(
                    "Gemini request budget exhausted; local vision can continue "
                    "if enabled and within its own budget.",
                    flush=True,
                )
                budget_exhausted_announced = True
            # Deliberately do NOT break when the budget is exhausted or
            # stop_calls is True: describe_images() must still be called for
            # every remaining thread so photo_descriptions gets set (even if
            # only to pending placeholders) -- otherwise topic_graph.py would
            # see a *missing* key for unvisited threads (which it treats as "no
            # photos at all", not "pending"), silently dropping their photos
            # and misfiling photo replies into needs-like.md. Once either
            # condition holds, each remaining describe_images() call is a cheap
            # no-network walk (see vision.py), so looping on is fine.

        save_cache(cache)
        if time.monotonic() >= state.deadline:
            print("Vision run time limit reached; remaining photos left pending.", flush=True)
            break
        if cache != cache_at_iteration_start:
            new_recognition_needed = True
        if not new_recognition_needed:
            print("No new image recognition needed; stopping.", flush=True)
            break
        if iteration < iterations:
            print("New image recognition work found; fetching again for new photos.", flush=True)
        else:
            print(
                f"Reached the {iterations}-iteration limit; "
                "remaining new photos will be picked up on the next run.",
                flush=True,
            )

    print(
        f"Vision summary: {state.local_requests} local, {requests_made} Gemini requests; "
        f"{len(state.cache_hits)} cache hits, {len(state.pending)} pending; "
        f"{time.monotonic() - started:.1f}s elapsed.",
        flush=True,
    )

    render_outputs(threads, cache, previous_styles, previous_ratings)
    if mode:
        media_ids = {
            photo["id"]
            for item in threads_client.iter_visible_replies(threads)
            for photo in threads_client.photo_items(item)
        }
        state.retry.prune(media_ids)
        continuous.write_status(
            0, "success", live_changed=continuous.live_hashes() != before_outputs,
            eligible_unattempted=bool(state.eligible_unattempted),
        )
    if stage == "vision":
        SNAPSHOT_PATH.unlink()
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("all", "graph", "vision"), default="all")
    sys.exit(main(parser.parse_args().stage))
