#!/usr/bin/env bash
# sanitize-check.sh — grep gate against project-specific strings leaking into the public repo.
# Exits 0 if clean, 1 if any forbidden pattern is found. Designed to run pre-commit.

set -u

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT" || exit 2

# Patterns that should never appear in the shareable repo.
# Use only generic grep -E patterns here.
PATTERNS=(
  # Keep private search terms outside the repository.
    '/(Users|home)/[[:alnum:]_.-]{4,}/'
    '[[:alnum:]_.%+-]+@[[:alnum:].-]+\.[[:alpha:]]{2,}'
    '(^|[^[:alnum:].*])([0-9]{1,3}\.){3}[0-9]{1,3}([^[:digit:].]|$)'
  )

EXCLUDE_DIRS='.git'
EXCLUDE_FILES='sanitize-check.sh'

FOUND=0
for pat in "${PATTERNS[@]}"; do
  hits=$(grep -RIEn --color=never \
    --exclude-dir="$EXCLUDE_DIRS" \
    --exclude="$EXCLUDE_FILES" \
    "$pat" . 2>/dev/null || true)
  if [ -n "$hits" ]; then
    if [ $FOUND -eq 0 ]; then
      echo "sanitize-check.sh: forbidden patterns found:"
      echo ""
    fi
    echo "--- pattern: $pat"
    echo "$hits"
    echo ""
    FOUND=1
  fi
done

if [ $FOUND -eq 1 ]; then
  echo "FAIL: scrub these references before committing."
  exit 1
fi

echo "OK: no forbidden patterns found."
exit 0
