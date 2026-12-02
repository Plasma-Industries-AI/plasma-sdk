#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

output_paths=$(jq -er .output generators/*.json)
generated_paths=()
while IFS= read -r path; do
  generated_paths+=("$path")
done <<<"$output_paths"

bash generators/generate.sh
drift=$(git status --porcelain --untracked-files=all -- "${generated_paths[@]}")
if [[ -n "$drift" ]]; then
  printf '%s\n' "$drift"
  echo "::error::Generated SDKs differ from the pinned spec. Run bash generators/generate.sh and commit the output." >&2
  exit 1
fi
