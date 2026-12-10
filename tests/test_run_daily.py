import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
BASH = shutil.which("bash")
if not BASH and os.name == "nt" and shutil.which("git"):
    candidate = Path(shutil.which("git")).resolve().parents[1] / "bin" / "bash.exe"
    if candidate.exists():
        BASH = str(candidate)


@unittest.skipUnless(BASH, "Bash is required")
class ContinuousRestartTests(unittest.TestCase):
    def setUp(self):
        self.directory = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(self.directory)
        (self.root / "restart_continuous.sh").write_text(
            (ROOT / "restart_continuous.sh").read_text(encoding="utf-8"),
            encoding="utf-8", newline="\n",
        )
        self.bin = self.root / "test-bin"
        self.bin.mkdir()
        systemctl = self.bin / "systemctl"
        systemctl.write_text(
            '#!/usr/bin/env bash\n'
            'printf "%s\\n" "$*" >> calls.log\n'
            'case "$2" in\n'
            '  restart) exit "${TEST_RESTART_EXIT:-0}" ;;\n'
            '  status) exit "${TEST_STATUS_EXIT:-0}" ;;\n'
            '  *) exit 99 ;;\n'
            'esac\n',
            encoding="utf-8", newline="\n",
        )
        systemctl.chmod(0o755)

    def run_script(self, *args, **env):
        return subprocess.run(
            [BASH, "-c", 'export PATH="$PWD/test-bin:$PATH"; exec bash ./restart_continuous.sh "$@"', "--", *args],
            cwd=self.root, env={**os.environ, **env},
            capture_output=True, text=True, timeout=10,
        )

    def calls(self):
        path = self.root / "calls.log"
        return path.read_text().splitlines() if path.exists() else []

    def test_restart_then_show_user_service_status(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.calls(), [
            "--user restart thread-foto-graph-continuous.service",
            "--user status thread-foto-graph-continuous.service --no-pager",
        ])

    def test_failed_restart_does_not_report_success(self):
        result = self.run_script(TEST_RESTART_EXIT="5")
        self.assertEqual(result.returncode, 5)
        self.assertEqual(self.calls(), ["--user restart thread-foto-graph-continuous.service"])

    def test_inactive_service_status_returns_failure(self):
        result = self.run_script(TEST_STATUS_EXIT="3")
        self.assertEqual(result.returncode, 3)
        self.assertEqual(len(self.calls()), 2)

    def test_unexpected_arguments_do_not_restart_service(self):
        result = self.run_script("--update")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Usage:", result.stderr)
        self.assertEqual(self.calls(), [])


