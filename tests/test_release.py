import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCANNER = Path(__file__).resolve().parents[1] / "scripts" / "scan-release.py"


class ReleaseScannerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.workspace = Path(temp.name)
        self.tree = self.workspace / "tree"
        self.tree.mkdir()

    def scan(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(SCANNER), str(self.tree), *map(str, args)],
            cwd=self.workspace, capture_output=True, text=True,
        )

    def test_assignments_across_lines(self):
        key = "pass" + "word"
        sample = "sample" * 4
        lines = [f'"{key}": "{sample}"', f'"{key}":', f'  "{sample}"']
        (self.tree / "sample.txt").write_text("\n".join(lines))
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("'sample.txt':1 (literal assignment)", result.stdout)
        self.assertIn("'sample.txt':2 (literal assignment)", result.stdout)
        self.assertNotIn(sample, result.stdout + result.stderr)

    def test_carriage_return_line_numbers(self):
        value = "sample" * 4
        sample = ("pass" + "word=" + value + "\r") * 2
        (self.tree / "legacy").write_bytes(sample.encode())
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("'legacy':2 (literal assignment)", result.stdout)
        self.assertNotIn(value, result.stdout)

    def test_uri_credentials(self):
        data = self.tree / "config"
        data.write_text("postgres://" + "reader@localhost/db")
        self.assertEqual(self.scan().returncode, 0)
        data.write_text("postgres://" + "reader:" + "private-value" + "@localhost/db")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("(URI credential)", result.stdout)
        self.assertNotIn("private-value", result.stdout + result.stderr)

    def test_long_line(self):
        (self.tree / "generated").write_text("ab-" * 24000)
        result = subprocess.run([sys.executable, "-B", str(SCANNER), str(self.tree)],
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0)

    def test_email_exceptions_match_the_full_domain(self):
        def address(domain):
            return f"reader{chr(64)}{domain}"

        path = self.tree / "notes.txt"
        path.write_text(f"{address('Example.COM')}.\n{address('example.org')}\n")
        self.assertEqual(self.scan().returncode, 0)
        path.write_text(f"{address('example.com.au')}\n{address('example.org-studio.net')}.\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("'notes.txt':1 (email)", result.stdout)
        self.assertIn("'notes.txt':2 (email)", result.stdout)
        self.assertNotIn(address("example.com.au"), result.stdout)

    def test_sensitive_paths_are_withheld_and_control_characters_are_escaped(self):
        word = "-".join(("fictional", "orchard"))
        terms = self.workspace / "terms.txt"
        terms.write_text(word + "\n")
        area = self.tree / "public"
        area.mkdir()
        (area / word).mkdir()
        (area / ("line\nbreak" + chr(27))).write_text(word.upper())
        (area / word / "not-read").write_text(word)
        result = self.scan("--private-terms", terms)
        self.assertEqual(result.returncode, 1)
        self.assertIn("withheld path under 'public' (sensitive path)", result.stdout)
        self.assertIn(r"'public/line\nbreak\x1b':1", result.stdout)
        self.assertNotIn(chr(27), result.stdout + result.stderr)
        self.assertNotIn(word, result.stdout + result.stderr)
        self.assertNotIn("not-read", result.stdout)

    def test_nested_git_file_and_directory_symlink_are_not_followed(self):
        nested = self.tree / "nested"
        nested.mkdir()
        (nested / ".git").write_text("gitdir: somewhere")
        (nested / "not-read").write_bytes(bytes([255]))
        nested_directory = self.tree / "nested-directory"
        (nested_directory / ".git").mkdir(parents=True)
        (nested_directory / "not-read").write_bytes(bytes([255]))
        outside = self.workspace / "outside"
        outside.mkdir()
        (outside / "not-read").write_bytes(bytes([255]))
        (self.tree / "alias").symlink_to(outside, target_is_directory=True)
        (self.tree / ".git").write_bytes(bytes([255]))
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("'nested' (nested repository) contents skipped", result.stdout)
        self.assertIn("'nested-directory' (nested repository)", result.stdout)
        self.assertIn("'alias' (symlink)", result.stdout)
        self.assertNotIn("not-read", result.stdout + result.stderr)

    def test_decode_failure_is_located_and_does_not_stop_remaining_scan(self):
        word = "-".join(("fictional", "orchard"))
        terms = self.workspace / "terms.txt"
        terms.write_text(word + "\n")
        (self.tree / "a.txt").write_bytes(bytes([255]))
        (self.tree / "z.txt").write_text(word)
        result = self.scan("--private-terms", terms)
        self.assertEqual(result.returncode, 2)
        self.assertIn("'a.txt' (invalid UTF-8)", result.stderr)
        self.assertIn("'z.txt':1 (private term)", result.stdout)
        self.assertNotIn(word, result.stdout + result.stderr)

    def test_missing_terms_file_fails_without_echoing_its_path(self):
        terms = self.workspace / "withheld.txt"
        result = self.scan("--private-terms", terms)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Scan incomplete", result.stderr)
        self.assertNotIn(str(terms), result.stderr)


if __name__ == "__main__":
    unittest.main()
