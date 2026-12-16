"""Install a selected set of local rules and hooks.  No downloads or account changes."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import sys
import tempfile

from hooks.project_notes import notes_store

SOURCE = Path(__file__).resolve().parent
ROOT = Path.home() / ".claude"


def parse():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--starter", action="store_true", help="basic rules and two file hooks (default)")
    group.add_argument("--advanced", action="store_true", help="also install review and memory tools")
    parser.add_argument("--bootstrap-project", type=Path, metavar="DIR", help="initialize separate notes")
    parser.add_argument("--capture", action="store_true", help="allow transcript copies for this project")
    parser.add_argument("--dry-run", action="store_true", help="show changes without writing")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--force", action="store_true", help="back up and replace conflicting pack files")
    actions.add_argument("--uninstall", action="store_true", help="remove only unchanged files recorded by v2")
    args = parser.parse_args()
    if args.bootstrap_project and (not args.advanced or args.uninstall):
        parser.error("use --advanced --bootstrap-project DIR to initialize notes")
    if args.capture and not args.bootstrap_project:
        parser.error("capture needs --advanced --bootstrap-project DIR")
    return args


def selected(args):
    items = ["rules/working-agreement.md", "hooks/cc-read-injection-scanner.js",
             "hooks/cc-write-injection-guard.js"]
    if args.advanced:
        items.extend(["rules/multi-ai-harness.md", "rules/codex-adversarial-review.md",
                      "rules/opus-fallback-implementation.md", "agents/codex-reviewer.md",
                      "scripts/cross-ai-review.sh", "hooks/memory_health_audit.py",
                      "hooks/project_notes.py", "hooks/cc-context-monitor.js", "hooks/cc-statusline.js"])
    if args.capture:
        items.extend(["hooks/session_snapshot.py", "hooks/precompact_session_log.py"])
    return items


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe(path):
    if not path.is_relative_to(ROOT) or ".." in path.parts:
        raise SystemExit("Refusing an invalid install path")
    for part in (path, *path.parents):
        if part == ROOT.parent:
            break
        if part != path and part.exists() and not part.is_dir():
            raise SystemExit(f"Expected a directory at {part}")
        if part.is_symlink():
            raise SystemExit(f"Refusing a symlink at {part}")
    return path


def write(path, data, mode=0o600, before_replace=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temporary = Path(tmp.name)
        try:
            tmp.write(data)
            tmp.close()
            temporary.chmod(mode)
            if before_replace is not None:
                before_replace()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode()


def file_contents(path):
    try:
        if path.exists() and not path.is_file():
            raise SystemExit(f"Expected a regular file at {path}")
        return path.read_bytes()
    except FileNotFoundError:
        return None


def decode(path, contents, default):
    if contents is None:
        return default
    try:
        value = json.loads(contents.decode("utf-8"))
    except ValueError:
        raise SystemExit(f"Invalid JSON in {path}") from None
    if not isinstance(value, dict):
        raise SystemExit(f"Expected a JSON object in {path}")
    return value


def load(path, default):
    return decode(path, file_contents(path), default)


def check_settings(path, expected):
    if file_contents(safe(path)) != expected:
        raise SystemExit("settings.json changed during setup. Retry with the current settings.")


def hook_groups(config):
    events = config.get("hooks", {})
    if not isinstance(events, dict):
        raise SystemExit("Expected a hooks object in settings.json")
    for event, entries in events.items():
        if not isinstance(entries, list):
            raise SystemExit(f"Expected an array for {event} in settings.json")
        for group in entries:
            if (not isinstance(group, dict) or not isinstance(group.get("hooks"), list)
                    or any(not isinstance(hook, dict) for hook in group["hooks"])):
                raise SystemExit(f"Invalid hook group for {event} in settings.json")
    return events


def read_receipt(path):
    state = load(path, {"files": {}, "hooks": []})
    files = state.get("files")
    hooks = state.get("hooks")
    allowed = selected(argparse.Namespace(advanced=True, capture=True))
    if (not isinstance(files, dict) or not isinstance(hooks, list)
            or any(rel not in allowed or not isinstance(value, str)
                   or len(value) != 64 or any(c not in "0123456789abcdef" for c in value)
                   for rel, value in files.items())
            or any(not isinstance(record, list) or len(record) != 2
                   or not isinstance(record[0], str) or not isinstance(record[1], dict)
                   for record in hooks)
            or ("status" in state and not isinstance(state["status"], dict))):
        raise SystemExit("Invalid v2 installation record")
    return state


def command_words(command):
    try:
        return shlex.split(command) if isinstance(command, str) else []
    except ValueError:
        return []


def retained_commands(config):
    for entries in hook_groups(config).values():
        for group in entries:
            for hook in group["hooks"]:
                yield hook.get("command")
    status = config.get("statusLine")
    if isinstance(status, dict):
        yield status.get("command")


def wire(config, state, items):
    fragment = load(SOURCE / "settings.json.fragment", {})
    events = hook_groups(config)
    config["hooks"] = events

    def render(command):
        engine, _, path = command.partition(" ")
        relative = path.removeprefix("__HOME__/.claude/")
        if relative not in items:
            return None
        return engine + " " + shlex.quote(str(ROOT / relative))

    for event, entries in fragment.get("hooks", {}).items():
        for entry in entries:
            hook = entry["hooks"][0]
            cmd = render(hook["command"])
            if cmd is None:
                continue
            existing = events.setdefault(event, [])
            words = command_words(cmd)
            matches = [group for group in existing for h in group["hooks"]
                       if command_words(h.get("command")) == words]
            if matches:
                if not any(group.get("matcher") == entry.get("matcher") for group in matches):
                    raise SystemExit(f"Review the existing {event} matcher for {cmd}.")
                continue
            hook["command"] = cmd
            existing.append(entry)
            if [event, entry] not in state["hooks"]:
                state["hooks"].append([event, entry])
    status_line = fragment.get("statusLine")
    status = render(status_line["command"]) if status_line else None
    if status and "statusLine" not in config:
        config["statusLine"] = {"type": "command", "command": status}
        state["status"] = config["statusLine"]


def notes(args, updates):
    project = args.bootstrap_project.expanduser().resolve(strict=True)
    if not project.is_dir() or project == Path("/") or project == Path.home().resolve():
        raise SystemExit("Select one project directory")
    try:
        store = safe(notes_store(project))
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from None
    binding = safe(store / ".notes-root")
    if binding.exists() and binding.read_bytes() != os.fsencode(project):
        raise SystemExit("This notes directory already belongs to a different project")
    memory = safe(store / "memory")
    if memory.exists() and not binding.exists() and any(memory.iterdir()):
        raise SystemExit("Existing notes found. Review those notes separately before migration.")
    updates[binding] = os.fsencode(project)
    if args.capture:
        updates[safe(store / ".capture-enabled")] = b"yes\n"
    for relative, data in [
        ("MEMORY.md", (SOURCE / "memory-system/MEMORY.md.template").read_bytes()),
        ("project/index.md", b"---\nname: Decisions\ndescription: Current project decisions\ntype: project\n---\n\n# Decisions\n"),
        ("testing/index.md", b"---\nname: Checks\ndescription: How to test this project\ntype: reference\n---\n\n# Checks\n")]:
        target = safe(memory / relative)
        if not target.exists():
            updates[target] = data


def plan_uninstall(config, state, receipt, updates):
    events = hook_groups(config)
    for event, entry in state["hooks"]:
        entries = events.get(event, [])
        if entry in entries:
            entries.remove(entry)
    if "status" in state and state["status"] == config.get("statusLine"):
        del config["statusLine"]

    commands = [cmd for cmd in retained_commands(config) if isinstance(cmd, str)]
    unchanged = {}
    retained = {}
    for rel, old_hash in state["files"].items():
        file = safe(ROOT / rel)
        if not file.exists():
            continue
        if not file.is_file():
            raise SystemExit(f"Expected a regular file at {file}")
        if digest(file.read_bytes()) != old_hash:
            continue
        unchanged[rel] = file
        if any(file.name in cmd or any(Path(word).name == file.name for word in command_words(cmd))
               for cmd in commands):
            retained[rel] = old_hash
            print("Keep referenced file", file)

    notes_helper = "hooks/project_notes.py"
    if notes_helper in unchanged:
        for script in ("hooks/memory_health_audit.py", "hooks/session_snapshot.py",
                       "hooks/precompact_session_log.py"):
            if script in retained or (script not in unchanged and safe(ROOT / script).exists()):
                retained[notes_helper] = state["files"][notes_helper]
                print("Keep project notes helper", unchanged[notes_helper])
                break

    removals = [file for rel, file in unchanged.items() if rel not in retained]
    if retained:
        updates[receipt] = encode({"files": retained, "hooks": []})
    else:
        removals.append(receipt)
    return removals


def main():
    args = parse()
    if sys.version_info < (3, 9):
        raise SystemExit("Use Python 3.9 or newer.")
    os.umask(0o077)
    settings = safe(ROOT / "settings.json")
    receipt = safe(ROOT / ".setup-v2.json")
    state = read_receipt(receipt)
    original_settings = file_contents(settings)
    config = decode(settings, original_settings, {})
    before = encode(config)
    updates = {}
    removals = []
    if args.uninstall:
        if not receipt.exists():
            raise SystemExit("No v2 installation record. Nothing removed.")
        removals = plan_uninstall(config, state, receipt, updates)
    else:
        items = selected(args)
        for rel in items:
            dest = safe(ROOT / rel)
            data = (SOURCE / rel).read_bytes()
            if dest.exists():
                if not dest.is_file():
                    raise SystemExit(f"Expected a regular file at {dest}")
                if data == dest.read_bytes():
                    continue
                if not args.force:
                    raise SystemExit(f"Conflict at {dest}. Review it before using --force.")
            updates[dest] = data
            state["files"][rel] = digest(data)
        if args.bootstrap_project:
            notes(args, updates)
        files_receipt = encode(state)
        wire(config, state, items)
        updates[receipt] = encode(state)
    if before != encode(config):
        updates[settings] = encode(config)
    receipt_update = updates.pop(receipt, None)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    pending = {}
    for path, data in updates.items():
        if path.exists():
            if not path.is_file():
                raise SystemExit(f"Expected a regular file at {path}")
            if path.read_bytes() == data:
                continue
        backup = None
        if path.exists() and path != receipt:
            backup = safe(ROOT / "setup-backups" / stamp / path.relative_to(ROOT))
        pending[path] = (data, backup)
    check_settings(settings, original_settings)
    if not args.uninstall and file_contents(receipt) != files_receipt:
        # Record planned copies for retry. Settings ownership follows a successful write.
        pending = {receipt: (files_receipt, None), **pending}
    for path, (data, backup) in pending.items():
        if backup is not None:
            print("Backup", backup)
            if not args.dry_run:
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, backup)
        print("Write", path)
        if not args.dry_run:
            if path == settings:
                write(path, data, before_replace=lambda: check_settings(settings, original_settings))
            else:
                write(path, data, 0o700 if path.suffix in {".js", ".py", ".sh"} else 0o600)
    for path in removals:
        print("Remove", path)
        if not args.dry_run:
            check_settings(settings, updates.get(settings, original_settings))
            path.unlink()
    if receipt_update is not None and file_contents(receipt) != receipt_update:
        if receipt not in pending:
            print("Write", receipt)
        if not args.dry_run:
            try:
                write(receipt, receipt_update)
            except OSError:
                if not args.uninstall and settings in pending:
                    # Roll back only the settings we wrote, preserving a concurrent edit.
                    check_settings(settings, updates[settings])
                    if original_settings is None:
                        settings.unlink()
                    else:
                        write(settings, original_settings,
                              before_replace=lambda: check_settings(settings, updates[settings]))
                raise
    print("Preview only. No files changed." if args.dry_run else "Done. Restart open sessions.")


if __name__ == "__main__":
    main()
