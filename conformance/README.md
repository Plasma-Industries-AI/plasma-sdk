# SDK conformance

Each language provides an executable `conformance/<language>/run.sh` that tests the SDK from
the current checkout. The harness discovers `conformance/*/run.sh` automatically.

The runner takes these three inputs.

| Variable | Value |
|---|---|
| `PLASMA_BASE_URL` | The API origin with no trailing slash |
| `PLASMA_CLIENT_ID` | The confidential client ID of a service principal linked to an active source system |
| `PLASMA_CLIENT_SECRET` | That client's secret |

Grant the principal `parts:read`, `parts:write`, `sync:read`, and `sync:write`. Use a test org.
The runner creates parts and an import job. Each fixture external ID includes a per-run random
suffix so the same org can be reused. Create every part fixture through
`PUT /v1/parts/by-external-id` with the run's principal, so the source owns the part. The same
entry point works against a local stack or DEV.

Validate all three inputs before making any HTTP call. A missing or empty input must name the
variable on stderr and exit nonzero. Scenario requests use only public `/v1` and `/oauth` routes
through the SDK. Keep HTTP debug logging off and never print the client secret or access token.

Run the steps in order. Exit zero only after all six pass. On failure, exit nonzero and name the
failing step on stderr.

| Step | Required assertions |
|---|---|
| `auth` | Use SDK client credentials to obtain a token from `/oauth/token` and successfully read a protected collection. |
| `paging` | Create at least three parts through `PUT /v1/parts/by-external-id`. Use the SDK paginator with `limit=1`, the fixtures' `source_system`, and `updated_since` one second before the earliest fixture's server `updated_at`. Retry within a bounded window to allow for the server's settle cutoff. Require all fixture IDs, at least two pages, at most one item per page, and no duplicate IDs. |
| `idempotent-upsert` | Repeat the same upsert with the same external ID, payload, and `Idempotency-Key`. Verify both responses identify the same record and a list returns exactly one record for the fixture. |
| `if-match` | Use a part created by the run through `PUT /v1/parts/by-external-id`. Capture its ETag, update it with that ETag, then attempt another update with the stale ETag and a fresh idempotency key. Require the SDK's typed HTTP 412 error with code `precondition_failed`. |
| `change-feed` | Resume from a saved checkpoint after creating a part and verify cursor progress, echo suppression, and event shape. |
| `import-report` | Submit a one-row dry-run reconciliation that changes the name of a part owned by the run's source. Poll to a terminal state and require success. Verify the SDK decodes a typed `different` report row for that external ID with `name` among the changed fields. |

### Change-feed checkpoint

1. Read the feed to its end. Save the terminal `next_cursor` as `C0` and retain returned
   event IDs. An empty feed can have a null `C0`. Check every page for own-source echoes,
   including the earlier fixtures written by this run.
2. Create a fresh part with `PUT /v1/parts/by-external-id` and record its ID.
3. Poll the SDK's `GET /v1/changes` from `C0`, omitting the cursor when `C0` is null. Retry
   for at most 15 seconds because only transactions below the snapshot boundary appear in
   the feed. Drain each resumed traversal through its terminal page. Stop when its
   `next_cursor` differs from `C0`.
4. Require cursor progress. Every returned item must have `id`, `record_type`, `record_id`,
   `op`, and `changed_at`. Fail on a repeated event or an item for any part written by the
   run. Checking earlier parts also exercises echo suppression when another transaction
   advances the cursor ahead of the newest part.
5. If the cursor never advances, fail `change-feed` and report the timeout on stderr.

Other writers can also advance the cursor in a shared org such as DEV. Echo suppression still
applies to the part created by this run.

### Python prerequisites and dependency lock

Use Python 3.11 or newer and a runner with access to PyPI. The scenario lock resolves
`python/helpers/requirements.txt` and captures each resolved wheel's SHA-256 digest. To refresh it
from the repository root, use pip in a clean virtual environment.

```sh
python3 -m pip install --dry-run --ignore-installed --only-binary=:all: \
    --report /tmp/plasma-python-lock.json -r python/helpers/requirements.txt
python3 - /tmp/plasma-python-lock.json > conformance/python/requirements.lock <<'PYTHON'
import json
import sys
from pathlib import Path

items = json.loads(Path(sys.argv[1]).read_text())["install"]
for item in sorted(items, key=lambda entry: entry["metadata"]["name"].lower()):
    package = item["metadata"]
    digest = item["download_info"]["archive_info"]["hashes"]["sha256"]
    print(f'{package["name"]}=={package["version"]} --hash=sha256:{digest}')
PYTHON
```
