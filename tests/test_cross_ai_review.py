#!/usr/bin/env python3
"""Exercise the review runner against temporary Git data and fake CLIs."""

import hashlib
import json
import os
from pathlib import Path
import pty
import select
import shutil
import subprocess
import sys
import tempfile

RUNNER = Path(__file__).resolve().parents[1] / "scripts" / "cross-ai-review.sh"
FAKE = """#!/usr/bin/env python3
import json
import os
from pathlib import Path
import sys

name = Path(sys.argv[0]).name
log = Path(sys.argv[0]).resolve().parents[1] / "logs"
args = sys.argv[1:]
if name == "codex":
    assert args[:4] == ["--no-daemon", "--ask-for-approval", "never", "exec"]
    assert args[-1] == "-"
    permitted_switches = {
        "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "--ignore-rules",
    }
    permitted_values = {
        "--sandbox": {"read-only"}, "--color": {"never"}, "-c": {"web_search=disabled"},
        "--disable": {
            "shell_tool", "unified_exec", "plugins", "apps", "hooks", "memories",
            "multi_agent", "multi_agent_v2", "browser_use", "in_app_browser",
            "image_generation", "view_image",
        },
    }
    options = iter(args[4:-1])
else:
    permitted_switches = {
        "--print", "--restricted", "--safe-mode", "--strict-mcp-config", "--no-chrome",
        "--no-session-persistence", "--disable-slash-commands",
    }
    permitted_values = {
        "--input-format": {"text"}, "--tools": {""}, "--setting-sources": {""},
        "--mcp-config": {'{"mcpServers":{}}'}, "--permission-prompts": {"none"},
    }
    options = iter(args)
switches = set()
values = {option: set() for option in permitted_values}
for option in options:
    if option in permitted_switches:
        switches.add(option)
    else:
        assert option in permitted_values
        value = next(options)
        assert value in permitted_values[option]
        values[option].add(value)
assert switches == permitted_switches and values == permitted_values
request = sys.stdin.buffer.read()
assert request.startswith(b"Review the Git patch below.")
assert not {"GITHUB_TOKEN", "ANTHROPIC_API_KEY", "CODEX_HOME", "CLAUDE_CONFIG_DIR"} & os.environ.keys()
(log / (name + ".request")).write_bytes(request)
(log / (name + ".cwd")).write_text(os.getcwd())
mode_file = log / "mode"
mode = mode_file.read_text() if mode_file.exists() else "success"
if mode == "exit":
    print("diagnostic request excerpt", file=sys.stderr)
    sys.exit(7)
if mode != "empty":
    print("Checked the supplied patch.")
if mode not in {"empty", "partial"}:
    print("REVIEW_COMPLETE")
"""


