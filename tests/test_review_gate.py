import json
import os
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path


WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/review-gate.yml"
PENDING = "pending|Needs approval from another engineer on the latest commit"
BYPASS = "success|Author does not require review"
APPROVED = "success|Approved at the current head"

GH_FIXTURE = """#!/bin/bash
case "$1:$2" in
  pr:list) echo 17 ;;
  api:repos/base/sdk/pulls/17) echo "$PR_JSON" ;;
  api:--paginate) echo "$REVIEWS" ;;
  api:repos/base/sdk/collaborators/engineer/permission) echo write ;;
  api:repos/base/sdk/collaborators/outsider/permission)
    case "$ROLE" in
      404|500) echo "gh: HTTP $ROLE" >&2; exit 1 ;;
      *) echo "$ROLE" ;;
    esac ;;
  api:repos/base/sdk/commits/current/statuses) cat "$POSTED" ;;
  api:-X)
    if [ "$3:$4:$8" != "POST:repos/base/sdk/statuses/current:context=review-gate" ]; then
      exit 98
    fi
    printf '%s|%s|2000-01-01T00:00:00Z\\n' "${6#state=}" "${10#description=}" > "$POSTED"
    ;;
  *) echo "Unexpected gh fixture request: $*" >&2; exit 98 ;;
esac
"""


class ReviewGateTests(unittest.TestCase):
    def run_gate(self, *, mode="event", repo_id=1, role="write", review_sha=None,
                 review_state="APPROVED", author="outsider", current_status=""):
        workflow = WORKFLOW.read_text()
        _, separator, run_block = workflow.partition("        run: |\n")
        self.assertTrue(separator, "review-gate workflow is missing its shell step")
        pr = {
            "user": {"login": author},
            "head": {"sha": "current", "repo": {"id": repo_id} if repo_id else None},
            "base": {"repo": {"id": 1}},
        }
        reviews = []
        if review_sha is not None:
            reviews.append({
                "state": review_state,
                "commit_id": review_sha,
                "user": {"login": "engineer"},
            })
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            gh = root / "gh"
            gh.write_text(GH_FIXTURE)
            gh.chmod(0o700)
            posted = root / "status"
            posted.write_text(current_status)
            env = dict(
                os.environ,
                PATH=f"{root}{os.pathsep}{os.environ['PATH']}",
                REPO="base/sdk",
                PR="17" if mode == "event" else "",
                POSTED=str(posted),
                PR_JSON=json.dumps(pr),
                REVIEWS=json.dumps(reviews),
                REQUIRED_AUTHORS=json.dumps(["plasma-sdk-sync[bot]"]),
                ROLE=role,
            )
            result = subprocess.run(
                ["bash", "-c", textwrap.dedent(run_block)],
                env=env,
                capture_output=True,
                text=True,
                timeout=10,
            )
            status, _, _ = posted.read_text().strip().rpartition("|")
        return result, status

    def assert_gate_status(self, expected, **fixture):
        result, status = self.run_gate(**fixture)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(status, expected)

    def test_fork_requires_approval_in_event_and_sweep(self):
        for mode in ("event", "sweep"):
            with self.subTest(mode=mode):
                self.assert_gate_status(PENDING, mode=mode, repo_id=2)
        self.assert_gate_status(PENDING, repo_id=None)

    def test_same_repo_author_requires_write_access_to_bypass(self):
        for role in ("read", "triage", "404"):
            with self.subTest(role=role):
                self.assert_gate_status(PENDING, role=role)
        for role in ("write", "maintain", "admin"):
            with self.subTest(role=role):
                self.assert_gate_status(BYPASS, role=role)

    def test_listed_bot_requires_approval_without_a_permission_lookup(self):
        self.assert_gate_status(PENDING, author="plasma-sdk-sync[bot]", role="500")

    def test_unexpected_permission_error_aborts_without_posting(self):
        result, status = self.run_gate(mode="sweep", role="500")
        self.assertEqual(result.returncode, 1)
        self.assertIn("HTTP 500", result.stdout + result.stderr)
        self.assertEqual(status, "")

    def test_approval_must_be_on_current_head(self):
        self.assert_gate_status(APPROVED, repo_id=2, review_sha="current")
        self.assert_gate_status(PENDING, repo_id=2, review_sha="stale")

    def test_sweep_replaces_success_when_fork_approval_is_dismissed(self):
        self.assert_gate_status(
            PENDING, mode="sweep", repo_id=2, review_sha="current",
            review_state="DISMISSED", current_status=f"{APPROVED}|2000-01-01T00:00:00Z",
        )
