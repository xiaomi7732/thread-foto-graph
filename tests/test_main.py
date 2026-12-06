import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src import main, continuous, topic_graph
from src.vision_retry import VisionRetry


class PublishedRatingRecognitionTests(unittest.TestCase):
    def test_missing_description_does_not_regrade_a_published_photo(self):
        from src import photo_ratings, vision
        from tests.test_photo_ratings import DESCRIPTION, assessment, photo

        for published, cached in ((True, False), (True, True), (False, False)):
            with self.subTest(published=published, cached=cached):
                old = photo_ratings.validate(assessment(**{key: 5 for key in photo_ratings.DIMENSIONS}))
                old["assessed_at"] = "2000-01-01T00:00:00Z"
                previous = {"photo": old} if published else {}
                store = {"photo": DESCRIPTION} if cached else {}
                response = Mock(status_code=200)
                response.json.return_value = {"candidates": [{
                    "finishReason": "STOP", "content": {"parts": [{"text":
                        DESCRIPTION + "\n<END_DESCRIPTION>\nAssessment:\n" + json.dumps(
                            assessment(**{key: 9 for key in photo_ratings.DIMENSIONS}),
                        )
                    }]},
                }]}
                threads = [{"id": "root", "media_type": "TEXT_POST", "replies": [photo()]}]
                with patch.object(main.config, "require"), patch.object(main.config, "validate_vision"), \
                     patch.object(main.continuous, "enabled", return_value=False), \
                     patch.multiple(main.config, VISION_PROVIDER="gemini", MAX_ITERATIONS=1,
                                    MAX_VISION_REQUESTS_PER_RUN=1, GEMINI_API_KEY="offline-test-key"), \
                     patch.object(main, "load_cache", return_value=store), patch.object(main, "save_cache"), \
                     patch.object(main.photo_styles, "load_styles", return_value={}), \
                     patch.object(main.photo_ratings, "load_ratings", return_value=previous), \
                     patch.object(main.threads_client, "collect_threads_with_replies", return_value=threads), \
                     patch.object(main, "render_outputs", side_effect=lambda items, saved, styles, old:
                                  photo_ratings.write_ratings(items, saved, old)), \
                     patch.object(continuous, "atomic_json") as write, \
                     patch.object(vision, "fetch_image", return_value=("image/jpeg", "encoded")), \
                     patch.object(vision.time, "sleep"), \
                     patch.object(vision.requests, "post", return_value=response) as post:
                    self.assertEqual(main.run(), 0)
                self.assertEqual(post.call_count, 0 if cached else 1)
                if not cached:
                    self.assertEqual("Assessment:" in json.dumps(post.call_args.kwargs["json"]), not published)
                    self.assertEqual(store["photo"]["description"], DESCRIPTION)
                    self.assertEqual(photo_ratings.from_entry(store["photo"]) is not None, not published)
                self.assertEqual(write.call_args.args[1]["ratings"]["photo"]["overall"], 5 if published else 9)


