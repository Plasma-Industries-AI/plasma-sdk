import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


GENERATOR = Path(__file__).resolve().parents[1] / "generators" / "error-reference.py"


class ErrorReferenceTest(unittest.TestCase):
    def setUp(self):
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.spec = directory / "openapi.json"
        self.reference = directory / "errors.md"

    def run_generator(self, *arguments):
        return subprocess.run(
            [sys.executable, str(GENERATOR), "--spec", str(self.spec),
             "--output", str(self.reference), *arguments],
            capture_output=True, text=True,
        )

    def test_check_rejects_an_omitted_catalog_entry(self):
        self.spec.write_text(json.dumps({"components": {"x-plasma-error-codes": [
            {"code": "rate_limited", "status": 429, "message": "Rate limit exceeded"},
            {"code": "http_error", "status_class": "4xx", "message": "Request failed"},
        ]}}))
        generated = self.run_generator()
        self.assertEqual(generated.returncode, 0, generated.stderr)
        text = self.reference.read_text()
        self.assertIn("| `http_error` | 4xx | Request failed |", text)
        self.assertIn("| `rate_limited` | 429 | Rate limit exceeded |", text)
        self.assertEqual(self.run_generator("--check").returncode, 0)

        self.reference.write_text(text.replace("| `rate_limited` | 429 | Rate limit exceeded |\n", ""))
        stale = self.run_generator("--check")
        self.assertNotEqual(stale.returncode, 0)
        self.assertIn("out of date", stale.stderr)

    def test_check_requires_the_catalog(self):
        self.spec.write_text('{"components": {}}')
        result = self.run_generator("--check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("components.x-plasma-error-codes", result.stderr)
        self.assertFalse(self.reference.exists())

    def test_rejects_a_status_class_in_the_integer_field(self):
        self.spec.write_text(json.dumps({"components": {"x-plasma-error-codes": [
            {"code": "http_error", "status": "4xx", "message": "Request failed"},
        ]}}))
        result = self.run_generator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid status for http_error", result.stderr)
