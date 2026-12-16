"""Scan a source tree locally without printing matched values."""
import argparse
from pathlib import Path
import re
import stat
import sys

MAX_FILE_BYTES = 4_000_000
RULES = {
    "home directory": r"(?:/(?:Users|home)/[a-z0-9_.-]+|[a-z]:\\Users\\[^\\\s]+)",
    "URI credential": r"[a-z0-9+.-]://[^\s/:@?#]*:[^\s/@?#]+@",
    "address": r"\b(?:\d{1,3}\.){3}\d{1,3}\b(?!\.\d)",
    "credential": r"(?:\b(?:sk-|gh[pousr]_|github_pat_|glsa_|xox[baprs]-|AIza|AKIA)[a-z0-9_-]{16,}|"
                  r"-----BEGIN [A-Z ]*PRIVATE KEY-----|eyJ[\w-]{18,}\.[\w-]{18,}\.|"
                  r"\b[0-9a-f]{32}\.[a-z0-9]{16,}\b)",
    "literal assignment": r"""(?:api[_-]?key|token|password|secret)["']?\s*[:=]\s*["']?[A-Za-z0-9_-]{16,}""",
}
CHECKS = {kind: re.compile(pattern, re.I) for kind, pattern in RULES.items()}
EMAIL = re.compile(
    r"(?<=[\w.+-])@((?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,})(?![\w-]|\.[\w-])",
    re.I,
)
EXAMPLE_DOMAINS = {"example.com", "example.org", "example.net"}


def finding(text, words):
    if any(word in text.casefold() for word in words):
        return "private term"
    if any(match[1].casefold() not in EXAMPLE_DOMAINS for match in EMAIL.finditer(text)):
        return "email"
    return next((kind for kind, pattern in CHECKS.items() if pattern.search(text)), None)


def safe_label(relative, words):
    if not finding(relative.as_posix(), words):
        return ascii(relative.as_posix())
    for parent in relative.parents:
        if parent == Path("."):
            break
        if not finding(parent.as_posix(), words):
            return f"withheld path under {ascii(parent.as_posix())}"
    return "withheld path under scan root"


def scan(root, words):
    findings = 0
    count = 0
    incomplete = False
    pending = [root]
    while pending:
        here = pending.pop()
        if here == root:
            directory = "scan root"
        else:
            directory = safe_label(here.relative_to(root), words)
        try:
            entries = sorted(here.iterdir())
        except OSError:
            print(f"{directory} (cannot list directory)", file=sys.stderr)
            incomplete = True
            continue

        for path in entries:
            if here == root and path.name == ".git":
                continue
            relative = path.relative_to(root)
            label = safe_label(relative, words)
            if finding(relative.as_posix(), words):
                print(f"{label} (sensitive path)")
                findings += 1
                continue
            try:
                info = path.lstat()
                if stat.S_ISLNK(info.st_mode):
                    print(f"{label} (symlink)")
                    findings += 1
                    continue
                if path.name == ".env" or path.name.startswith(".env."):
                    print(f"{label} (environment file or directory)")
                    findings += 1
                    continue
                if stat.S_ISDIR(info.st_mode):
                    try:
                        (path / ".git").lstat()
                    except FileNotFoundError:
                        pending.append(path)
                    else:
                        print(f"{label} (nested repository) contents skipped")
                        findings += 1
                    continue
                if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_FILE_BYTES:
                    print(f"{label} (requires manual inspection)")
                    findings += 1
                    continue
                with path.open("rb") as stream:
                    data = stream.read(MAX_FILE_BYTES + 1)
                if len(data) > MAX_FILE_BYTES or b"\0" in data:
                    print(f"{label} (requires manual inspection)")
                    findings += 1
                    continue
                text = "\n".join(data.decode("utf-8").splitlines())
            except OSError:
                print(f"{label} (cannot inspect path)", file=sys.stderr)
                incomplete = True
                continue
            except UnicodeDecodeError:
                print(f"{label} (invalid UTF-8)", file=sys.stderr)
                incomplete = True
                continue
            count += 1
            assignments = set()
            start, line_number = 0, 1
            for match in CHECKS["literal assignment"].finditer(text):
                line_number += text.count("\n", start, match.start())
                assignments.add(line_number)
                start = match.start()
            for number, line in enumerate(text.split("\n"), 1):
                kind = finding(line, words)
                if not kind and number in assignments:
                    kind = "literal assignment"
                if kind:
                    findings += 1
                    print(f"{label}:{number} ({kind})")

    print(f"Text files checked: {count}. Items to inspect: {findings}.")
    if incomplete or not (count or findings):
        if not incomplete:
            print("No text files or items to inspect.", file=sys.stderr)
        return 2
    return int(bool(findings))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", nargs="?", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--private-terms", type=Path, help="external text file, one literal per line")
    args = parser.parse_args()
    if args.tree.is_symlink():
        parser.error("select a directory without using a symlink")
    root = args.tree.resolve(strict=True)
    if not root.is_dir():
        parser.error("select a directory")
    words = []
    if args.private_terms:
        source = args.private_terms.resolve(strict=True)
        if source.is_relative_to(root):
            parser.error("private terms must live outside the tree")
        words = [line.strip().casefold() for line in source.read_text(encoding="utf-8").splitlines() if line.strip()]
        if not words:
            parser.error("private term list is empty")
    else:
        print("Generic checks only. No private terms supplied.", file=sys.stderr)
    return scan(root, words)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, UnicodeError, RuntimeError):
        print("Scan incomplete. Check paths, permissions and text encoding.", file=sys.stderr)
        sys.exit(2)
