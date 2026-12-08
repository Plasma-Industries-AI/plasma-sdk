import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check_release", ROOT / "scripts/check-release.py")
release = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release)


class ReleaseVersionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.manifests = {
            "NuGet": self.root / "dotnet/helpers/Plasma.Sdk.csproj",
            "PyPI": self.root / "python/pyproject.toml",
            "npm": self.root / "typescript/package.json",
        }
        for path in self.manifests.values():
            path.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / path.relative_to(self.root), path)
        self.tag = "v" + json.loads(self.manifests["npm"].read_text())["version"]

    def test_exact_version_endpoints(self):
        urls = release.release_urls(self.root, self.tag)
        version = self.tag[1:]
        self.assertIn(f"/plasma.sdk/{version}/plasma.sdk.{version}.nupkg", urls["NuGet"])
        self.assertIn(f"/plasma-sdk/{version}/json", urls["PyPI"])
        self.assertEqual(urls["npm"], f"https://registry.npmjs.org/@plasma-industries-ai%2Fsdk/{version}")

    def test_any_manifest_mismatch_refuses_release(self):
        for registry, path in self.manifests.items():
            with self.subTest(registry=registry):
                original = path.read_text()
                path.write_text(original.replace(self.tag[1:], "999.0.0"))
                with self.assertRaisesRegex(ValueError, f"{registry} package version"):
                    release.release_urls(self.root, self.tag)
                path.write_text(original)

    def test_offline_check_refuses_out_of_sync_manifests(self):
        script = self.root / "scripts/check-release.py"
        script.parent.mkdir()
        shutil.copyfile(ROOT / "scripts/check-release.py", script)
        npm = self.manifests["npm"]
        npm.write_text(npm.read_text().replace(self.tag[1:], "999.0.0"))
        completed = subprocess.run(
            [sys.executable, script, "--offline"], capture_output=True, text=True, check=False
        )
        self.assertEqual(completed.returncode, 1)
        self.assertIn("npm package version", completed.stderr)

    def test_missing_or_malformed_tags(self):
        for tag in ("", self.tag[1:], "v01.2.3", "v1.2.3-rc.1", "v1.2"):
            with self.subTest(tag=tag), self.assertRaisesRegex(ValueError, "Expected a"):
                release.release_urls(self.root, tag)


class RegistryResponseTests(unittest.TestCase):
    def test_only_404_allows_release(self):
        class Registry(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(int(self.path[1:]))
                self.end_headers()

            def log_message(self, *_):
                pass

        with ThreadingHTTPServer(("127.0.0.1", 0), Registry) as server:
            thread = Thread(target=server.serve_forever)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}"
                release.check_unpublished({name: f"{base}/404" for name in ("NuGet", "PyPI", "npm")})
                with self.assertRaisesRegex(ValueError, "PyPI already has"):
                    release.check_unpublished({
                        "NuGet": f"{base}/404",
                        "PyPI": f"{base}/200",
                        "npm": f"{base}/404",
                    })
                for status in (401, 429, 503):
                    with self.subTest(status=status), self.assertRaisesRegex(ValueError, f"HTTP {status}"):
                        release.check_unpublished({"NuGet": f"{base}/{status}"})
            finally:
                server.shutdown()
                thread.join()
