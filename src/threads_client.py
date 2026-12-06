"""Thin client for the Meta Threads API (graph.threads.net).

Fetches the authenticated user's recent root posts and, for each, the full
reply tree via the `conversation` edge. Collects every photo (root + replies)
so the vision step can describe them instead of Muse pulling raw images.

Reference: https://developers.facebook.com/docs/threads
API surfaces occasionally change; verify field names against current docs if
requests start failing with "Unknown field" errors.
"""
from __future__ import annotations

import datetime as dt
import time
from typing import Iterable

import requests

from . import config, threads_auth, continuous

BASE_URL = "https://graph.threads.net/v1.0"

ROOT_FIELDS = (
    "id,text,timestamp,media_type,media_url,permalink,shortcode,"
    "children{id,media_type,media_url}"
)
REPLY_FIELDS = (
    "id,text,timestamp,media_type,media_url,username,permalink,root_post{id},"
    "replied_to{id},children{id,media_type,media_url},hide_status,is_liked"
)


def _get(path: str, params: dict, *, deadline: float | None = None) -> dict:
    # Auto-refreshes the long-lived token when it's close to expiring.
    # Sent as a header (not a query param) so it can never leak into an
    # exception message that embeds the request URL.
    token = threads_auth.get_valid_access_token(**({"deadline": deadline} if deadline is not None else {}))
    headers = {"Authorization": f"Bearer {token}"}
    timeout = 30 if deadline is None else min(30, deadline - time.monotonic())
    if timeout <= 0:
        raise TimeoutError("Threads discovery deadline exceeded")
    try:
        resp = requests.get(f"{BASE_URL}/{path}", params=params, headers=headers, timeout=timeout)
    except (requests.Timeout, requests.ConnectionError) as exc:
        if continuous.enabled():
            raise continuous.CycleFailure(75, "threads_network") from exc
        raise
    if continuous.enabled():
        continuous.check_threads_response(resp)
    resp.raise_for_status()
    data = resp.json()
    if (
        not isinstance(data, dict) or not isinstance(data.get("data"), list)
        or any(not isinstance(item, dict) for item in data["data"])
        or ("paging" in data and not isinstance(data["paging"], dict))
    ):
        raise continuous.CycleFailure(1, "threads_schema")
    return data


def _paginate(path: str, params: dict, *, deadline: float | None = None) -> Iterable[dict]:
    next_params = dict(params)
    next_path = path
    # Initial fields/limit can distinguish the same path from its continuation.
    visited = {path} if not params else set()
    while True:
        if deadline is not None and time.monotonic() >= deadline:
            raise TimeoutError("Threads discovery deadline exceeded")
        data = _get(next_path, next_params, **({"deadline": deadline} if deadline is not None else {}))
        if deadline is not None and time.monotonic() >= deadline:
            raise TimeoutError("Threads discovery deadline exceeded")
        yield from data.get("data", [])
        next_url = data.get("paging", {}).get("next")
        if next_url is not None and (
            not isinstance(next_url, str) or not next_url.strip()
        ):
            raise continuous.CycleFailure(1, "threads_schema")
        if not next_url:
            break
        # Subsequent pages are full URLs; strip the base so _get can reuse it.
        next_path = next_url.replace(f"{BASE_URL}/", "")
        if next_path in visited:
            raise continuous.CycleFailure(1, "threads_schema")
        visited.add(next_path)
        next_params = {}


def parse_timestamp(raw: str) -> dt.datetime:
    """Parses a Threads API timestamp (ISO 8601, e.g. with a trailing 'Z')
    into a timezone-aware datetime, so callers can compare/sort by actual
    chronological order rather than raw string order (which breaks across
    differing UTC offsets)."""
    parsed = dt.datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    return parsed


def _resolve_hard_cutoff() -> dt.datetime | None:
    raw = config.HARD_CUTOFF_DATE
    if not raw:
        return None
    return parse_timestamp(raw)


