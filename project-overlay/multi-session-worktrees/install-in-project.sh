#!/usr/bin/env bash
set -eu

usage() {
  cat <<'EOF'
The worktree overlay uses manual setup in Version 2.0.
See project-overlay/multi-session-worktrees/scripts/README.md
for setup and for retiring older hooks and scheduled jobs.
EOF
}

usage
case "${1:-}" in
  --help|-h) exit 0 ;;
  *) exit 2 ;;
esac
