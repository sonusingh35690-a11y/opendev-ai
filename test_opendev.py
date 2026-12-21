import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

from opendev import inspect, ai_review, main

def patch(*lines, path="sample.py"):
    return "\n".join([f"diff --git a/{path} b/{path}", f"--- a/{path}", f"+++ b/{path}", "@@ -10,1 +10,5 @@", *lines]) + "\n"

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

if __name__ == "__main__":
    unittest.main()
