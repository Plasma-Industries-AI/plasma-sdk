#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

version=$(cat kiota.version)
checksum=$(cat kiota.sha256)
destination="$RUNNER_TEMP/kiota"
mkdir -p "$destination"
curl --fail --silent --show-error --location --max-time 120 \
  "https://github.com/microsoft/kiota/releases/download/v$version/linux-x64.zip" \
  --output "$destination/kiota.zip"
(
  cd "$destination"
  printf '%s  kiota.zip\n' "$checksum" | sha256sum --check
  unzip -oq kiota.zip
)
printf '%s\n' "$destination" >> "$GITHUB_PATH"
