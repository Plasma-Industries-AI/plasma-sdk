import copy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from threading import Thread
import unittest


ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = ("dotnet", "python", "typescript")
SPEC = Path("spec/openapi.v1.json")


class SpecHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, body = self.server.spec_response
        self.send_response(status)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args):
        pass


class PipelineTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.checkout = Path(temporary.name)
        for directory in ("generators", "spec", *LANGUAGES):
            shutil.copytree(ROOT / directory, self.checkout / directory)
        self.command("git", "init", "--quiet")
        self.command("git", "add", ".")
        self.command("git", "-c", "user.name=SDK Test", "-c", "user.email=sdk@example.test",
                     "commit", "--quiet", "-m", "Pin spec and generated clients")
        self.spec_bytes = (self.checkout / SPEC).read_bytes()

    def command(self, *args, env=None, check=True):
        result = subprocess.run(args, cwd=self.checkout, env=env, capture_output=True,
                                text=True, timeout=90)
        if check:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def serve(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), SpecHandler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}/v1/openapi.json"
        return server, {**os.environ, "PLASMA_API_SPEC_URL": url}

    def status(self):
        return self.command("git", "status", "--porcelain").stdout

    def test_drift_check_rejects_stale_or_incomplete_generated_trees(self):
        self.command("bash", "generators/check-drift.sh")
        generated = self.checkout / "dotnet/generated"
        (generated / "Stale.cs").write_text("stale generated file\n")
        next(generated.rglob("PlasmaClient.cs")).unlink()
        self.command("git", "add", "-A")
        self.command("git", "-c", "user.name=SDK Test", "-c", "user.email=sdk@example.test",
                     "commit", "--quiet", "-m", "Introduce generated drift")
        result = self.command("bash", "generators/check-drift.sh", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Stale.cs", result.stdout)
        self.assertIn("PlasmaClient.cs", result.stdout)

    def test_sync_regenerates_all_clients_and_rollback_restores_the_tree(self):
        server, env = self.serve()
        for language in LANGUAGES:
            (self.checkout / language / "helpers/.gitkeep").write_text("handwritten\n")
        self.command("git", "add", ".")
        self.command("git", "-c", "user.name=SDK Test", "-c", "user.email=sdk@example.test",
                     "commit", "--quiet", "-m", "Add handwritten helper fixtures")

        server.spec_response = (200, self.spec_bytes)
        self.command("bash", "generators/refresh-spec.sh", env=env)
        self.assertEqual(self.status(), "")

        spec = json.loads(self.spec_bytes)
        route = copy.deepcopy(spec["paths"]["/v1/ping"])
        route["get"]["operationId"] = "probe"
        spec["paths"]["/v1/probe"] = route
        changed_bytes = json.dumps(spec).encode()
        server.spec_response = (200, changed_bytes)
        self.command("bash", "generators/refresh-spec.sh", env=env)
        self.assertEqual((self.checkout / SPEC).read_bytes(), changed_bytes)
        for language in LANGUAGES:
            self.assertIn(f"{language}/generated", self.status())
            self.assertEqual((self.checkout / language / "helpers/.gitkeep").read_text(), "handwritten\n")

        server.spec_response = (200, self.spec_bytes)
        self.command("bash", "generators/refresh-spec.sh", env=env)
        self.assertEqual(self.status(), "")

    def test_fetch_rejects_transport_http_and_invalid_document_failures(self):
        server, env = self.serve()
        script = ("bash", "generators/refresh-spec.sh")
        for status, body in ((404, b"not found"), (200, b'{"error":"unexpected"}')):
            with self.subTest(status=status):
                server.spec_response = (status, body)
                result = self.command(*script, env=env, check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("::error::", result.stderr)
                self.assertEqual(self.status(), "")

        result = self.command(*script, env={**env, "PLASMA_API_SPEC_URL": ""}, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Set PLASMA_API_SPEC_URL", result.stderr)
        self.assertEqual(self.status(), "")

        server.shutdown()
        server.server_close()
        result = self.command(*script, env=env, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Could not fetch", result.stderr)
        self.assertEqual(self.status(), "")

    def test_refresh_propagates_generator_failure(self):
        server, env = self.serve()
        server.spec_response = (200, self.spec_bytes)
        config = self.checkout / "generators/python.json"
        config.write_text(config.read_text().replace('"Python"', '"invalid-language"'))
        result = self.command("bash", "generators/refresh-spec.sh", env=env, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid-language", result.stdout + result.stderr)
