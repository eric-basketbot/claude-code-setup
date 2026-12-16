#!/usr/bin/env bash
# Manual, one-attempt handoff. Only use a disposable linked checkout.
set -euo pipefail
repo="$PWD"
task=""
while (( $# )); do
  case "$1" in
    --repo) repo="${2:?missing repository}"; shift 2 ;;
    --task) task="${2:?missing task}"; shift 2 ;;
    --task-file) task="$(cat < "${2:?missing task file}")"; shift 2 ;;
    *) echo 'Use --repo DIR and either --task TEXT or --task-file FILE.' >&2; exit 2 ;;
  esac
done
[[ -n "${task//[[:space:]]/}" ]] || exit 2
root="$(git -C "$repo" rev-parse --show-toplevel)" || exit 4
cd "$root"
own="$(git rev-parse --path-format=absolute --git-dir)"
shared="$(git rev-parse --path-format=absolute --git-common-dir)"
if [[ "$own" == "$shared" ]]; then
  echo "Use a separate linked worktree." >&2
  exit 4
fi
branch="$(git symbolic-ref --short HEAD)" || exit 4
case "$branch" in main|master|next) echo "Use a task branch." >&2; exit 4 ;; esac
initial="$(git rev-parse HEAD)"
status="$(git status --porcelain)"
if [[ -n "$status" ]]; then
  echo "Inspect existing changes before starting a new task." >&2
  exit 5
fi
result=0
printf '%s\n' "Stay in this checkout. Do not commit, publish, deploy or change branches. Report edits and tests." "$task" |
  "${CODEX_BIN:-codex}" exec --sandbox workspace-write - || result=$?
if [[ "$(git rev-parse HEAD)" != "$initial" || "$(git symbolic-ref --short HEAD)" != "$branch" ]]; then
  echo "Branch or commit changed. Inspect the checkout." >&2
  exit 3
fi
git status --short
exit "$result"
