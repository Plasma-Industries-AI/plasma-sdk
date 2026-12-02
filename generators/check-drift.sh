#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

bash generators/generate.sh
git add -- dotnet/generated python/generated typescript/generated
if ! git diff --exit-code HEAD -- dotnet/generated python/generated typescript/generated; then
  echo "::error::Generated SDKs differ from the pinned spec. Run bash generators/generate.sh and commit the output." >&2
  exit 1
fi
