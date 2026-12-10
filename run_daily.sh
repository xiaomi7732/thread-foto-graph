#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
continuous=false
phase=preflight
if [[ -n "${CONTINUOUS_CYCLE_ID:-}" ]]; then
  continuous=true
  trap 'rc=$?; if [[ "$phase" == git ]]; then exit 70; else exit "$rc"; fi' ERR
fi

stop_git() {
  if "$continuous"; then exit 70; else exit 1; fi
}

publish=false
case "${1:-}" in
  "") ;;
  --publish) publish=true ;;
  *) echo "Usage: bash run_daily.sh [--publish]" >&2; exit 2 ;;
esac
if (( $# > 1 )); then
  echo "Usage: bash run_daily.sh [--publish]" >&2
  exit 2
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
mkdir -p cache
exec 9>cache/pipeline.lock
if ! flock -n 9; then
  echo "Another pipeline run holds the lock; no work started." >&2
  if "$continuous"; then exit 73; else exit 1; fi
fi

python=.venv/bin/python
if [[ ! -x "$python" ]]; then
  echo "Create .venv and install requirements.txt first." >&2
  if "$continuous"; then exit 78; else exit 1; fi
fi
export GIT_TERMINAL_PROMPT=0
if "$continuous"; then
  "$python" -m src.continuous validate-limits
fi

run_git() {
  timeout --signal=TERM --kill-after=5s "${GIT_TIMEOUT_SECONDS:-110}s" git "$@"
}

generated_outputs=(data/needs-reply.md data/needs-like.md data/actions.md data/topics.md \
  data/threads data/history data/photo-styles.json data/photo-ratings.json docs/graph.json)
recovery_paths=("${generated_outputs[@]}" src run_daily.sh run_daily.ps1 run_continuous.sh requirements.txt \
  ':(exclude,glob)data/history/needs-outward-*.json')

if "$publish"; then
  phase=git
  checkout_status=$(run_git status --porcelain)
  if [[ -n "$checkout_status" ]]; then
    echo "Checkout is dirty; review local changes before publishing." >&2
    stop_git
  fi
  repo_info=$(run_git rev-parse --absolute-git-dir --symbolic-full-name HEAD)
  git_dir=${repo_info%%$'\n'*}
  head_ref=${repo_info#*$'\n'}
  if [[ "$head_ref" != refs/heads/* ]]; then
    echo "Publishing requires a branch with an upstream." >&2
    stop_git
  fi
  for operation in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD rebase-merge rebase-apply sequencer BISECT_LOG; do
    if [[ -e "$git_dir/$operation" ]]; then
      echo "Git operation in progress ($operation); finish or abort it before publishing." >&2
      stop_git
    fi
  done
  tracking=$(run_git for-each-ref --format='%(upstream) %(upstream:remotename) %(upstream:remoteref)' "$head_ref")
  read -r upstream remote remote_ref <<< "$tracking"
  if [[ -z "$upstream" || -z "$remote" || -z "$remote_ref" || "$remote" == "." ]]; then
    echo "Publishing requires a remote tracking branch." >&2
    stop_git
  fi
  unpushed=$(run_git rev-list "$upstream..HEAD")
  if [[ -n "$unpushed" ]]; then
    echo "Unpushed commits exist; review and push them before another run." >&2
    stop_git
  fi
  if fetch_output=$(LC_ALL=C run_git fetch "$remote" "$remote_ref:$upstream" 2>&1); then
    [[ -z "$fetch_output" ]] || printf '%s\n' "$fetch_output"
  else
    fetch_status=$?
    printf '%s\n' "$fetch_output" >&2
    if "$continuous" && [[ "$fetch_output" =~ Could\ not\ resolve\ (host:|proxy:|hostname\ ) ]]; then
      "$python" -m src.continuous git-dns-failure
      exit 75
    fi
    if "$continuous"; then stop_git; fi
    exit "$fetch_status"
  fi
  unpushed=$(run_git rev-list "$upstream..HEAD")
  if [[ -n "$unpushed" ]]; then
    echo "Unpushed commits exist; review and push them before another run." >&2
    stop_git
  fi
  run_git merge --ff-only "$upstream"
fi

export PHOTO_STYLES_PUBLISHER=1
export PHOTO_RATINGS_PUBLISHER=1
export PIPELINE_RUN_ID="${CONTINUOUS_CYCLE_ID:-$$-$RANDOM-$RANDOM}"
phase=pipeline
pipeline_deadline=$("$python" -m src.continuous pipeline-deadline "${PIPELINE_TIMEOUT_SECONDS:-3000}")
run_pipeline() {
  phase=pipeline
  local remaining pipeline_status=0
  remaining=$("$python" -m src.continuous pipeline-remaining "$pipeline_deadline") || exit "$?"
  timeout --signal=TERM --kill-after=30s "${remaining}s" \
    "$python" -u -m src.main "$@" || pipeline_status=$?
  if "$continuous" && { (( pipeline_status != 0 )) || [[ "${2:-}" != graph ]]; }; then
    "$python" -m src.continuous validate-status "$pipeline_status" || exit 1
  fi
  if (( pipeline_status != 0 )); then
    exit "$pipeline_status"
  fi
}

if ! "$publish"; then
  run_pipeline
  echo "Local run complete; nothing committed or pushed."
  exit 0
fi

publish_outputs() {
  phase=git
  local stage=$1 attempts=$2 attempt diff_status recovery_target
  run_git add -- "${generated_outputs[@]}"
  if run_git diff --cached --quiet; then
    echo "No $stage output changes to publish."
    return 0
  else
    diff_status=$?
    if (( diff_status != 1 )); then
      echo "Could not inspect staged output; nothing committed or pushed." >&2
      if "$continuous"; then exit 70; else exit "$diff_status"; fi
    fi
  fi
  run_git commit -m "Update thread topic graph - $stage ($(date -u +'%Y-%m-%d %H:%M UTC'))"
  for ((attempt=1; attempt<=attempts; attempt++)); do
    if run_git push "$remote" "HEAD:$remote_ref"; then
      return 0
    fi
    if (( attempt == attempts )); then break; fi
    run_git fetch "$remote"
    recovery_target=$(run_git rev-parse "$upstream")
    if ! run_git diff --quiet "HEAD...$recovery_target" -- "${recovery_paths[@]}"; then
      echo "Concurrent generated output or pipeline code changed; local $stage commit retained. Review before retrying." >&2
      stop_git
    fi
    if ! run_git rebase "$recovery_target"; then
      if ! run_git rebase --abort; then
        echo "Git recovery was interrupted; inspect git status before retrying. Local cache retained." >&2
        stop_git
      fi
      echo "Conflicting remote changes; local commit and cache retained. Resolve manually." >&2
      stop_git
    fi
    sleep "$((attempt * 5))"
  done
  echo "Push failed; local commit and cache retained. Review and push manually." >&2
  stop_git
}

run_pipeline --stage graph
publish_outputs graph 2
run_pipeline --stage vision
publish_outputs vision 2
