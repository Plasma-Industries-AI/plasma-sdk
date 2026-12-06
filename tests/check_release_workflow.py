import os
import subprocess
import unittest
from pathlib import Path

from yaml import BaseLoader, load

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github/workflows"
RELEASE = load((WORKFLOWS / "release.yml").read_text(), Loader=BaseLoader)
CI = load((WORKFLOWS / "ci.yml").read_text(), Loader=BaseLoader)


class WorkflowContractTests(unittest.TestCase):
    def test_workflow_serializes_tag_runs_and_gates_upload(self):
        self.assertEqual(RELEASE["on"], {"push": {"tags": ["v*"]}})
        self.assertEqual(RELEASE["concurrency"], {"group": "sdk-release", "cancel-in-progress": "false"})
        jobs = RELEASE["jobs"]
        self.assertEqual(jobs["build"]["needs"], "validate")
        self.assertEqual(jobs["build"].get("uses"), "./.github/workflows/ci.yml")
        self.assertEqual(jobs["build"]["with"], {"release-artifacts": "true"})
        self.assertIn("workflow_call", CI["on"])
        publish = jobs["publish"]
        self.assertEqual(publish["needs"], "build")
        self.assertEqual(publish["environment"], "release")
        self.assertEqual(publish["permissions"], {"id-token": "write"})
        self.assertEqual(publish["strategy"]["fail-fast"], "false")
        self.assertEqual(publish["strategy"]["matrix"]["registry"], ["nuget", "pypi", "npm"])
        self.assertEqual(RELEASE["permissions"], {})
        self.assertEqual(CI["permissions"], {"contents": "read"})
        for job in ("validate", "build"):
            self.assertEqual(jobs[job]["permissions"], {"contents": "read"})

    def test_publish_matrix_downloads_the_dry_run_artifacts(self):
        build_steps = CI["jobs"]["pipeline-tests"]["steps"]
        publish_steps = RELEASE["jobs"]["publish"]["steps"]
        upload = next((step for step in build_steps if step.get("uses", "").startswith("actions/upload-artifact@")), None)
        self.assertIsNotNone(upload, "pipeline-tests does not supply dry-run artifacts")
        download = next(step for step in publish_steps if step.get("uses", "").startswith("actions/download-artifact@"))
        self.assertEqual(upload["if"], "inputs.release-artifacts")
        self.assertEqual(upload["with"]["name"], download["with"]["name"])
        self.assertEqual(upload["with"]["if-no-files-found"], "error")

    def test_packaging_snapshot_precedes_unlocked_smoke_installs(self):
        steps = CI["jobs"]["pipeline-tests"]["steps"]
        snapshot = next(
            index for index, step in enumerate(steps)
            if step.get("uses", "").startswith("actions/upload-artifact@")
        )
        for command in ('-m pip install "$pypi_artifacts"/*.whl', "npm install --ignore-scripts"):
            smoke = next(index for index, step in enumerate(steps) if command in step.get("run", ""))
            self.assertLess(snapshot, smoke, f"{command} can run before the release snapshot")

    def test_validation_requires_nuget_publisher_before_registry_checks(self):
        steps = RELEASE["jobs"]["validate"]["steps"]
        step = next((step for step in steps if step.get("name") == "Require NuGet publisher configuration"), None)
        self.assertIsNotNone(step, "missing NUGET_USER refusal")
        self.assertEqual(step["env"], {"NUGET_USER": "${{ vars.NUGET_USER }}"})
        for username in ("", "  ", "plasma-release"):
            with self.subTest(username=username):
                process = subprocess.run(
                    ["bash", "-e", "-c", step["run"]],
                    env={**os.environ, "NUGET_USER": username},
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if username.strip():
                    self.assertEqual(process.returncode, 0)
                else:
                    self.assertEqual(process.returncode, 1)
                    self.assertIn("NUGET_USER is required", process.stdout)
        checks = next(step for step in steps if step.get("name") == "Validate release tag")
        self.assertLess(steps.index(step), steps.index(checks))


if __name__ == "__main__":
    unittest.main(verbosity=2)
