"""Offline checks. Each case gets its own home and synthetic project."""
import json
import os
import re
from pathlib import Path
import subprocess
import tempfile
import unittest

PACK = Path(__file__).resolve().parents[1]


class Profiles(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.home = Path(box.name).resolve() / "reader's folder"
        self.env = {"HOME": str(self.home), "PATH": os.environ["PATH"],
                    "PYTHONDONTWRITEBYTECODE": "1"}
        self.config = self.home / ".claude"

    def install(self, *args, success=True):
        result = subprocess.run([str(PACK / "install.sh"), *args],
                                env=self.env, text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_default_is_starter(self):
        self.install("--dry-run")
        self.assertFalse(self.home.exists())
        self.install()
        self.assertTrue((self.config / "rules/working-agreement.md").exists())
        self.assertFalse((self.config / "agents").exists())
        self.assertFalse((self.home / ".local/bin").exists())
        self.assertNotIn("UserPromptSubmit", json.loads(
            (self.config / "settings.json").read_text())["hooks"])

    def test_upgrade_preserves_custom_settings(self):
        self.config.mkdir(parents=True)
        config = self.config / "settings.json"
        config.write_text('{"statusLine":{"command":"mine"},"model":"custom"}')
        self.install("--starter")
        self.install("--advanced")
        first = json.loads(config.read_text())
        self.install("--advanced")
        self.assertEqual(first, json.loads(config.read_text()))
        self.assertEqual(first["statusLine"]["command"], "mine")
        self.assertEqual(first["model"], "custom")
        self.assertEqual(len(first["hooks"]["PreToolUse"]), 1)
        self.assertTrue((self.config / "scripts/cross-ai-review.sh").exists())
        self.assertNotIn("PreCompact", first["hooks"])

    def test_failed_receipt_finalization_does_not_leave_hooks(self):
        script = """
import install
write = install.write
def fault(path, data, *args, **kwargs):
    if path.name == ".setup-v2.json" and install.json.loads(data)["hooks"]:
        raise OSError("Synthetic receipt failure")
    return write(path, data, *args, **kwargs)
install.write = fault
install.main()
"""
        self.config.mkdir(parents=True)
        settings = self.config / "settings.json"
        for original in (None, b'{"model":"mine"}'):
            if original is not None:
                settings.write_bytes(original)
            result = subprocess.run(["python3", "-B", "-c", script], cwd=PACK,
                                    env=self.env, capture_output=True, text=True)
            self.assertIn("Synthetic receipt failure", result.stderr)
            self.assertEqual(settings.read_bytes() if settings.exists() else None, original)
            self.install("--uninstall")
            self.assertFalse((self.config / "hooks/cc-read-injection-scanner.js").exists())

    def test_failed_hook_copy_keeps_file_receipt(self):
        script = """
import install
write = install.write
def fault(path, *args, **kwargs):
    if path.parent.name == "hooks":
        raise OSError("Synthetic copy failure")
    return write(path, *args, **kwargs)
install.write = fault
install.main()
"""
        result = subprocess.run(["python3", "-B", "-c", script], cwd=PACK,
                                env=self.env, capture_output=True, text=True)
        self.assertIn("Synthetic copy failure", result.stderr)
        rule = self.config / "rules/working-agreement.md"
        self.assertTrue(rule.is_file())
        self.install()
        self.install("--uninstall")
        self.assertFalse(rule.exists())

    def test_install_conflicts_stop_before_copy(self):
        self.config.mkdir(parents=True)
        hooks = self.config / "hooks"
        hooks.write_text("Keep this.")
        self.install("--dry-run", success=False)
        self.install(success=False)
        self.assertFalse((self.config / "rules").exists())
        self.assertEqual(hooks.read_text(), "Keep this.")

    def test_narrow_hook_matcher_requires_review(self):
        self.install()
        settings = self.config / "settings.json"
        config = json.loads(settings.read_text())
        config["hooks"]["PreToolUse"][0]["matcher"] = "Write"
        settings.write_text(json.dumps(config))
        self.install(success=False)
        self.assertEqual(json.loads(settings.read_text()), config)

    def test_invalid_settings_stop_before_copy(self):
        self.config.mkdir(parents=True)
        (self.config / "settings.json").write_text("{")
        self.install("--advanced", success=False)
        self.assertFalse((self.config / "rules").exists())

    def test_enrollment_rejects_home_reached_through_symlink(self):
        self.home.mkdir()
        alias = self.home.parent / "home-alias"
        alias.symlink_to(self.home, target_is_directory=True)
        self.env["HOME"] = str(alias)
        self.install("--advanced", "--bootstrap-project", str(alias), "--capture", success=False)
        self.assertFalse(self.config.exists())

    def test_install_preserves_settings_changed_during_backup(self):
        self.config.mkdir(parents=True)
        settings = self.config / "settings.json"
        settings.write_text('{"model":"original"}')
        script = """
import install

copy = install.shutil.copy2
def edit_settings(source, destination):
    copy(source, destination)
    source.write_text('{"model":"concurrent"}')

install.shutil.copy2 = edit_settings
install.main()
"""
        result = subprocess.run(["python3", "-B", "-c", script], cwd=PACK, env=self.env,
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("settings.json changed", result.stderr)
        self.assertEqual(json.loads(settings.read_text()), {"model": "concurrent"})
        receipt = json.loads((self.config / ".setup-v2.json").read_text())
        self.assertEqual(receipt["hooks"], [])
        self.assertNotIn("status", receipt)
        self.install()
        self.assertEqual(json.loads(settings.read_text())["model"], "concurrent")
        self.install("--uninstall")
        self.assertFalse((self.config / "hooks/cc-read-injection-scanner.js").exists())

    def test_scoped_capture(self):
        project = self.home / "library"
        project.mkdir(parents=True)
        sibling = self.home / "library-other"
        sibling.mkdir()
        self.install("--advanced", "--bootstrap-project", str(project), "--capture")
        store = self.config / "projects" / re.sub(r"[^a-zA-Z0-9]", "-", str(project))
        transcript = store / "example-session.jsonl"
        elsewhere = sibling / transcript.name
        record = {"type": "user", "cwd": str(project), "sessionId": "example-session",
                  "message": {"content": "Plan the reading room."}}
        line = json.dumps(record) + "\n"
        env = dict(self.env, AI_MEMORY_PROJECT_ROOT=str(project))
        event = {"cwd": str(project), "session_id": "example-session",
                 "transcript_path": str(transcript)}
        log = store / "memory/meta/session_log.md"
        snapshots = store / "memory/meta/session_snapshots"

        def invoke(changes=None):
            for name in ("precompact_session_log.py", "session_snapshot.py"):
                subprocess.run(["python3", str(self.config / "hooks" / name)],
                               input=json.dumps(dict(event, **(changes or {}))),
                               text=True, env=env, check=True)

        def assert_no_capture():
            self.assertFalse(log.exists())
            self.assertFalse(snapshots.exists())
            self.assertFalse((store / ".session-save-ts").exists())

        elsewhere.write_text(line)
        invoke({"transcript_path": str(elsewhere)})
        assert_no_capture()
        transcript.symlink_to(elsewhere)
        invoke()
        assert_no_capture()
        transcript.unlink()

        for bad_record in (dict(record, cwd=str(sibling)), dict(record, cwd=None),
                           dict(record, sessionId="another-session")):
            transcript.write_text(line + json.dumps(bad_record) + "\n")
            invoke()
            assert_no_capture()
        transcript.write_text(line + "{")
        invoke()
        assert_no_capture()

        transcript.write_text(line)
        invoke({"cwd": str(sibling)})
        invoke({"session_id": "../example-session"})
        assert_no_capture()

        marker = store / ".capture-enabled"
        marker.unlink()
        elsewhere.write_text("yes\n")
        marker.symlink_to(elsewhere)
        invoke()
        assert_no_capture()
        marker.unlink()
        marker.write_text("yes\n")
        elsewhere.write_text("Preserve this file.")
        log.parent.mkdir()
        log.symlink_to(elsewhere)
        invoke()
        self.assertEqual(elsewhere.read_text(), "Preserve this file.")
        self.assertFalse(snapshots.exists())
        log.unlink()

        invoke()
        self.assertIn("Plan the reading room.", log.read_text())
        snapshot, = snapshots.glob("*.md")
        self.assertIn("Plan the reading room.", snapshot.read_text())

    def test_project_slug_collision_gets_separate_notes(self):
        first = self.home / "art-room"
        second = self.home / "art/room"
        first.mkdir(parents=True)
        second.mkdir(parents=True)
        for project in (first, second, second):
            self.install("--advanced", "--bootstrap-project", str(project))
        bindings = list((self.config / "projects").glob("*/.notes-root"))
        self.assertEqual({binding.read_text() for binding in bindings}, {str(first), str(second)})
        self.assertEqual(len(bindings), 2)

    def test_repeated_audit_and_unlinked_notes(self):
        project = self.home / "drawing"
        project.mkdir(parents=True)
        self.install("--advanced", "--bootstrap-project", str(project))
        store, = (self.config / "projects").iterdir()
        memory = store / "memory"
        meta = memory / "meta"

        def audit(expected):
            result = subprocess.run(
                ["python3", "-B", str(self.config / "hooks/memory_health_audit.py"), "--strict"],
                env={**self.env, "AI_MEMORY_PROJECT_ROOT": str(project)},
                text=True, capture_output=True)
            report = (meta / "memory_health_report.md").read_text()
            self.assertEqual(result.returncode, expected, result.stderr + report)
            return report

        audit(0)
        report = audit(0)
        self.assertNotIn("launchctl", report)
        self.assertNotIn("ai_memory_health_audit.py", report)
        self.assertFalse((meta / "index.md").exists())
        template = (memory / "testing/index.md").read_text()
        for name in ("session_log.md", "memory_cleanup_log.md", "session_log_archive_2026-01-01.md"):
            (meta / name).write_text(template)
        audit(0)
        invalid = meta / "session_log_archive_2026-02-30.md"
        invalid.write_text(template)
        self.assertIn(invalid.name, audit(1))
        invalid.unlink()
        (meta / "reason.md").write_text(template)
        report = audit(1)
        self.assertIn("meta/ has no index.md", report)
        self.assertIn("meta/reason.md", report)
        (meta / "index.md").write_text(template + "\n[Reason](reason.md)\n")
        audit(0)
        (memory / "project/memory_health_report.md").write_text(template)
        self.assertIn("project/memory_health_report.md", audit(1))
        (memory / "project/memory_health_report.md").unlink()
        index = memory / "MEMORY.md"
        saved = index.read_text()
        index.write_text(saved + "\n[Missing](missing.md)\n")
        self.assertIn("broken link in MEMORY.md", audit(1))
        index.write_text(saved)
        audit(0)
        self.assertFalse((store / ".capture-enabled").exists())

    def test_no_paid_retry_by_default(self):
        self.assertIn('KIMI_API_FALLBACK:-0', (PACK / 'wrappers/kimi-review').read_text())
        self.assertNotIn('MOONSHOT_API_KEY',
                         (PACK / 'scripts/codex-implementation-fallback.sh').read_text())

    def test_uninstall_keeps_local_work(self):
        self.install()
        rule = self.config / "rules/working-agreement.md"
        rule.write_text("My own rule")
        self.install("--uninstall")
        self.assertEqual(rule.read_text(), "My own rule")
        self.assertFalse((self.config / "hooks/cc-read-injection-scanner.js").exists())
        self.assertFalse(json.loads((self.config / "settings.json").read_text())["hooks"]["PreToolUse"])

    def test_uninstall_keeps_scripts_referenced_by_edited_settings(self):
        project = self.home / "library"
        project.mkdir(parents=True)
        self.install("--advanced", "--bootstrap-project", str(project), "--capture")
        settings = self.config / "settings.json"
        cfg = json.loads(settings.read_text())
        entry = cfg["hooks"]["PreCompact"][0]
        cfg["statusLine"]["command"] += " --custom"
        entry["hooks"][0]["timeout"] = 12
        settings.write_text(json.dumps(cfg))
        self.install("--uninstall")
        remaining = json.loads(settings.read_text())
        self.assertEqual(remaining["statusLine"], cfg["statusLine"])
        self.assertEqual(remaining["hooks"]["PreCompact"], [entry])
        for path in ("hooks/precompact_session_log.py", "hooks/project_notes.py",
                     "hooks/cc-statusline.js"):
            self.assertTrue((self.config / path).exists())
        self.assertFalse((self.config / "hooks/session_snapshot.py").exists())
        self.assertTrue((self.config / ".setup-v2.json").exists())

        del remaining["statusLine"]
        del remaining["hooks"]["PreCompact"]
        settings.write_text(json.dumps(remaining))
        self.install("--uninstall")
        self.assertFalse((self.config / "hooks/precompact_session_log.py").exists())
        self.assertFalse((self.config / "hooks/project_notes.py").exists())
        self.assertFalse((self.config / "hooks/cc-statusline.js").exists())
        self.assertFalse((self.config / ".setup-v2.json").exists())

    def test_failed_unlink_keeps_receipt_for_retry(self):
        self.install()
        receipt = self.config / ".setup-v2.json"
        original_receipt = receipt.read_bytes()
        settings = self.config / "settings.json"
        config = json.loads(settings.read_text())
        config["hooks"]["PreToolUse"][0]["hooks"][0]["timeout"] = 12
        settings.write_text(json.dumps(config))
        script = """
import install

unlink = install.Path.unlink
def fail_removal(path, *args, **kwargs):
    if path.name == "cc-read-injection-scanner.js":
        raise PermissionError("Synthetic unlink failure")
    return unlink(path, *args, **kwargs)

install.Path.unlink = fail_removal
install.main()
"""
        result = subprocess.run(["python3", "-B", "-c", script, "--uninstall"],
                                cwd=PACK, env=self.env, capture_output=True, text=True)
        self.assertIn("Synthetic unlink failure", result.stderr)
        self.assertEqual(receipt.read_bytes(), original_receipt)
        self.install("--uninstall")
        self.assertFalse((self.config / "hooks/cc-read-injection-scanner.js").exists())
        self.assertTrue((self.config / "hooks/cc-write-injection-guard.js").exists())

    def test_install_does_not_duplicate_equivalently_quoted_command(self):
        self.install()
        settings = self.config / "settings.json"
        cfg = json.loads(settings.read_text())
        hook = cfg["hooks"]["PreToolUse"][0]["hooks"][0]
        hook["command"] = f'  node "{self.config}/hooks/cc-write-injection-guard.js"  '
        settings.write_text(json.dumps(cfg))
        self.install()
        self.assertEqual(json.loads(settings.read_text())["hooks"]["PreToolUse"],
                         cfg["hooks"]["PreToolUse"])

    def test_uninstall_refuses_bad_receipt_path_before_writing(self):
        self.install()
        receipt = self.config / ".setup-v2.json"
        state = json.loads(receipt.read_text())
        state["files"]["../sentinel"] = "0" * 64
        receipt.write_text(json.dumps(state))
        settings = self.config / "settings.json"
        before = settings.read_bytes()
        self.install("--uninstall", success=False)
        self.assertEqual(settings.read_bytes(), before)
        self.assertTrue((self.config / "hooks/cc-write-injection-guard.js").exists())

        outside = self.home / "outside.json"
        receipt.rename(outside)
        receipt.symlink_to(outside)
        self.install("--uninstall", success=False)
        self.assertEqual(settings.read_bytes(), before)
        self.assertTrue(outside.exists())

    def test_external_terms_and_redaction(self):
        self.home.mkdir()
        sample = self.home / "trial"
        sample.mkdir()
        terms = self.home / "terms"
        terms.write_text("unpublished-example")
        secret = sample / "notes"
        secret.write_text("unpublished-example")
        check = [str(PACK / "sanitize-check.sh"), str(sample), "--private-terms", str(terms)]
        result = subprocess.run(check, env=self.env, capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(terms.read_bytes(), result.stdout + result.stderr)
        secret.write_text("safe example")
        self.assertEqual(subprocess.run(check, env=self.env, capture_output=True).returncode, 0)
        terms.unlink()
        self.assertNotEqual(subprocess.run(check, env=self.env, capture_output=True).returncode, 0)