def get_recent_root_threads(
    lookback_days: int = config.LOOKBACK_DAYS, max_threads: int | None = None
) -> list[dict]:
    """Returns the user's own root posts from the last `lookback_days` days.

    If `max_threads` is set, stops after collecting that many (posts are
    returned newest-first, so this caps to the N most recent posts) --
    useful for quick/manual test runs without scanning everything.

    If `HARD_CUTOFF_DATE` is set, it acts as an absolute floor on top of
    `lookback_days`: posts older than it are never scanned, even if
    `lookback_days` would otherwise include them.
    """
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=lookback_days)
    hard_cutoff = _resolve_hard_cutoff()
    if hard_cutoff is not None and hard_cutoff > cutoff:
        cutoff = hard_cutoff
    posts = []
    for post in _paginate("me/threads", {"fields": ROOT_FIELDS, "limit": 25}):
        ts = parse_timestamp(post["timestamp"])
        if ts < cutoff:
            break  # me/threads is returned newest-first
        posts.append(post)
        if max_threads is not None and len(posts) >= max_threads:
            break
    return posts


def get_conversation(thread_id: str, *, deadline: float | None = None) -> list[dict]:
    """Returns every reply (flattened, in API order) under a root thread,
    including photos. Each item carries `replied_to` (immediate parent media
    ID) so callers can reconstruct the actual reply tree -- see
    `_nest_replies`.
    """
    return list(_paginate(
        f"{thread_id}/conversation", {"fields": REPLY_FIELDS, "limit": 50},
        **({"deadline": deadline} if deadline is not None else {}),
    ))


def _nest_replies(root_id: str, flat_replies: list[dict]) -> list[dict]:
    """Rebuilds the real reply-to-reply tree from the Threads API's flat
    `conversation` list, using each reply's `replied_to` (immediate parent).

    Without this, every reply looks like a flat, independent response to the
    root post -- losing which replies are actually nested under another
    reply (e.g. the thread owner replying to a specific commenter).
    """
    by_id = {reply["id"]: reply for reply in flat_replies}
    from .topic_graph import _is_hidden

    checked = set()
    for media_id in by_id:
        chain = set()
        parent = media_id
        while parent in by_id and parent != root_id and parent not in checked:
            if _is_hidden(by_id[parent]):
                break
            if parent in chain:
                raise continuous.CycleFailure(1, "threads_schema")
            chain.add(parent)
            parent = (by_id[parent].get("replied_to") or {}).get("id")
        checked.update(chain)
    for reply in by_id.values():
        reply.setdefault("replies", [])

    top_level = []
    for reply in by_id.values():
        parent_id = (reply.get("replied_to") or {}).get("id")
        if parent_id and parent_id != root_id and parent_id in by_id:
            by_id[parent_id]["replies"].append(reply)
        else:
            # Parent is the root post itself (or unknown/missing) -> top-level.
            top_level.append(reply)
    return top_level


def _valid_carousel_child(child: object) -> bool:
    return (
        isinstance(child, dict) and isinstance(child.get("id"), str) and bool(child["id"])
        and isinstance(child.get("media_type"), str) and child["media_type"] in {"IMAGE", "VIDEO"}
    )


