#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

: "${PLASMA_API_SPEC_URL:?Set PLASMA_API_SPEC_URL to the v1 OpenAPI endpoint}"
candidate=$(mktemp spec/.openapi.v1.XXXXXX)
trap 'rm -f "$candidate"' EXIT

if ! curl --fail --silent --show-error --max-time 60 --output "$candidate" "$PLASMA_API_SPEC_URL"; then
  echo "::error::Could not fetch the v1 OpenAPI document from PLASMA_API_SPEC_URL" >&2
  exit 1
fi
if ! jq -e 'type == "object" and (.openapi | test("^3\\.")) and (.info | type == "object") and (.paths | type == "object")' "$candidate" >/dev/null; then
  echo "::error::PLASMA_API_SPEC_URL did not return an OpenAPI 3 document" >&2
  exit 1
fi

mv "$candidate" spec/openapi.v1.json
bash generators/generate.sh