def check():
    with tempfile.TemporaryDirectory() as directory:
        scratch = Path(directory)
        repo = scratch / "repo"
        repo.mkdir()
        fake_bin = scratch / "bin"
        fake_bin.mkdir()
        logs = scratch / "logs"
        logs.mkdir()
        env = {
            **{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
            "PATH": f"{fake_bin}{os.pathsep}{os.environ['PATH']}",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        for key in (
            "OPENAI_BASE_URL", "OPENAI_API_BASE", "CODEX_API_BASE", "ANTHROPIC_BASE_URL",
            "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY",
        ):
            env.pop(key, None)
        for name in ("codex", "claude"):
            executable = fake_bin / name
            executable.write_text(FAKE)
            executable.chmod(0o700)

        def git(*args):
            return subprocess.check_output(["git", *args], cwd=repo, env=env).decode().strip()

        def run(*args, **environment):
            return subprocess.run(
                [sys.executable, str(RUNNER), *args], cwd=repo,
                env={**env, **environment}, capture_output=True,
            )

        git("init", "-q", "-b", "main")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.com")
        tracked = repo / "tracked.txt"
        tracked.write_text("base\n")
        git("add", "tracked.txt")
        git("commit", "-qm", "base")
        base = git("rev-parse", "HEAD")
        git("switch", "-qc", "feature")
        tracked.write_text("feature\n")
        git("commit", "-qam", "feature")
        commit = git("rev-parse", "HEAD")
        tracked.write_text("feature\nstaged\n")
        git("add", "tracked.txt")
        tracked.write_text("feature\nunstaged\n")
        (repo / "untracked.txt").write_text("untracked\n")

        preview = run()
        assert preview.returncode == 0, preview.stderr
        assert b"# Staged changes" in preview.stdout
        assert b"# Unstaged changes" in preview.stdout
        assert b"+staged\n" in preview.stdout and b"-staged\n+unstaged\n" in preview.stdout
        assert b"untracked" not in preview.stdout
        digest = hashlib.sha256(preview.stdout).hexdigest()
        approval = ("--expect-sha256", digest)
        assert digest.encode() in preview.stderr
        assert run("--reviewers", "codex,claude", "--dry-run").stdout == preview.stdout
        assert run("--reviewers", "codex").returncode == 2
        assert run("--reviewers", "codex", "--expect-sha256", "invalid").returncode == 2
        mismatch = run("--reviewers", "codex", "--expect-sha256", "0" * 64)
        assert mismatch.returncode != 0 and b"differs" in mismatch.stderr
        override = run("--reviewers", "claude", *approval, ANTHROPIC_BASE_URL="https://example.com")
        assert override.returncode != 0 and b"ANTHROPIC_BASE_URL" in override.stderr
        assert b"https://example.com" not in override.stderr
        assert not list(logs.iterdir())

        base_preview = run("--base", "main", "--dry-run")
        commit_preview = run("--commit", commit, "--dry-run")
        assert base_preview.returncode == commit_preview.returncode == 0
        assert base_preview.stdout == commit_preview.stdout
        assert b"+feature" in commit_preview.stdout and b"+staged" not in commit_preview.stdout
        assert b"+base" in run("--commit", base, "--dry-run").stdout
        assert run("--uncommitted", "--base", "main").returncode == 2
        assert run("--reviewers", "gemini").returncode == 2
        assert run("--base", "missing").returncode != 0
        assert run("--commit", git("rev-parse", "HEAD:tracked.txt")).returncode != 0

        focus = "test focus\nsecond line"
        result = run(
            "--reviewers", "codex,claude", *approval, "--focus", focus,
            GITHUB_TOKEN="fake-token", ANTHROPIC_API_KEY="fake-key",
            CODEX_HOME="test-config", CLAUDE_CONFIG_DIR="test-config",
        )
        assert result.returncode == 0, (result.stdout, result.stderr)
        assert b"## codex" in result.stdout and b"## claude" in result.stdout
        assert b"Verify findings" in result.stdout
        codex = (logs / "codex.request").read_bytes()
        assert codex == (logs / "claude.request").read_bytes()
        context, patch = codex.split(b"Git patch follows through the end of the input.\n", 1)
        assert patch == preview.stdout and json.dumps(focus).encode() in context
        assert len({(logs / f"{name}.cwd").read_text() for name in ("codex", "claude")}) == 2

        for mode in ("empty", "partial", "exit"):
            (logs / "mode").write_text(mode)
            result = run("--reviewers", "codex", *approval)
            assert result.returncode != 0 and b"## codex (incomplete)" in result.stdout
            assert b"diagnostic request excerpt" not in result.stderr

        (fake_bin / "claude").rename(fake_bin / "claude-unused")
        for entry in logs.iterdir():
            entry.unlink()
        isolated = scratch / "missing-provider"
        isolated.mkdir()
        (isolated / "git").symlink_to(shutil.which("git", path=env["PATH"]))
        (isolated / "python3").symlink_to(sys.executable)
        (isolated / "codex").symlink_to(fake_bin / "codex")
        result = run("--reviewers", "codex,claude", *approval, PATH=str(isolated))
        assert result.returncode != 0 and b"Missing reviewer CLI: claude" in result.stderr
        assert not list(logs.iterdir())

        git_program = shutil.which("git", path=env["PATH"])
        git_wrapper = fake_bin / "git"
        git_wrapper.write_text(
            f"""#!/usr/bin/env python3
import subprocess
import sys

program = {git_program!r}
args = sys.argv[1:]
subprocess.run([program, *args], check=True)
if "diff" in args and "--cached" in args:
    subprocess.run([program, "add", "--", "tracked.txt"], check=True)
"""
        )
        git_wrapper.chmod(0o700)
        result = run("--reviewers", "codex", *approval)
        assert result.returncode != 0 and b"index changed" in result.stderr
        assert not list(logs.iterdir())
        git_wrapper.unlink()

        tracked.write_text("feature\n\x1b[2Jconcealed\u202e\n")
        assert b"\x1b[2J" in run("--dry-run").stdout
        master, slave = pty.openpty()
        try:
            result = subprocess.run(
                [sys.executable, str(RUNNER), "--dry-run"], cwd=repo, env=env,
                stdout=slave, stderr=subprocess.PIPE,
            )
            terminal = b""
            while select.select([master], [], [], 0)[0]:
                terminal += os.read(master, 4096)
        finally:
            os.close(slave)
            os.close(master)
        assert result.returncode == 0, result.stderr
        assert b"\\x1b[2J" in terminal and b"\\u202e" in terminal and b"\x1b" not in terminal, terminal

        tracked.write_bytes(b"\x00binary")
        assert b"Binary changes" in run("--dry-run").stderr
        tracked.write_text("x" * (128 * 1024 + 1))
        assert b"Patch exceeds" in run("--reviewers", "codex", *approval).stderr
        assert not list(logs.iterdir())
        git("restore", "--staged", "--worktree", "tracked.txt")
        assert b"no tracked patch" in run().stderr

        blob = git("rev-parse", "HEAD:tracked.txt")
        entries = "".join(f"100644 {blob} {stage}\tconflict.txt\n" for stage in (2, 3))
        subprocess.run(["git", "update-index", "--index-info"], cwd=repo, env=env,
                       input=entries, text=True, check=True)
        result = run("--dry-run")
        assert result.returncode != 0 and b"merge conflicts" in result.stderr

    print("Offline review runner checks passed.")


if __name__ == "__main__":
    check()