@unittest.skipUnless(BASH and shutil.which("git"), "Bash and Git are required")
class LinuxRunnerTests(unittest.TestCase):
    def setUp(self):
        self.directory = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(self.directory)
        self.repo = self.root / "work"
        self.remote = self.root / "remote.git"
        self.repo.mkdir()
        self.git("init", "--initial-branch=main")
        self.identity(self.repo)
        self.git("init", "--bare", str(self.remote))
        self.write("run_daily.sh", (ROOT / "run_daily.sh").read_text(encoding="utf-8"))
        self.write("src/continuous.py", (ROOT / "src" / "continuous.py").read_text(encoding="utf-8"))
        self.write(".gitignore", "cache/\n.venv/\ntest-bin/\n__pycache__/\n")
        self.write(".gitattributes", "*.sh text eol=lf\n")
        for path in (
            "data/needs-reply.md", "data/needs-like.md", "data/actions.md",
            "data/topics.md", "data/threads/.gitkeep", "data/history/.gitkeep",
            "docs/graph.json", "data/photo-styles.json", "data/photo-ratings.json",
        ):
            self.write(path, "")
        self.git("add", ".")
        self.git("commit", "-m", "Fixture baseline")
        self.git("remote", "add", "origin", str(self.remote))
        self.git("push", "-u", "origin", "main")
        self.baseline = self.git("rev-parse", "HEAD").stdout.strip()
        self.write("test-bin/flock", '#!/usr/bin/env bash\nexit "${TEST_LOCK_FAILURE:-0}"\n')
        self.write("test-bin/timeout", '#!/usr/bin/env bash\nshift 3\nexec "$@"\n')
        self.write("test-bin/sleep", "#!/usr/bin/env bash\nexit 0\n")
        self.write(".venv/bin/python", """#!/usr/bin/env bash
if [[ "$2" == src.continuous ]]; then exec "$TEST_REAL_PYTHON" "$@"; fi
printf 'retained' > cache/media_cache.json
stage=${5:-all}
if [[ -n "${TEST_REQUIRE_STYLES_CAPABILITY:-}" && "${PHOTO_STYLES_PUBLISHER:-}" != 1 ]]; then
  exit 42
fi
if [[ -n "${TEST_PIPELINE_FAIL:-}" ]]; then exit 7; fi
if [[ -n "${TEST_VISION_FAIL:-}" && "$stage" == vision ]]; then exit 7; fi
if [[ -n "${TEST_OTHER:-}" && "$stage" == "${TEST_OTHER_STAGE:-vision}" ]]; then
  other_path=${TEST_OTHER_PATH:-data/needs-reply.md}
  if [[ -n "${TEST_OTHER_UNRELATED:-}" ]]; then other_path=README.md; fi
  if [[ -n "${TEST_OTHER_PIPELINE:-}" ]]; then
    other_path=src/main.py
    mkdir -p "$TEST_OTHER/src"
  fi
  mkdir -p "$(dirname "$TEST_OTHER/$other_path")"
  printf 'remote change' > "$TEST_OTHER/$other_path"
  if [[ -n "${TEST_OTHER_OUTWARD:-}" ]]; then
    for outward_file in needs-outward.json needs-outward.md outward-registry.json; do
      printf 'remote outward change' > "$TEST_OTHER/data/$outward_file"
      git -C "$TEST_OTHER" add "data/$outward_file"
    done
  fi
  git -C "$TEST_OTHER" add "$other_path"
  git -C "$TEST_OTHER" commit -m 'Concurrent output'
  git -C "$TEST_OTHER" push origin main
fi
if [[ -n "${TEST_GRAPH_CHANGE:-}" && "$stage" == graph ]]; then
  printf '%s' "$TEST_GRAPH_CHANGE" > data/needs-reply.md
fi
if [[ -n "${TEST_CHECK_GRAPH_PUSH:-}" && "$stage" == vision ]]; then
  published=$(git show origin/main:data/needs-reply.md)
  [[ "$published" == "$TEST_GRAPH_CHANGE" ]] || exit 43
fi
if [[ -n "${TEST_CHANGE:-}" && "$stage" != graph ]]; then
  printf '%s' "$TEST_CHANGE" > data/needs-reply.md
fi
if [[ -n "${TEST_STYLES:-}" && "$stage" != graph ]]; then
  printf '%s' "$TEST_STYLES" > data/photo-styles.json
fi
if [[ -n "${TEST_RATINGS:-}" && "$stage" != graph ]]; then
  [[ "${PHOTO_RATINGS_PUBLISHER:-}" == 1 ]] || exit 44
  printf '%s' "$TEST_RATINGS" > data/photo-ratings.json
fi
""")

    def write(self, relative, content):
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        path.chmod(0o755)
        return path

    def git(self, *args, cwd=None):
        return subprocess.run(
            ["git", *args], cwd=cwd or self.repo, capture_output=True, text=True, check=True,
        )

    def identity(self, repo):
        self.git("config", "user.name", "Runner Test", cwd=repo)
        self.git("config", "user.email", "runner@example.invalid", cwd=repo)
        self.git("config", "commit.gpgsign", "false", cwd=repo)

    def run_script(self, *args, **env):
        return subprocess.run(
            [BASH, "-c", 'export PATH="$PWD/test-bin:$PATH"; exec bash ./run_daily.sh "$@"', "--", *args],
            cwd=self.repo, env={**os.environ, "TEST_REAL_PYTHON": sys.executable, **env},
            capture_output=True, text=True, timeout=30,
        )

    def head(self):
        return self.git("rev-parse", "HEAD").stdout.strip()

    def test_local_run_never_commits_or_pushes(self):
        result = self.run_script(TEST_CHANGE="local output")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.head(), self.baseline)
        self.assertEqual((self.repo / "data/needs-reply.md").read_text(), "local output")

    def test_pipeline_failure_preserves_cache_without_publishing(self):
        result = self.run_script("--publish", TEST_PIPELINE_FAIL="1")
        self.assertEqual(result.returncode, 7, result.stdout + result.stderr)
        self.assertEqual(self.head(), self.baseline)
        self.assertEqual((self.repo / "cache/media_cache.json").read_text(), "retained")

    def test_lock_contention_and_dirty_checkout_stop_before_pipeline(self):
        result = self.run_script("--publish", TEST_LOCK_FAILURE="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.repo / "cache/media_cache.json").exists())
        self.write("unreviewed.txt", "do not publish")
        result = self.run_script("--publish")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("dirty", result.stderr)
        self.assertFalse((self.repo / "cache/media_cache.json").exists())

    def test_unchanged_output_creates_no_commit(self):
        for _ in range(2):
            result = self.run_script("--publish")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(self.head(), self.baseline)

    def test_success_publishes_only_generated_output(self):
        result = self.run_script("--publish", TEST_CHANGE="new output")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        changed = self.git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD").stdout.splitlines()
        self.assertEqual(changed, ["data/needs-reply.md"])
        self.assertEqual(self.git("rev-parse", "origin/main").stdout.strip(), self.head())
        self.assertTrue((self.repo / "cache/media_cache.json").exists())

    def test_graph_is_pushed_before_vision_and_enrichment_is_pushed_again(self):
        result = self.run_script(
            "--publish", TEST_GRAPH_CHANGE="pending graph", TEST_CHANGE="enriched graph",
            TEST_CHECK_GRAPH_PUSH="1",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.git("rev-list", "--count", f"{self.baseline}..HEAD").stdout.strip(), "2")
        self.assertEqual(self.git("show", "origin/main:data/needs-reply.md").stdout, "enriched graph")

    def test_vision_failure_keeps_the_already_published_graph(self):
        result = self.run_script(
            "--publish", TEST_GRAPH_CHANGE="pending graph", TEST_VISION_FAIL="1",
        )
        self.assertEqual(result.returncode, 7, result.stdout + result.stderr)
        self.assertEqual(self.git("show", "origin/main:data/needs-reply.md").stdout, "pending graph")
        self.assertEqual(self.git("rev-list", "--count", f"{self.baseline}..HEAD").stdout.strip(), "1")
        self.assertEqual(self.git("status", "--porcelain").stdout, "")

    def test_style_only_change_is_published_without_the_private_cache(self):
        result = self.run_script(
            "--publish", TEST_STYLES='{"version":1,"styles":{"photo":"Macro"}}',
            TEST_REQUIRE_STYLES_CAPABILITY="1",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        changed = self.git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD").stdout.splitlines()
        self.assertEqual(changed, ["data/photo-styles.json"])
        self.assertEqual(self.git("rev-parse", "origin/main").stdout.strip(), self.head())

    def test_rating_only_change_is_published_without_the_private_cache(self):
        result = self.run_script("--publish", TEST_RATINGS='{"version":1,"ratings":{}}')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        changed = self.git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD").stdout.splitlines()
        self.assertEqual(changed, ["data/photo-ratings.json"])
        self.assertEqual(self.git("rev-parse", "origin/main").stdout.strip(), self.head())

    @unittest.skipUnless(os.name == "nt" and (shutil.which("pwsh") or shutil.which("powershell")),
                         "Windows PowerShell is required")
    def test_windows_publisher_uses_upstream_not_push_default_for_style_updates(self):
        source = (ROOT / "run_daily.ps1").read_text(encoding="utf-8")
        publish = source.split("function Publish-Outputs {\n", 1)[1].split("\n}\n", 1)[0]
        self.write("publish.ps1", '$ErrorActionPreference = "Stop"\nSet-Location $PSScriptRoot\n'
                   '$remote = "origin"\n$remoteRef = "refs/heads/main"\n' + publish)
        other_remote = self.root / "other.git"
        self.git("init", "--bare", str(other_remote))
        self.git("remote", "add", "elsewhere", str(other_remote))
        self.git("config", "remote.pushDefault", "elsewhere")
        self.git("config", "push.default", "current")
        updated = '{"version":1,"styles":{"photo":"Landscape"}}'
        self.write("data/photo-styles.json", updated)
        self.write("cache/media_cache.json", "private cache")
        result = subprocess.run(
            [shutil.which("pwsh") or shutil.which("powershell"),
             "-NoProfile", "-NonInteractive", "-File", str(self.repo / "publish.ps1")],
            cwd=self.repo, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            self.git("show", "origin/main:data/photo-styles.json").stdout.strip(), updated,
        )
        changed = self.git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD").stdout.splitlines()
        self.assertEqual(changed, ["data/photo-styles.json"])
        self.assertEqual(self.git(
            "--git-dir", str(other_remote), "for-each-ref", "--format=%(refname)", "refs/heads",
        ).stdout, "")

    @unittest.skipUnless(os.name == "nt" and (shutil.which("pwsh") or shutil.which("powershell")),
                         "Windows PowerShell is required")
    def test_windows_publisher_refuses_pre_staged_unrelated_content(self):
        script = self.write("run_daily.ps1", (ROOT / "run_daily.ps1").read_text(encoding="utf-8"))
        self.write("private.txt", "unrelated staged content")
        self.git("add", "private.txt")
        result = subprocess.run(
            [shutil.which("pwsh") or shutil.which("powershell"),
             "-NoProfile", "-NonInteractive", "-File", str(script)],
            cwd=self.repo, capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("pre-staged", result.stdout + result.stderr)
        self.assertEqual(self.head(), self.baseline)
        self.assertFalse((self.repo / "cache/media_cache.json").exists())

    @unittest.skipUnless(os.name == "nt" and (shutil.which("pwsh") or shutil.which("powershell")),
                         "Windows PowerShell is required")
    def test_windows_publisher_lock_blocks_overlapping_runs_before_collection(self):
        self.write("run_daily.ps1", (ROOT / "run_daily.ps1").read_text(encoding="utf-8"))
        (self.repo / "cache").mkdir()
        script = self.write("hold-lock.ps1", r"""
$ErrorActionPreference = "Stop"
$held = [IO.File]::Open((Join-Path $PSScriptRoot "cache\pipeline.lock"),
    [IO.FileMode]::OpenOrCreate, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
try { & (Join-Path $PSScriptRoot "run_daily.ps1") } finally { $held.Dispose() }
""")
        result = subprocess.run(
            [shutil.which("pwsh") or shutil.which("powershell"),
             "-NoProfile", "-NonInteractive", "-File", str(script)],
            cwd=self.repo, capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("pipeline.lock", result.stdout + result.stderr)
        self.assertEqual(self.head(), self.baseline)
        self.assertFalse((self.repo / "cache/media_cache.json").exists())

    @unittest.skipUnless(os.name == "nt" and (shutil.which("pwsh") or shutil.which("powershell")),
                         "Windows PowerShell is required")
    def test_windows_publisher_refuses_an_unpublished_graph_commit(self):
        script = self.write("run_daily.ps1", (ROOT / "run_daily.ps1").read_text(encoding="utf-8"))
        self.write("data/needs-reply.md", "unpublished pending graph")
        self.git("add", "data/needs-reply.md")
        self.git("commit", "-m", "Unpublished graph")
        unpublished = self.head()
        result = subprocess.run(
            [shutil.which("pwsh") or shutil.which("powershell"),
             "-NoProfile", "-NonInteractive", "-File", str(script)],
            cwd=self.repo, capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unpushed commits", result.stdout + result.stderr)
        self.assertEqual(self.head(), unpublished)
        self.assertEqual(self.git("rev-parse", "origin/main").stdout.strip(), self.baseline)
        self.assertFalse((self.repo / "cache/media_cache.json").exists())

    def test_hosted_cleanup_removes_private_snapshots_but_preserves_persistent_cache(self):
        workflow = (ROOT / ".github" / "workflows" / "thread-foto-graph.yml").read_text(encoding="utf-8")
        cleanup = workflow.split("      - name: Remove private transient graph snapshot\n", 1)[1]
        command = cleanup.split("        run: ", 1)[1].splitlines()[0]
        self.write("cache/graph-snapshot.json", "private signed URLs")
        self.write("cache/graph-snapshot.tmp", "partial private collection")
        self.write("cache/media_cache.json", "retained descriptions")
        self.write("cache/token_store.json", "retained token fixture")
        result = subprocess.run(
            [BASH, "-ec", command], cwd=self.repo, capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse((self.repo / "cache/graph-snapshot.json").exists())
        self.assertFalse((self.repo / "cache/graph-snapshot.tmp").exists())
        self.assertEqual((self.repo / "cache/media_cache.json").read_text(), "retained descriptions")
        self.assertEqual((self.repo / "cache/token_store.json").read_text(), "retained token fixture")

    def test_rejected_push_retains_commit_and_refuses_another_pipeline_run(self):
        hook = self.remote / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8", newline="\n")
        hook.chmod(0o755)
        result = self.run_script("--publish", TEST_CHANGE="retained output")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotEqual(self.head(), self.baseline)
        self.assertEqual(self.git("rev-list", "--count", "origin/main..HEAD").stdout.strip(), "1")
        self.assertTrue((self.repo / "cache/media_cache.json").exists())
        again = self.run_script("--publish")
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("Unpushed commits", again.stderr)

    def test_generated_file_conflict_retains_our_commit_without_rebasing(self):
        other = self.root / "other"
        self.git("clone", "--branch", "main", str(self.remote), str(other))
        self.identity(other)
        result = self.run_script("--publish", TEST_CHANGE="our output", TEST_OTHER=str(other))
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Concurrent generated output", result.stderr)
        self.assertEqual((self.repo / "data/needs-reply.md").read_text(), "our output")
        self.assertFalse((self.repo / ".git/rebase-merge").exists())
        self.assertEqual(self.git("rev-list", "--count", "origin/main..HEAD").stdout.strip(), "1")

    def test_graph_push_recovers_from_a_nonconflicting_remote_update_before_vision(self):
        other = self.root / "other"
        self.git("clone", "--branch", "main", str(self.remote), str(other))
        self.identity(other)
        result = self.run_script(
            "--publish", TEST_GRAPH_CHANGE="pending graph", TEST_CHANGE="enriched graph",
            TEST_CHECK_GRAPH_PUSH="1", TEST_OTHER=str(other), TEST_OTHER_STAGE="graph",
            TEST_OTHER_UNRELATED="1",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.git("show", "origin/main:data/needs-reply.md").stdout, "enriched graph")
        self.assertEqual(self.git("show", "origin/main:README.md").stdout, "remote change")

    def test_graph_push_does_not_switch_pipeline_code_before_enrichment(self):
        other = self.root / "other"
        self.git("clone", "--branch", "main", str(self.remote), str(other))
        self.identity(other)
        result = self.run_script(
            "--publish", TEST_GRAPH_CHANGE="pending graph", TEST_CHANGE="enriched graph",
            TEST_OTHER=str(other), TEST_OTHER_STAGE="graph", TEST_OTHER_PIPELINE="1",
        )
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("pipeline code changed", result.stderr)
        self.assertEqual(self.git("show", "origin/main:data/needs-reply.md").stdout, "")
        self.assertEqual((self.repo / "data/needs-reply.md").read_text(), "pending graph")
        self.assertEqual(self.git("rev-list", "--count", "origin/main..HEAD").stdout.strip(), "1")

    def test_graph_push_recovers_from_concurrent_outward_feed_and_history(self):
        other = self.root / "other"
        self.git("clone", "--branch", "main", str(self.remote), str(other))
        self.identity(other)
        history = "data/history/needs-outward-20261209T184156847158Z.json"
        result = self.run_script(
            "--publish", TEST_GRAPH_CHANGE="pending graph", TEST_CHANGE="enriched graph",
            TEST_CHECK_GRAPH_PUSH="1", TEST_OTHER=str(other), TEST_OTHER_STAGE="graph",
            TEST_OTHER_PATH=history, TEST_OTHER_OUTWARD="1",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.git("show", "origin/main:data/needs-reply.md").stdout, "enriched graph")
        for path in ("needs-outward.json", "needs-outward.md", "outward-registry.json"):
            self.assertEqual(self.git("show", f"origin/main:data/{path}").stdout, "remote outward change")
        self.assertEqual(self.git("show", f"origin/main:{history}").stdout, "remote change")
        self.assertEqual(self.git("status", "--porcelain").stdout, "")

    def test_vision_push_recovers_from_concurrent_outward_feed_and_history(self):
        other = self.root / "other"
        self.git("clone", "--branch", "main", str(self.remote), str(other))
        self.identity(other)
        history = "data/history/needs-outward-20261209T184156847158Z.json"
        result = self.run_script(
            "--publish", TEST_CHANGE="enriched graph", TEST_OTHER=str(other),
            TEST_OTHER_PATH=history, TEST_OTHER_OUTWARD="1",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.git("show", "origin/main:data/needs-reply.md").stdout, "enriched graph")
        for path in ("needs-outward.json", "needs-outward.md", "outward-registry.json"):
            self.assertEqual(self.git("show", f"origin/main:data/{path}").stdout, "remote outward change")
        self.assertEqual(self.git("show", f"origin/main:{history}").stdout, "remote change")
        self.assertEqual(self.git("status", "--porcelain").stdout, "")

    def test_concurrent_graph_history_still_retains_local_commit(self):
        other = self.root / "other"
        self.git("clone", "--branch", "main", str(self.remote), str(other))
        self.identity(other)
        result = self.run_script(
            "--publish", TEST_CHANGE="enriched graph", TEST_OTHER=str(other),
            TEST_OTHER_PATH="data/history/needs-reply-2026-12-09.md",
        )
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Concurrent generated output", result.stderr)
        self.assertEqual((self.repo / "data/needs-reply.md").read_text(), "enriched graph")
        self.assertEqual(self.git("rev-list", "--count", "origin/main..HEAD").stdout.strip(), "1")

    def test_graph_recovery_does_not_overwrite_concurrent_generated_outputs(self):
        other = self.root / "other"
        self.git("clone", "--branch", "main", str(self.remote), str(other))
        self.identity(other)
        # A concurrent publisher changes a file that our initial graph leaves untouched.
        self.write("test-bin/git", """#!/usr/bin/env bash
if [[ "$1" == push && ! -f cache/concurrent-push ]]; then
  printf yes > cache/concurrent-push
  printf 'new remote likes' > "$TEST_OTHER/data/needs-like.md"
  "$TEST_REAL_GIT" -C "$TEST_OTHER" add data/needs-like.md
  "$TEST_REAL_GIT" -C "$TEST_OTHER" commit -m 'Concurrent likes'
  "$TEST_REAL_GIT" -C "$TEST_OTHER" push origin main
fi
exec "$TEST_REAL_GIT" "$@"
""")
        result = self.run_script(
            "--publish", TEST_GRAPH_CHANGE="pending graph", TEST_OTHER=str(other),
            TEST_OTHER_STAGE="unused", TEST_REAL_GIT=shutil.which("git"),
        )
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Concurrent generated output", result.stderr)
        self.assertEqual(self.git("show", "origin/main:data/needs-like.md").stdout, "new remote likes")
        self.assertEqual(self.git("rev-list", "--count", "origin/main..HEAD").stdout.strip(), "1")

    def test_deleted_upstream_is_not_recreated_by_publishing(self):
        # Leave the local tracking ref stale, as a default non-pruning fetch would.
        self.git("--git-dir", str(self.remote), "update-ref", "-d", "refs/heads/main")
        result = self.run_script("--publish", TEST_GRAPH_CHANGE="new graph")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.head(), self.baseline)
        self.assertFalse((self.repo / "cache/media_cache.json").exists())
        self.assertEqual(self.git(
            "--git-dir", str(self.remote), "for-each-ref", "--format=%(refname)", "refs/heads",
        ).stdout, "")

    def test_unchanged_initial_graph_does_not_allow_mixed_remote_and_vision_outputs(self):
        other = self.root / "other"
        self.git("clone", "--branch", "main", str(self.remote), str(other))
        self.identity(other)
        self.write("test-bin/git", """#!/usr/bin/env bash
if [[ "$1" == push && ! -f cache/concurrent-push ]]; then
  printf yes > cache/concurrent-push
  printf 'new remote likes' > "$TEST_OTHER/data/needs-like.md"
  "$TEST_REAL_GIT" -C "$TEST_OTHER" add data/needs-like.md
  "$TEST_REAL_GIT" -C "$TEST_OTHER" commit -m 'Concurrent likes'
  "$TEST_REAL_GIT" -C "$TEST_OTHER" push origin main
fi
exec "$TEST_REAL_GIT" "$@"
""")
        result = self.run_script(
            "--publish", TEST_CHANGE="enriched graph", TEST_OTHER=str(other),
            TEST_OTHER_STAGE="unused", TEST_REAL_GIT=shutil.which("git"),
        )
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Concurrent generated output", result.stderr)
        self.assertEqual(self.git("show", "origin/main:data/needs-like.md").stdout, "new remote likes")
        self.assertEqual(self.git("show", "origin/main:data/needs-reply.md").stdout, "")

    def test_recovery_rebases_only_the_commit_checked_before_a_concurrent_fetch(self):
        other = self.root / "other"
        self.git("clone", "--branch", "main", str(self.remote), str(other))
        self.identity(other)
        self.write("test-bin/git", """#!/usr/bin/env bash
if [[ "$1" == diff && "$2" == --quiet && "$3" == HEAD...* && ! -f cache/concurrent-fetch ]]; then
  "$TEST_REAL_GIT" "$@"
  result=$?
  printf yes > cache/concurrent-fetch
  printf 'new remote likes' > "$TEST_OTHER/data/needs-like.md"
  "$TEST_REAL_GIT" -C "$TEST_OTHER" add data/needs-like.md
  "$TEST_REAL_GIT" -C "$TEST_OTHER" commit -m 'Concurrent likes after guard'
  "$TEST_REAL_GIT" -C "$TEST_OTHER" push origin main
  "$TEST_REAL_GIT" fetch origin
  exit "$result"
fi
exec "$TEST_REAL_GIT" "$@"
""")
        result = self.run_script(
            "--publish", TEST_GRAPH_CHANGE="pending graph", TEST_CHANGE="enriched graph",
            TEST_OTHER=str(other), TEST_OTHER_STAGE="graph", TEST_OTHER_UNRELATED="1",
            TEST_REAL_GIT=shutil.which("git"),
        )
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.git("show", "origin/main:data/needs-like.md").stdout, "new remote likes")
        self.assertEqual(self.git("show", "origin/main:data/needs-reply.md").stdout, "")

    def test_git_transport_timeouts_stop_preflight_or_preserve_unpushed_output(self):
        self.write("test-bin/timeout", '#!/usr/bin/env bash\nexec /usr/bin/timeout "$@"\n')
        self.write("test-bin/git", """#!/usr/bin/env bash
if [[ "$1" == "$TEST_STALLED_GIT_COMMAND" ]]; then
  printf 'started' > cache/git-timeout-test.log
  /usr/bin/sleep 2
fi
exec "$TEST_REAL_GIT" "$@"
""")
        for operation in ("fetch", "push"):
            with self.subTest(operation=operation):
                result = self.run_script(
                    "--publish", GIT_TIMEOUT_SECONDS="0.5",
                    TEST_STALLED_GIT_COMMAND=operation, TEST_REAL_GIT=shutil.which("git"),
                    TEST_CHANGE="bounded transport output",
                )
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertTrue((self.repo / "cache/git-timeout-test.log").exists())
                if operation == "fetch":
                    self.assertEqual(result.returncode, 124)
                    self.assertEqual(self.head(), self.baseline)
                    self.assertFalse((self.repo / "cache/media_cache.json").exists())
                else:
                    self.assertNotEqual(self.head(), self.baseline)
                    self.assertEqual((self.repo / "cache/media_cache.json").read_text(), "retained")
                    self.assertEqual(
                        self.git("rev-list", "--count", "origin/main..HEAD").stdout.strip(), "1",
                    )

    def test_failed_staged_output_check_does_not_commit_or_push(self):
        self.write("test-bin/git", """#!/usr/bin/env bash
if [[ "$1" == diff && "$2" == --cached ]]; then exit 124; fi
exec "$TEST_REAL_GIT" "$@"
""")
        result = self.run_script(
            "--publish", TEST_REAL_GIT=shutil.which("git"), TEST_CHANGE="unpublished output",
        )
        self.assertEqual(result.returncode, 124, result.stdout + result.stderr)
        self.assertEqual(self.head(), self.baseline)
        self.assertEqual((self.repo / "cache/media_cache.json").read_text(), "retained")

    def continuous_fixture(self):
        self.write(".venv/bin/python", """#!/usr/bin/env bash
if [[ "$2" == src.continuous ]]; then exec "$TEST_REAL_PYTHON" "$@"; fi
printf retained > cache/media_cache.json
if [[ -z "${TEST_MISSING_STATUS:-}" ]]; then
  printf '{"version":1,"cycle_id":"%s","code":%s,"live_changed":false,"eligible_unattempted":false,"retry_at":null}' \
    "$CONTINUOUS_CYCLE_ID" "${TEST_MAIN_EXIT:-0}" > cache/continuous-cycle.json
fi
if [[ -n "${TEST_CHANGE:-}" ]]; then printf '%s' "$TEST_CHANGE" > data/needs-reply.md; fi
exit "${TEST_MAIN_EXIT:-0}"
""")
        return {"CONTINUOUS_CYCLE_ID": "current", "TEST_REAL_PYTHON": sys.executable}

    def test_continuous_outcomes_require_valid_status_and_preserve_cache(self):
        env = self.continuous_fixture()
        for code in (75, 78, 124):
            result = self.run_script("--publish", **env, TEST_MAIN_EXIT=str(code))
            self.assertEqual(result.returncode, code, result.stdout + result.stderr)
            self.assertEqual(self.head(), self.baseline)
        # Remove the fixture's previous outcome: actual supervisor does this before launch.
        (self.repo / "cache/continuous-cycle.json").unlink()
        result = self.run_script("--publish", **env, TEST_MAIN_EXIT="75", TEST_MISSING_STATUS="1")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(self.head(), self.baseline)

    def test_continuous_git_code_collisions_are_fatal_not_retryable(self):
        env = self.continuous_fixture()
        self.write("test-bin/git", """#!/usr/bin/env bash
if [[ "$1" == fetch ]]; then exit "$TEST_GIT_EXIT"; fi
exec "$TEST_REAL_GIT" "$@"
""")
        for code in ("75", "124"):
            result = self.run_script(
                "--publish", **env, TEST_GIT_EXIT=code, TEST_REAL_GIT=shutil.which("git"),
            )
            self.assertEqual(result.returncode, 70, result.stdout + result.stderr)
            self.assertEqual(self.head(), self.baseline)

    def test_continuous_preflight_dns_failure_is_retryable_without_pipeline_work(self):
        env = self.continuous_fixture()
        self.write("test-bin/git", """#!/usr/bin/env bash
if [[ "$1" == fetch ]]; then
  echo "fatal: unable to access remote: Could not resolve host: github.com" >&2
  exit 128
fi
exec "$TEST_REAL_GIT" "$@"
""")
        result = self.run_script("--publish", **env, TEST_REAL_GIT=shutil.which("git"))
        self.assertEqual(result.returncode, 75, result.stdout + result.stderr)
        self.assertEqual(self.head(), self.baseline)
        self.assertFalse((self.repo / "cache/media_cache.json").exists())
        import json
        record = json.loads((self.repo / "cache/continuous-cycle.json").read_text())
        self.assertEqual((record["cycle_id"], record["reason"], record["code"]), ("current", "git_dns", 75))

    def test_ssh_dns_retries_but_ssh_authentication_failure_stops(self):
        env = self.continuous_fixture()
        self.write("test-bin/git", """#!/usr/bin/env bash
if [[ "$1" == fetch ]]; then
  printf '%s\\n' "$TEST_FETCH_ERROR" >&2
  exit 128
fi
exec "$TEST_REAL_GIT" "$@"
""")
        for message, code in (
            ("ssh: Could not resolve hostname github.com: Temporary failure in name resolution", 75),
            ("git@github.com: Permission denied (publickey).", 70),
        ):
            result = self.run_script(
                "--publish", **env, TEST_REAL_GIT=shutil.which("git"), TEST_FETCH_ERROR=message,
            )
            self.assertEqual(result.returncode, code, result.stdout + result.stderr)
            self.assertEqual(self.head(), self.baseline)
            self.assertFalse((self.repo / "cache/media_cache.json").exists())

    def test_known_unpushed_commits_are_fatal_even_during_a_dns_outage(self):
        env = self.continuous_fixture()
        self.write("README.md", "manual local work")
        self.git("add", "README.md")
        self.git("commit", "-m", "Unpushed work")
        self.write("test-bin/git", """#!/usr/bin/env bash
if [[ "$1" == fetch ]]; then
  echo "Could not resolve host: github.com" >&2
  exit 128
fi
exec "$TEST_REAL_GIT" "$@"
""")
        result = self.run_script("--publish", **env, TEST_REAL_GIT=shutil.which("git"))
        self.assertEqual(result.returncode, 70, result.stdout + result.stderr)
        self.assertIn("Unpushed commits", result.stderr)
        self.assertFalse((self.repo / "cache/media_cache.json").exists())
        self.assertFalse((self.repo / "cache/continuous-cycle.json").exists())

    def test_clean_unfinished_merge_is_fatal_before_dns_retry(self):
        env = self.continuous_fixture()
        self.git("checkout", "-b", "empty-side")
        self.git("commit", "--allow-empty", "-m", "Empty side commit")
        self.git("checkout", "main")
        self.git("merge", "--no-ff", "--no-commit", "empty-side")
        self.assertEqual(self.git("status", "--porcelain").stdout, "")
        self.write("test-bin/git", """#!/usr/bin/env bash
if [[ "$1" == fetch ]]; then
  echo "Could not resolve host: github.com" >&2
  exit 128
fi
exec "$TEST_REAL_GIT" "$@"
""")
        result = self.run_script("--publish", **env, TEST_REAL_GIT=shutil.which("git"))
        self.assertEqual(result.returncode, 70, result.stdout + result.stderr)
        self.assertIn("Git operation in progress", result.stderr)
        self.assertFalse((self.repo / "cache/media_cache.json").exists())
        self.assertFalse((self.repo / "cache/continuous-cycle.json").exists())

    def test_successful_fetch_is_not_followed_by_a_second_dns_dependent_pull(self):
        env = self.continuous_fixture()
        self.write("test-bin/git", """#!/usr/bin/env bash
if [[ "$1" == pull ]]; then
  echo "Could not resolve host: github.com" >&2
  exit 128
fi
exec "$TEST_REAL_GIT" "$@"
""")
        result = self.run_script("--publish", **env, TEST_REAL_GIT=shutil.which("git"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_continuous_success_no_change_and_lock_contention(self):
        env = self.continuous_fixture()
        result = self.run_script("--publish", **env, TEST_CHANGE="live change")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        published = self.head()
        result = self.run_script("--publish", **env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.head(), published)
        result = self.run_script("--publish", **env, TEST_LOCK_FAILURE="1")
        self.assertEqual(result.returncode, 73)


if __name__ == "__main__":
    unittest.main()
