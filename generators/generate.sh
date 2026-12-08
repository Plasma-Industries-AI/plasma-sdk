#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

expected_version=$(cat generators/kiota.version)
actual_version=$(kiota --version)
if [[ "${actual_version%%+*}" != "$expected_version" ]]; then
  printf 'Expected Kiota %s, got %s\n' "$expected_version" "$actual_version" >&2
  exit 1
fi

for config in generators/*.json; do
  language=$(jq -er .language "$config")
  namespace=$(jq -er .namespace "$config")
  output=$(jq -er .output "$config")
  kiota generate --openapi spec/openapi.v1.json --language "$language" \
    --class-name PlasmaClient --namespace-name "$namespace" --output "$output" --clean-output
  if [[ "$language" == "TypeScript" ]]; then
    python3 generators/fix-typescript-report.py "$output" spec/openapi.v1.json
  fi
  rm -f "$output/.kiota.log"
done
