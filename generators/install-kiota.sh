#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

version=$(cat kiota.version)
destination="$RUNNER_TEMP/kiota"
mkdir -p "$destination"
curl --fail --silent --show-error --location --max-time 120 \
  "https://github.com/microsoft/kiota/releases/download/v$version/linux-x64.zip" \
  --output "$destination/kiota.zip"
(
  cd "$destination"
  printf '%s  kiota.zip\n' 1b8fd9de072113772788328bff9f60a2b4a736e799b88dcda6f0b52fc9c5f07a | sha256sum --check
  unzip -oq kiota.zip
)
printf '%s\n' "$destination" >> "$GITHUB_PATH"
