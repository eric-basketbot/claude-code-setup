"""Match local notes and capture a transcript only for its enrolled project."""
import hashlib
import json
import os
from pathlib import Path
import re


def enrolled_project():
    value = os.environ.get("AI_MEMORY_PROJECT_ROOT")
    if not value:
        raise ValueError("Project root is missing")
    path = Path(value).expanduser()
    if not path.is_absolute():
        raise ValueError("Project root must be absolute")
    root = path.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Project root must be a directory")
    return root


def checked_file(path):
    """Reject symlinked paths below the home directory and non-regular files."""
    home = Path.home()
    if not path.is_relative_to(home) or ".." in path.parts:
        raise ValueError("Path is outside the home directory")
    for part in (path, *path.parents):
        if part == home:
            break
        if part.is_symlink():
            raise ValueError("Symlinked project notes or transcript")
    if path.exists() and (not path.is_file() or path.stat().st_nlink != 1):
        raise ValueError("Expected a regular file without other links")
    return path


def transcript_store(root):
    return Path.home() / ".claude" / "projects" / re.sub(r"[^a-zA-Z0-9]", "-", str(root))


def notes_store(root):
    primary = transcript_store(root)
    key = os.fsencode(root)
    alternate = primary.parent / f"setup-notes-{hashlib.sha256(key).hexdigest()}"
    alternate_binding = checked_file(alternate / ".notes-root")
    if alternate_binding.exists():
        if alternate_binding.read_bytes() != key:
            raise ValueError("The alternate notes directory belongs to a different project")
        return alternate
    binding = checked_file(primary / ".notes-root")
    if binding.exists() and binding.read_bytes() != key:
        return alternate
    return primary


def project_dir():
    try:
        root = enrolled_project()
        store = notes_store(root)
        if checked_file(store / ".notes-root").read_bytes() == os.fsencode(root):
            return store
    except (OSError, ValueError, RuntimeError):
        pass
    return None


def in_project(value, root):
    if not isinstance(value, str):
        return False
    path = Path(value)
    return path.is_absolute() and path.resolve(strict=True) == root


def transcript_records(payload, store):
    """Yield candidate messages. Callers must validate the whole file before writing."""
    if not isinstance(payload, dict):
        raise ValueError("Expected a hook event object")
    root = enrolled_project()
    if not in_project(payload.get("cwd"), root):
        raise ValueError("Hook event belongs to a different project")
    if checked_file(store / ".capture-enabled").read_bytes() != b"yes\n":
        raise ValueError("Capture is disabled")
    session_id = payload.get("session_id")
    if not isinstance(session_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,127}", session_id):
        raise ValueError("Invalid session ID")
    path = checked_file(transcript_store(root) / f"{session_id}.jsonl")
    supplied_path = payload.get("transcript_path")
    if not isinstance(supplied_path, str) or Path(supplied_path) != path:
        raise ValueError("Unexpected transcript path")

    with path.open(encoding="utf-8") as source:
        for line in source:
            if not line.strip():
                continue
            record = json.loads(line)
            if not isinstance(record, dict):
                raise ValueError("Invalid transcript record")
            is_message = record.get("type") in ("user", "assistant")
            if (is_message or "cwd" in record) and not in_project(record.get("cwd"), root):
                raise ValueError("Transcript record belongs to a different project")
            if is_message:
                if record.get("sessionId") != session_id:
                    raise ValueError("Transcript record belongs to a different session")
                message = record.get("message")
                if isinstance(message, dict):
                    yield record["type"], message.get("content")


def message_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(block["text"] for block in content if isinstance(block, dict)
                         and block.get("type") == "text" and isinstance(block.get("text"), str))
    return ""
