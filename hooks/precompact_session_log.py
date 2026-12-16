#!/usr/bin/env python3
"""PreCompact hook — append a one-line session checkpoint to the project's session log.

Reads the PreCompact event JSON from stdin. Runs only for an enrolled project and a matching transcript.
Never blocks compaction: any error exits 0.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from project_notes import checked_file, message_text, project_dir, transcript_records

os.umask(0o077)
PROJECT_DIR = project_dir()
if PROJECT_DIR is None:
    raise SystemExit(0)
MEMORY_DIR = PROJECT_DIR / "memory"
LOG_FILE = MEMORY_DIR / "meta" / "session_log.md"
HEADER = (
    "---\n"
    "name: Session log\n"
    "description: One-line pre-compaction checkpoints so cross-session recall survives context compaction\n"
    "type: reference\n"
    "scope: on-demand\n"
    "---\n\n"
)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        topic = ""
        for role, content in transcript_records(payload, PROJECT_DIR):
            if role == "user" and not topic:
                topic = message_text(content).strip()
        if not topic:
            return 0

        topic = topic.replace("\n", " ").replace("|", "/")
        if len(topic) > 80:
            topic = topic[:77] + "..."
        session_id = payload["session_id"][:8]
        trigger = "manual" if payload.get("trigger") == "manual" else "auto"

        log = checked_file(LOG_FILE)
        log.parent.mkdir(parents=True, exist_ok=True)
        if not log.exists():
            log.write_text(HEADER, encoding="utf-8")
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with log.open("a", encoding="utf-8") as f:
            f.write(f"- {ts} | session={session_id} | trigger={trigger} | topic={topic}\n")
    except (OSError, ValueError, RuntimeError):
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
