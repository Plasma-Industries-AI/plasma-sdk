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
        self.commit_all("Pin spec and generated clients")
        self.spec_bytes = (self.checkout / SPEC).read_bytes()

    def command(self, *args, env=None, check=True):
        environment = {
            **os.environ,
            **(env or {}),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "SDK Test",
            "GIT_AUTHOR_EMAIL": "sdk@example.test",
            "GIT_COMMITTER_NAME": "SDK Test",
            "GIT_COMMITTER_EMAIL": "sdk@example.test",
        }
        result = subprocess.run(args, cwd=self.checkout, env=environment, capture_output=True,
                                text=True, timeout=90)
        if check:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def commit_all(self, message):
        self.command("git", "add", "-A")
        self.command("git", "commit", "--quiet", "-m", message)

    def serve(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), SpecHandler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}/v1/openapi.json"
        return server, {**os.environ, "PLASMA_API_SPEC_URL": url}

    def uncommitted_changes(self):
        return self.command("git", "status", "--porcelain").stdout

    def test_drift_check_rejects_stale_or_incomplete_generated_trees(self):
        self.command("bash", "generators/check-drift.sh")
        expected_paths = []
        for language, source in (("dotnet", "PlasmaClient.cs"), ("python", "plasma_client.py"),
                                 ("typescript", "plasmaClient.ts")):
            generated = self.checkout / language / "generated"
            stale = generated / "stale.txt"
            missing = generated / source
            stale.write_text("stale generated file\n")
            missing.unlink()
            expected_paths.extend(path.relative_to(self.checkout).as_posix()
                                  for path in (stale, missing))
        self.commit_all("Introduce generated drift")

        result = self.command("bash", "generators/check-drift.sh", check=False)
        self.assertNotEqual(result.returncode, 0)
        for path in expected_paths:
            self.assertIn(path, result.stdout)
        self.assertEqual(self.command("git", "diff", "--cached", "--name-only").stdout, "")

    def test_sync_regenerates_all_clients_and_rollback_restores_the_tree(self):
        server, env = self.serve()
        for language in LANGUAGES:
            (self.checkout / language / "helpers/.gitkeep").write_text("handwritten\n")
        self.commit_all("Add handwritten helper fixtures")

        server.spec_response = (200, self.spec_bytes)
        self.command("bash", "generators/refresh-spec.sh", env=env)
        self.assertEqual(self.uncommitted_changes(), "")

        spec = json.loads(self.spec_bytes)
        route = copy.deepcopy(spec["paths"]["/v1/ping"])
        route["get"]["operationId"] = "probe"
        spec["paths"]["/v1/probe"] = route
        changed_bytes = json.dumps(spec).encode()
        server.spec_response = (200, changed_bytes)
        self.command("bash", "generators/refresh-spec.sh", env=env)
        self.assertEqual((self.checkout / SPEC).read_bytes(), changed_bytes)
        for language in LANGUAGES:
            self.assertIn(f"{language}/generated", self.uncommitted_changes())
            self.assertEqual((self.checkout / language / "helpers/.gitkeep").read_text(), "handwritten\n")

        server.spec_response = (200, self.spec_bytes)
        self.command("bash", "generators/refresh-spec.sh", env=env)
        self.assertEqual(self.uncommitted_changes(), "")

    def test_fetch_rejects_transport_http_and_invalid_document_failures(self):
        server, env = self.serve()
        script = ("bash", "generators/refresh-spec.sh")
        for status, body in ((404, b"not found"), (200, b'{"error":"unexpected"}')):
            with self.subTest(status=status):
                server.spec_response = (status, body)
                result = self.command(*script, env=env, check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("::error::", result.stderr)
                self.assertEqual(self.uncommitted_changes(), "")

        result = self.command(*script, env={**env, "PLASMA_API_SPEC_URL": ""}, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Set PLASMA_API_SPEC_URL", result.stderr)
        self.assertEqual(self.uncommitted_changes(), "")

        server.shutdown()
        server.server_close()
        result = self.command(*script, env=env, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Could not fetch", result.stderr)
        self.assertEqual(self.uncommitted_changes(), "")

    def test_refresh_propagates_generator_failure(self):
        server, env = self.serve()
        server.spec_response = (200, self.spec_bytes)
        config = self.checkout / "generators/python.json"
        config.write_text(config.read_text().replace('"Python"', '"invalid-language"'))
        result = self.command("bash", "generators/refresh-spec.sh", env=env, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid-language", result.stdout + result.stderr)