def get_reply_tree(thread_id: str, *, deadline: float | None = None) -> list[dict]:
    from .topic_graph import _is_hidden

    kwargs = {"deadline": deadline} if deadline is not None else {}
    replies = _nest_replies(thread_id, get_conversation(thread_id, **kwargs))

    def complete_children(items):
        for item in items:
            if _is_hidden(item):
                continue
            children = item.get("children")
            if item.get("media_type") == "CAROUSEL_ALBUM" and isinstance(children, dict):
                data = children.get("data")
                if "data" in children and (
                    not isinstance(data, list) or any(not _valid_carousel_child(child) for child in data)
                ):
                    raise continuous.CycleFailure(1, "threads_schema")
                paging = children.get("paging", {})
                next_url = paging.get("next") if isinstance(paging, dict) else None
                if isinstance(data, list):
                    continued = isinstance(next_url, str) and bool(next_url.strip())
                    extra = list(_paginate(next_url.replace(f"{BASE_URL}/", ""), {}, **kwargs)) if continued else []
                    if any(not _valid_carousel_child(child) for child in extra):
                        raise continuous.CycleFailure(1, "threads_schema")
                    unique = {}
                    for child in data + extra:
                        unique.setdefault(child["id"], child)
                    item["children"] = {
                        **children, "data": list(unique.values()),
                        **({"paging": {}} if continued else {}),
                    }
            complete_children(item.get("replies", []))

    complete_children(replies)
    return replies


def iter_replies(replies: list[dict]):
    """Depth-first walk over a nested reply tree (see `_nest_replies`),
    yielding every reply dict regardless of nesting depth. Used by callers
    (vision description, counting) that need every reply, not just top-level
    ones.
    """
    for reply in replies:
        yield reply
        yield from iter_replies(reply.get("replies", []))


def iter_visible_replies(replies: list[dict]):
    """Depth-first walk excluding hidden replies and their descendants."""
    from .topic_graph import _is_hidden

    for reply in replies:
        if _is_hidden(reply):
            continue
        yield reply
        yield from iter_visible_replies(reply.get("replies", []))


def photo_discovery_complete(item: dict) -> bool:
    if (
        not isinstance(item.get("id"), str) or not item["id"]
        or not isinstance(item.get("media_type"), str)
        or item["media_type"] not in {"IMAGE", "VIDEO", "CAROUSEL_ALBUM", "TEXT_POST", "AUDIO"}
    ):
        return False
    if item["media_type"] != "CAROUSEL_ALBUM":
        return True
    children = item.get("children")
    photos = children.get("data") if isinstance(children, dict) else None
    paging = children.get("paging", {}) if isinstance(children, dict) else None
    return (
        isinstance(photos, list) and bool(photos) and isinstance(paging, dict) and paging.get("next") is None
        and all(_valid_carousel_child(child) for child in photos)
    )


def photo_items(item: dict) -> list[dict]:
    """Returns every actual photo inside this thread/reply as its own
    {id, media_url} dict.

    A plain IMAGE is a single photo. A CAROUSEL_ALBUM's own media_url is only
    its *cover* image -- the rest of its photos live in `children` (fetched
    via ROOT_FIELDS/REPLY_FIELDS) and must be described individually, or
    they're silently missed entirely.
    """
    media_type = item.get("media_type")
    if media_type == "IMAGE":
        return [{"id": item["id"], "media_url": item.get("media_url")}]
    if media_type == "CAROUSEL_ALBUM":
        children = (item.get("children") or {}).get("data", [])
        # Mirror the plain-IMAGE branch above: always surface a child that's
        # an IMAGE, even with a missing media_url, rather than filtering it
        # out. describe_image() turns a missing URL into a harmless, never-
        # cached "(description unavailable: ...)" placeholder (see
        # ImageFetchError / _is_outage_signal in vision.py); silently
        # dropping it here instead would leave photo_descriptions shorter
        # than the real photo count, or unset entirely if every child lacks
        # a URL, both of which topic_graph.py misreads as "no photo at all".
        return [
            {"id": child["id"], "media_url": child.get("media_url")}
            for child in children
            if child.get("media_type") == "IMAGE"
        ]
    return []


def collect_threads_with_replies(
    lookback_days: int = config.LOOKBACK_DAYS, max_threads: int | None = None
) -> list[dict]:
    """Returns root posts, each annotated with its nested reply tree
    (`replies`, where each reply may itself have nested `replies`)."""
    roots = get_recent_root_threads(lookback_days, max_threads)
    for root in roots:
        root["replies"] = get_reply_tree(root["id"])
    return roots
