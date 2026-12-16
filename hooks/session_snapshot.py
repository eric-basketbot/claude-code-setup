#!/usr/bin/env python3
"""UserPromptSubmit hook — every 15 min of active use, write a session snapshot.

Snapshot = last ~40 user+assistant text messages as plain prose, into
memory/meta/session_snapshots/<session_id>.md. Also appends a breadcrumb line
to memory/meta/session_log.md.

Repeated prompts skip capture until the throttle expires.
Runs only for an enrolled project and a matching transcript.
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import deque
from datetime import datetime, timezone
from project_notes import checked_file, message_text, project_dir, transcript_records

INTERVAL_SECONDS = 15 * 60  # 15 minutes
MAX_MESSAGES = 40           # last N user+assistant messages in snapshot
MAX_CHARS_PER_MESSAGE = 2000  # truncate very long messages in snapshot


os.umask(0o077)
PROJECT_DIR = project_dir()
if PROJECT_DIR is None:
    raise SystemExit(0)
MEMORY_DIR = PROJECT_DIR / "memory"
SNAPSHOT_DIR = MEMORY_DIR / "meta" / "session_snapshots"
LOG_FILE = MEMORY_DIR / "meta" / "session_log.md"
THROTTLE_FILE = PROJECT_DIR / ".session-save-ts"

LOG_HEADER = (
    "---\n"
    "name: Session log\n"
    "description: One-line pre-compaction checkpoints so cross-session recall survives context compaction\n"
    "type: reference\n"
    "scope: on-demand\n"
    "---\n\n"
)


def _throttle_elapsed() -> bool:
    """Return True if it's been >= INTERVAL_SECONDS since last save (or never)."""
    try:
        age = time.time() - checked_file(THROTTLE_FILE).stat().st_mtime
        return age >= INTERVAL_SECONDS
    except FileNotFoundError:
        return True
    except Exception:
        return False


def _touch_throttle() -> None:
    try:
        checked_file(THROTTLE_FILE).touch()
    except Exception:
        pass


def _collect_messages(payload) -> list[tuple[str, str]]:
    msgs = deque(maxlen=MAX_MESSAGES)
    for role, content in transcript_records(payload, PROJECT_DIR):
        text = message_text(content).strip()
        if not text:
            continue
        if len(text) > MAX_CHARS_PER_MESSAGE:
            text = text[: MAX_CHARS_PER_MESSAGE - 20] + "\n[...truncated...]"
        msgs.append((role, text))
    return list(msgs)


def _write_snapshot(session_id: str, msgs: list[tuple[str, str]]) -> None:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    fname = checked_file(SNAPSHOT_DIR / f"{today}_{session_id[:8]}.md")
    fname.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    lines = [
        "---",
        "name: Session snapshot",
        f"description: Rolling conversation snapshot for session {session_id[:8]} (overwritten every 15 min)",
        "type: reference",
        "scope: on-demand",
        "---",
        "",
        f"# Session {session_id[:8]} — last updated {now}",
        f"Captured {len(msgs)} most recent user/assistant messages.",
        "",
    ]
    for role, text in msgs:
        lines.append(f"## {role}")
        lines.append("")
        lines.append(text)
        lines.append("")
    fname.write_text("\n".join(lines), encoding="utf-8")


def _append_breadcrumb(session_id: str, message_count: int, topic: str) -> None:
    log = checked_file(LOG_FILE)
    log.parent.mkdir(parents=True, exist_ok=True)
    if not log.exists():
        log.write_text(LOG_HEADER, encoding="utf-8")
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    topic = topic.replace("\n", " ").replace("|", "/")
    if len(topic) > 80:
        topic = topic[:77] + "..."
    with log.open("a", encoding="utf-8") as f:
        f.write(
            f"- {ts} | session={session_id[:8]} | checkpoint=interval"
            f" | messages={message_count} | topic={topic}\n"
        )


def main() -> int:
    if not _throttle_elapsed():
        return 0

    try:
        payload = json.load(sys.stdin)
        msgs = _collect_messages(payload)
        if not msgs:
            return 0
        session_id = payload["session_id"]
        checked_file(LOG_FILE)
        _write_snapshot(session_id, msgs)
        first_user = next((t for r, t in msgs if r == "user"), "")
        _append_breadcrumb(session_id, len(msgs), first_user)
        _touch_throttle()
    except (OSError, ValueError, RuntimeError):
        pass

    return 0


if __name__ == "__main__":
    sys.exit(main())