class MainIterationTests(unittest.TestCase):
    def test_rating_success_log_matches_actual_export_result(self):
        for written in (False, True):
            with self.subTest(written=written), \
                 patch.dict(os.environ, {"PHOTO_RATINGS_PUBLISHER": "1"}), \
                 patch("builtins.print") as log:
                self.export_ratings.return_value = written
                main.render_outputs(self.threads, {}, {}, {})
                messages = [call.args[0] for call in log.call_args_list]
                self.assertEqual("Wrote data/photo-ratings.json." in messages, written)

    def setUp(self):
        self.threads = [
            {"id": "thread-1", "media_type": "IMAGE", "media_url": "url-1", "replies": []}
        ]
        self.patches = [
            patch.object(main.config, "require"),
            patch.object(main.config, "LOOKBACK_DAYS", 4),
            patch.object(main.config, "MAX_ROOT_THREADS", None),
            patch.object(main.config, "MAX_VISION_REQUESTS_PER_RUN", 10),
            patch.object(main.config, "MAX_ITERATIONS", 3),
            patch.object(main.threads_client, "collect_threads_with_replies", return_value=self.threads),
            patch.object(main, "load_cache", return_value={}),
            patch.object(main, "save_cache"),
            patch.object(main.topic_graph, "build_topic_graph", return_value={"nodes": [], "edges": []}),
            patch.object(main.vision, "describe_images"),
        ]
        self.mocks = [patcher.start() for patcher in self.patches]
        self.addCleanup(self.stop_patches)
        (
            self.require,
            _,
            _,
            _,
            _,
            self.collect,
            self.load_cache,
            _,
            self.build_graph,
            self.describe,
        ) = self.mocks
        self.describe.return_value = (0, False, 0, 0, 0)
        self.enterContext(patch.object(main.photo_styles, "load_styles", return_value={}))
        self.enterContext(patch.dict(os.environ, {"PHOTO_STYLES_PUBLISHER": "1", "PIPELINE_RUN_ID": "test-run"}))
        self.export_styles = self.enterContext(patch.object(main.photo_styles, "write_styles"))
        self.enterContext(patch.object(main.photo_ratings, "load_ratings", return_value={}))
        self.export_ratings = self.enterContext(patch.object(main.photo_ratings, "write_ratings"))

    def stop_patches(self):
        for patcher in reversed(self.patches):
            patcher.stop()

    def test_refetches_and_builds_graph_from_latest_tree(self):
        latest_threads = self.threads + [
            {"id": "thread-2", "media_type": "IMAGE", "media_url": "url-2", "replies": []}
        ]
        self.collect.side_effect = [self.threads, latest_threads, latest_threads]
        self.describe.side_effect = [(1, False, 0, 0, 0)] + [(0, False, 0, 0, 0)] * 9

        self.assertEqual(main.main(), 0)

        self.assertEqual(self.collect.call_count, 3)
        self.assertEqual(self.describe.call_count, 10)
        self.build_graph.assert_called_once_with(latest_threads)
        self.export_styles.assert_called_once_with(latest_threads, {}, {})

    def test_honors_iteration_cap(self):
        main.config.MAX_ITERATIONS = 2
        second_threads = [
            {"id": "thread-2", "media_type": "IMAGE", "media_url": "url-2", "replies": []}
        ]
        self.collect.side_effect = [self.threads, second_threads]
        self.describe.side_effect = [(1, False, 0, 0, 0)] * 4

        self.assertEqual(main.main(), 0)

        self.assertEqual(self.collect.call_count, 2)
        self.assertEqual(self.describe.call_count, 4)

    def test_does_not_repeat_for_a_failed_photo_seen_again(self):
        self.collect.side_effect = [self.threads, self.threads]

        def fail_only_once_per_photo(
            items,
            cache,
            _,
            __,
            stop_calls,
            failures,
            image_failures,
            non_retryable,
            *,
            attempted_media_ids,
            state,
        ):
            photo_ids = {
                photo["id"]
                for item in items
                for photo in main.threads_client.photo_items(item)
            }
            new_photo_ids = photo_ids - attempted_media_ids.keys()
            attempted_media_ids.update({photo_id: None for photo_id in new_photo_ids})
            return (len(new_photo_ids), stop_calls, failures, image_failures, non_retryable)

        self.describe.side_effect = fail_only_once_per_photo

        self.assertEqual(main.main(), 0)

        self.assertEqual(self.collect.call_count, 2)
        self.assertEqual(self.describe.call_count, 4)
        self.assertEqual(self.describe.call_args.kwargs["attempted_media_ids"], {"thread-1": None})

    def test_stops_after_first_pass_when_no_new_recognition_is_needed(self):
        self.load_cache.return_value = {"thread-1": "cached description"}
        self.describe.side_effect = [(0, False, 0, 0, 0), (0, False, 0, 0, 0)]

        self.assertEqual(main.main(), 0)

        self.collect.assert_called_once()
        self.assertEqual(self.describe.call_count, 2)

    def test_local_only_main_does_not_require_a_gemini_key_and_shares_run_state(self):
        with patch.object(main.config, "VISION_PROVIDER", "ollama"), \
             patch.object(main.config, "GEMINI_API_KEY", ""):
            self.load_cache.return_value = {"thread-1": "cached description"}
            self.assertEqual(main.main(), 0)
        self.assertNotIn("GEMINI_API_KEY", [call.args[0] for call in self.require.call_args_list])
        states = [call.kwargs["state"] for call in self.describe.call_args_list]
        self.assertTrue(all(state is states[0] for state in states))

    def test_staged_daily_enrichment_does_not_replace_the_published_collection(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(
            main, "SNAPSHOT_PATH", Path(directory) / "snapshot.json",
        ):
            self.assertEqual(main.main("graph"), 0)
            self.collect.reset_mock()
            self.describe.reset_mock()
            self.assertEqual(main.main("vision"), 0)
        self.collect.assert_not_called()
        self.assertEqual(self.describe.call_count, 2)
        self.assertEqual(self.build_graph.call_args.args[0], self.threads)

    def test_graph_cli_can_import_malformed_vision_settings_but_validation_rejects_them(self):
        script = """
import runpy
import sys
from unittest.mock import Mock
from src import cache, config, continuous, photo_styles, threads_client, topic_graph, vision
cache.load_cache = lambda: {}
photo_styles.load_styles = lambda: {}
photo_styles.write_styles = Mock()
topic_graph.build_topic_graph = lambda threads: {"nodes": [], "edges": []}
threads_client.collect_threads_with_replies = lambda *args: [
    {"id": "photo", "media_type": "IMAGE", "media_url": "https://example.invalid/photo"}
]
continuous.atomic_json = Mock()
vision.fetch_image = Mock(side_effect=AssertionError("Graph stage attempted inference"))
sys.argv = ["src.main", "--stage", "graph"]
try:
    runpy.run_module("src.main", run_name="__main__")
except SystemExit as exc:
    assert exc.code == 0
vision.fetch_image.assert_not_called()
try:
    config.validate_vision()
except ValueError:
    pass
else:
    raise AssertionError("Malformed vision configuration was accepted")
"""
        invalid = {name: "not-a-number" for name in (
            "VISION_RUN_TIMEOUT_SECONDS", "MAX_LOCAL_VISION_REQUESTS_PER_RUN",
            "MAX_VISION_REQUESTS_PER_RUN", "OLLAMA_CONNECT_TIMEOUT_SECONDS",
            "OLLAMA_READ_TIMEOUT_SECONDS", "OLLAMA_NUM_CTX",
            "OLLAMA_MIN_AVAILABLE_MEMORY_MIB",
        )}
        result = subprocess.run(
            [sys.executable, "-c", script],
            cwd=Path(main.__file__).resolve().parent.parent,
            env={**os.environ, **invalid, "THREADS_ACCESS_TOKEN": "fixture",
                 "THREADS_USERNAME": "owner", "CONTINUOUS_CYCLE_ID": "",
                 "PIPELINE_RUN_ID": "cli-test"},
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class ContinuousMainTests(unittest.TestCase):
    def setUp(self):
        self.directory = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(self.directory)
        self.status = self.root / "cache" / "continuous-cycle.json"
        self.enterContext(patch.dict(os.environ, {"CONTINUOUS_CYCLE_ID": "current"}))
        self.enterContext(patch.dict(os.environ, {"PHOTO_STYLES_PUBLISHER": "1", "PIPELINE_RUN_ID": "test-run"}))
        self.enterContext(patch.multiple(
            main.config, THREADS_ACCESS_TOKEN="private", THREADS_USERNAME="owner",
            VISION_PROVIDER="ollama", MAX_ITERATIONS=3,
        ))
        self.enterContext(patch.object(continuous, "STATUS_PATH", self.status))
        self.enterContext(patch.object(main, "SNAPSHOT_PATH", self.root / "cache" / "graph-snapshot.json"))
        hashes = continuous.live_hashes
        self.enterContext(patch.object(continuous, "live_hashes", side_effect=lambda: hashes(self.root)))
        self.enterContext(patch.object(main, "VisionRetry", side_effect=lambda: VisionRetry(self.root / "cache" / "retry.json")))
        self.cache = {}
        self.enterContext(patch.object(main, "load_cache", return_value=self.cache))
        self.enterContext(patch.object(main, "save_cache"))
        self.enterContext(patch.object(main.photo_styles, "STYLE_PATH", self.root / "data" / "photo-styles.json"))
        self.enterContext(patch.object(main.photo_ratings, "RATINGS_PATH", self.root / "data" / "photo-ratings.json"))
        self.enterContext(patch.dict(os.environ, {"PHOTO_RATINGS_PUBLISHER": "1"}))
        paths = {
            "NEEDS_REPLY_MD_PATH": self.root / "data" / "needs-reply.md",
            "NEEDS_LIKE_MD_PATH": self.root / "data" / "needs-like.md",
            "ACTIONS_MD_PATH": self.root / "data" / "actions.md",
            "TOPICS_MD_PATH": self.root / "data" / "topics.md",
            "GRAPH_JSON_PATH": self.root / "docs" / "graph.json",
            "THREADS_DIR": self.root / "data" / "threads",
            "HISTORY_DIR": self.root / "data" / "history",
        }
        self.enterContext(patch.multiple(topic_graph, **paths))
        self.collect = self.enterContext(patch.object(main.threads_client, "collect_threads_with_replies"))
        self.collect.return_value = []

    def record(self, code=0):
        return continuous.read_status(code, "current", self.status)

    def test_one_pass_and_history_only_changes_are_quiet(self):
        self.assertEqual(main.main(), 0)
        self.assertTrue(self.record()["live_changed"])
        self.collect.assert_called_once()
        self.collect.reset_mock()
        self.assertEqual(main.main(), 0)
        self.assertFalse(self.record()["live_changed"])
        (self.root / "data" / "history" / "extra-day.md").write_text("snapshot")
        self.assertEqual(main.main(), 0)
        self.assertFalse(self.record()["live_changed"])

    def test_graph_stage_renders_cached_and_pending_nested_photos_without_vision(self):
        self.cache["cached"] = "A mountain landscape."
        self.collect.return_value = [{
            "id": "root", "text": "A mountain", "replies": [{
                "id": "reply", "username": "other", "media_type": "IMAGE",
                "media_url": "https://example.com/new.jpg", "replies": [{
                    "id": "cached", "username": "other", "media_type": "IMAGE",
                    "media_url": "https://example.com/cached.jpg",
                }],
            }],
        }]
        with patch.object(main.vision, "fetch_image") as fetch, patch.object(
            main.vision, "describe_local",
        ) as local:
            self.assertEqual(main.main("graph"), 0)
            fetch.assert_not_called()
            local.assert_not_called()
        text = (self.root / "data" / "needs-reply.md").read_text(encoding="utf-8")
        self.assertIn("A mountain landscape.", text)
        self.assertIn("photo pending", text)
        self.assertTrue(main.SNAPSHOT_PATH.exists())
        self.assertFalse(self.status.exists())

    def test_cached_watch_outs_render_identically_in_both_stages(self):
        self.cache["photo"] = (
            "Description: A mountain.\nPhoto type: Landscape.\nWatch-outs: Clipped sky."
        )
        self.collect.return_value = [{
            "id": "root", "text": "Mountain", "replies": [{
                "id": "photo", "username": "other", "media_type": "IMAGE",
                "media_url": "https://example.com/cached.jpg",
            }],
        }]
        self.assertEqual(main.main("graph"), 0)
        initial = continuous.live_hashes()
        self.assertEqual(main.main("vision"), 0)
        self.assertEqual(continuous.live_hashes(), initial)
        self.assertIn(
            "Clipped sky.",
            (self.root / "docs" / "graph.json").read_text(encoding="utf-8"),
        )

    def test_photo_walks_ignore_hidden_ancestors_and_keep_visible_siblings(self):
        self.cache["visible"] = "A mountain landscape."
        self.collect.return_value = [{
            "id": "root", "text": "Mountain", "media_type": "TEXT_POST", "replies": [{
                "id": "hidden", "media_type": "TEXT_POST", "hide_status": "HIDDEN", "replies": [{
                    "id": "album", "media_type": "CAROUSEL_ALBUM", "children": {
                        "data": [{"media_type": "IMAGE"}],
                        "paging": {"next": main.threads_client.BASE_URL + "/album/children"},
                    }, "replies": [{
                        "id": "hidden-photo", "media_type": "IMAGE", "media_url": "https://example.com/hidden",
                    }],
                }],
            }, {
                "id": "visible", "username": "other", "media_type": "IMAGE",
                "media_url": "https://example.com/visible",
            }],
        }]
        with patch.object(main.vision, "fetch_image") as fetch, \
             patch.object(main.vision, "describe_local") as local, \
             patch.object(VisionRetry, "prune") as prune:
            self.assertEqual(main.main("graph"), 0)
            prune.assert_not_called()
            self.assertEqual(main.main("all"), 0)
            prune.assert_called_once_with({"visible"})
        fetch.assert_not_called()
        local.assert_not_called()
        self.assertEqual(set(self.cache), {"visible"})
        tree = self.collect.return_value[0]["replies"]
        self.assertEqual([item["id"] for item in main.threads_client.iter_visible_replies(tree)], ["visible"])
        self.assertCountEqual(
            [item["id"] for item in main.threads_client.iter_replies(tree)],
            ["hidden", "album", "hidden-photo", "visible"],
        )
        self.assertIn(
            "A mountain landscape.",
            (self.root / "data" / "needs-reply.md").read_text(encoding="utf-8"),
        )

    def test_collection_time_counts_toward_the_vision_deadline(self):
        self.collect.return_value = [{
            "id": "root", "media_type": "IMAGE", "media_url": "https://example.com/new.jpg",
        }]
        with patch.object(main.config, "VISION_RUN_TIMEOUT_SECONDS", 20), patch.object(
            main.time, "monotonic", return_value=100,
        ):
            self.assertEqual(main.main("graph"), 0)
        with patch.object(main.time, "monotonic", return_value=200), patch.object(
            main.vision, "fetch_image",
        ) as fetch:
            self.assertEqual(main.main("vision"), 0)
            fetch.assert_not_called()
        self.assertTrue(self.record()["eligible_unattempted"])

    def test_invalid_vision_timeout_does_not_block_initial_graph_output(self):
        for duration in (float("nan"), float("inf"), -1, 0):
            with self.subTest(duration=duration), patch.object(
                main.config, "VISION_RUN_TIMEOUT_SECONDS", duration,
            ):
                self.assertEqual(main.main("graph"), 0)
                self.assertTrue((self.root / "docs" / "graph.json").exists())
                self.assertEqual(main.main("vision"), 78)

    def test_snapshot_write_failure_does_not_dirty_generated_output(self):
        with patch.object(main.continuous, "atomic_json", side_effect=OSError), patch.object(
            main.topic_graph, "build_topic_graph",
        ) as render:
            self.assertEqual(main.main("graph"), 1)
            render.assert_not_called()
        self.assertFalse((self.root / "docs" / "graph.json").exists())

    def test_vision_stage_reuses_collected_snapshot_and_preserves_graph_activity(self):
        self.collect.return_value = [{
            "id": "root", "text": "Mountain", "media_type": "IMAGE",
            "media_url": "https://example.com/new.jpg", "replies": [],
        }]
        self.assertEqual(main.main("graph"), 0)
        with patch.object(main.vision, "fetch_image", return_value=("image/jpeg", "encoded")), \
             patch.object(main.vision.LocalMemoryGuard, "ready", return_value=True), \
             patch.object(main.vision, "describe_local", return_value="A mountain landscape."):
            self.assertEqual(main.main("vision"), 0)
        self.collect.assert_called_once()
        self.assertTrue(self.record()["live_changed"])
        self.assertFalse(main.SNAPSHOT_PATH.exists())
        self.assertIn(
            "A mountain landscape.",
            (self.root / "docs" / "graph.json").read_text(encoding="utf-8"),
        )

    def test_vision_stage_rejects_snapshot_from_another_cycle_before_inference(self):
        self.assertEqual(main.main("graph"), 0)
        with patch.dict(os.environ, {"CONTINUOUS_CYCLE_ID": "different"}), \
             patch.object(main.vision, "describe_images") as describe:
            self.assertEqual(main.main("vision"), 1)
            describe.assert_not_called()
        self.collect.assert_called_once()

    def test_staged_cli_requires_a_run_identity_and_rejects_other_runs(self):
        with patch.dict(os.environ, {"PIPELINE_RUN_ID": ""}):
            self.assertEqual(main.main("graph"), 78)
            self.assertEqual(main.main("vision"), 78)
        self.collect.assert_not_called()
        self.assertEqual(main.main("graph"), 0)
        with patch.dict(os.environ, {"PIPELINE_RUN_ID": "different"}), patch.object(
            main.vision, "fetch_image",
        ) as fetch:
            self.assertEqual(main.main("vision"), 1)
            fetch.assert_not_called()

    def test_canonical_shuffled_inputs_produce_identical_live_bytes(self):
        threads = [
            {"id": "2", "timestamp": "2026-11-12T00:00:00Z", "text": "Mountain",
             "replies": [
                 {"id": "r2", "timestamp": "2026-11-12T02:00:00Z", "text": "What camera?", "username": "other"},
                 {"id": "r1", "timestamp": "bad", "text": "Thanks", "username": "other"},
             ]},
            {"id": "1", "timestamp": "2026-11-12T00:00:00Z", "text": "Landscape", "replies": []},
        ]
        self.collect.return_value = copy.deepcopy(threads)
        self.assertEqual(main.main(), 0)
        shuffled = copy.deepcopy(threads[::-1])
        shuffled[1]["replies"].reverse()
        self.collect.return_value = shuffled
        self.assertEqual(main.main(), 0)
        self.assertFalse(self.record()["live_changed"])

    def test_auth_and_transient_errors_do_not_render_or_prune(self):
        for code in (75, 78):
            self.collect.side_effect = continuous.CycleFailure(code, "test_error", 1234)
            with patch.object(main.topic_graph, "build_topic_graph") as render:
                self.assertEqual(main.main(), code)
                render.assert_not_called()
                self.assertEqual(self.record(code)["retry_at"], 1234)
            self.assertFalse((self.root / "cache" / "retry.json").exists())

    def test_memory_deferral_still_collects_and_renders_stable_pending_output(self):
        self.collect.return_value = [{
            "id": "root", "timestamp": "2026-11-17T00:00:00Z", "text": "Mountain",
            "media_type": "IMAGE", "media_url": "https://example.com/photo.jpg",
            "replies": [{"id": "reply", "username": "other", "text": "What camera?"}],
        }]
        with patch.object(main.vision, "fetch_image", return_value=("image/jpeg", "encoded")), patch.object(
            main.vision.LocalMemoryGuard, "ready", return_value=False,
        ), patch.object(main.vision, "describe_local") as local:
            self.assertEqual(main.main(), 0)
            self.assertFalse(self.record()["eligible_unattempted"])
            self.assertEqual(main.main(), 0)
            self.assertFalse(self.record()["live_changed"])
            local.assert_not_called()
        self.assertEqual(self.collect.call_count, 2)
        self.assertIn("What camera?", (self.root / "data" / "needs-reply.md").read_text(encoding="utf-8"))

    def test_invalid_config_and_corrupt_state_fail_before_rendering(self):
        with patch.object(main.config, "validate_vision", side_effect=ValueError):
            self.assertEqual(main.main(), 78)
        self.status.unlink()
        path = self.root / "cache" / "retry.json"
        path.write_text("{bad")
        self.assertEqual(main.main(), 1)
        self.assertFalse(self.status.exists())

    def test_corrupt_public_style_index_stops_before_collection_and_rendering(self):
        path = self.root / "data" / "photo-styles.json"
        path.parent.mkdir()
        path.write_text('{"version":1,"styles":{"photo":null}}')
        self.assertEqual(main.main(), 1)
        self.collect.assert_not_called()
        self.assertFalse((self.root / "docs" / "graph.json").exists())

    def test_corrupt_public_rating_index_stops_before_collection_and_rendering(self):
        path = self.root / "data" / "photo-ratings.json"
        path.parent.mkdir()
        path.write_text('{"version":1,"ratings":{"photo":null}}')
        self.assertEqual(main.main(), 1)
        self.collect.assert_not_called()
        self.assertFalse((self.root / "docs" / "graph.json").exists())

    def test_legacy_wrapper_defers_rating_index_until_capability_is_present(self):
        path = self.root / "data" / "photo-ratings.json"
        path.parent.mkdir()
        path.write_bytes(b'{"version": 1, "ratings": {}}\n')
        before = path.read_bytes()
        with patch.dict(os.environ, {"GIT_TERMINAL_PROMPT": "0", "PHOTO_RATINGS_PUBLISHER": ""}):
            self.assertEqual(main.main(), 0)
            self.assertEqual(path.read_bytes(), before)
        self.assertEqual(main.main(), 0)
        self.assertNotEqual(path.read_bytes(), before)

    def test_only_visible_reply_photos_are_requested_for_assessment(self):
        self.collect.return_value = [{
            "id": "root", "media_type": "IMAGE", "media_url": "https://example.com/root",
            "replies": [
                {"id": "visible", "media_type": "IMAGE", "media_url": "https://example.com/visible"},
                {"id": "hidden", "hide_status": "HIDDEN", "replies": [
                    {"id": "hidden-child", "media_type": "IMAGE"},
                ]},
            ],
        }]
        requested = []
        def describe(items, cache, budget, *args, state=None, **kwargs):
            requested.append(set(state.assessment_media_ids))
            return (0, False, 0, 0, 0)
        with patch.object(main.vision, "describe_images", side_effect=describe):
            self.assertEqual(main.main(), 0)
        self.assertTrue(requested)
        self.assertTrue(all(ids == {"visible"} for ids in requested))

    def test_legacy_auto_updating_wrapper_leaves_new_index_untouched(self):
        path = self.root / "data" / "photo-styles.json"
        path.parent.mkdir()
        path.write_bytes(b'{"version": 1, "styles": {}}\n')
        before = path.read_bytes()
        with patch.dict(os.environ, {
            "GIT_TERMINAL_PROMPT": "0", "PHOTO_STYLES_PUBLISHER": "",
        }):
            self.assertEqual(main.main(), 0)
            self.assertEqual(path.read_bytes(), before)
        with patch.dict(os.environ, {
            "GIT_TERMINAL_PROMPT": "0", "PHOTO_STYLES_PUBLISHER": "1",
        }):
            self.assertEqual(main.main(), 0)
            self.assertNotEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
