import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

from opendev import inspect, ai_review, main, header_path

def patch(*lines, path="sample.py"):
    return "\n".join([f"diff --git a/{path} b/{path}", f"--- a/{path}", f"+++ b/{path}", f"@@ -10,{sum(line.startswith(('-', ' ')) for line in lines)} +10,{sum(line.startswith(('+', ' ')) for line in lines)} @@", *lines]) + "\n"

class ReviewTests(unittest.TestCase):
    def test_added_only_and_line_numbers(self):
        hits = inspect(patch(" unchanged", "-eval(old)", "+eval(value)", "+# TODO"))
        self.assertEqual([(f.line, f.rule) for f in hits], [(11, "OD001"), (12, "OD004")])

    def test_clean(self):
        self.assertEqual(inspect(patch("+print('hello')")), [])

    def test_hindi(self):
        self.assertIn("जाँच", inspect(patch("+eval(value)"), "hi")[0].message)

    def test_credential_not_in_report(self):
        secret = "fictional-credential-1234"
        hits = inspect(patch(f'+password = "{secret}"'))
        self.assertEqual(hits[0].severity, "error")
        self.assertNotIn(secret, repr(hits))

    def test_multiple_files(self):
        hits = inspect(patch("+eval(value)") + patch("+# TODO", path="other.py"))
        self.assertEqual([f.path for f in hits], ["sample.py", "other.py"])

    def test_ai_secret_guard(self):
        with self.assertRaisesRegex(ValueError, "credentials"):
            ai_review(patch('+password = "fictional-credential-1234"'), "en", "mock", "test", transport=lambda *a, **k: self.fail())
            
    def test_ai_private_path_guard(self):
        with self.assertRaisesRegex(ValueError, "sensitive"):
            ai_review(patch("+x=1", path=".env"), "en", "mock", "test", transport=lambda *a, **k: self.fail())

    def test_quoted_utf8_path(self):
        data = patch("+eval(value)", path="placeholder")
        data = data.replace("+++ b/placeholder", r'+++ "b/caf\303\251.py"')
        self.assertEqual(inspect(data)[0].path, "café.py")

    def test_nested_prefix_path(self):
        self.assertEqual(header_path("--- a/b/example.py"), "b/example.py")

    def test_quoted_sensitive_file(self):
        data = patch("+x=1").replace("+++ b/sample.py", '+++ "b/.env"')
        with self.assertRaisesRegex(ValueError, "sensitive"):
            ai_review(data, "en", "mock", "test", transport=lambda *a, **k: self.fail())

    def test_removed_credential_blocked(self):
        data = patch('-password = "fictional-credential-1234"', "+x=1")
        with self.assertRaisesRegex(ValueError, "secrets"):
            ai_review(data, "en", "mock", "test", transport=lambda *a, **k: self.fail())

    def test_truncated_hunk(self):
        with self.assertRaisesRegex(ValueError, "Truncated"):
            inspect("@@ -1,0 +1,2 @@\n+x=1")

    def test_plain_patch_multiple_files(self):
        data = "--- a/a.py\n+++ b/a.py\n@@ -1,0 +1 @@\n+eval(x)\n"
        data += "--- a/b.py\n+++ b/b.py\n@@ -1,0 +3 @@\n+eval(y)\n"
        self.assertEqual([(f.path, f.line) for f in inspect(data)], [("a.py", 1), ("b.py", 3)])

    def test_no_newline_marker(self):
        self.assertEqual(len(inspect(patch("+eval(x)") + r"\ No newline at end of file")), 1)

    def test_ai_mock(self):
        def transport(request, timeout):
            body = json.loads(request.data)
            self.assertFalse(body["store"])
            self.assertIn("Hindi", body["instructions"])
            return io.BytesIO(b'{"output":[{"content":[{"type":"output_text","text":"Review example"}]}]}')
        self.assertEqual(ai_review(patch("+x=1"), "hi", "mock", "test", transport), "Review example")

    def test_cli_json_and_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "change.diff"
            file.write_text(patch("+eval(value)"))
            output = io.StringIO()
            with redirect_stdout(output):
                code = main(["--diff", str(file), "--format", "json", "--fail-on", "warning"])
            self.assertEqual(code, 1)
            self.assertEqual(json.loads(output.getvalue())["findings"][0]["rule"], "OD001")

    def test_cli_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stderr(io.StringIO()):
            self.assertEqual(main(["--diff", str(Path(tmp) / "missing")]), 2)

    def test_unicode_separator(self):
        hits = inspect(patch("+x = '\u2028'", "+eval(value)"))
        self.assertEqual(hits[0].line, 11)

    def test_invalid_start(self):
        with self.assertRaises(ValueError):
            inspect("@@ -0,0 +0,1 @@\n+eval(x)\n")

    def test_sarif_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.diff"
            path.write_text(patch("+# TODO", "+eval(secret_input)", path="a #.py"))
            output = io.StringIO()
            with redirect_stdout(output):
                code = main(["--diff", str(path), "--format", "sarif", "--fail-on", "warning"])
            self.assertEqual(code, 1)
            self.assertNotIn("secret_input", output.getvalue())
            report = json.loads(output.getvalue())
            self.assertEqual(report["version"], "2.1.0")
            results = report["runs"][0]["results"]
            self.assertEqual([r["level"] for r in results], ["note", "warning"])
            loc = results[1]["locations"][0]["physicalLocation"]
            self.assertEqual(loc["artifactLocation"]["uri"], "a%20%23.py")
            self.assertEqual(loc["region"]["startLine"], 11)

    def test_sarif_no_ai(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as err:
            main(["--format", "sarif", "--ai"])
        self.assertEqual(err.exception.code, 2)

    def test_large_patch(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stderr(io.StringIO()):
            path = Path(tmp) / "large.diff"
            path.write_bytes(b"x" * 500001)
            self.assertEqual(main(["--diff", str(path)]), 2)

if __name__ == "__main__":
    unittest.main()
