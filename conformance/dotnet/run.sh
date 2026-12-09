#!/bin/sh
set +x
set -eu

: "${PLASMA_BASE_URL:?PLASMA_BASE_URL is required}"
: "${PLASMA_CLIENT_ID:?PLASMA_CLIENT_ID is required}"
: "${PLASMA_CLIENT_SECRET:?PLASMA_CLIENT_SECRET is required}"

cd "$(dirname "$0")"
artifacts=$(mktemp -d) || {
    echo "setup: could not create a build directory" >&2
    exit 1
}
trap 'rm -rf "$artifacts"' EXIT
if ! dotnet restore Conformance.csproj --locked-mode --artifacts-path "$artifacts" ||
   ! dotnet build Conformance.csproj --no-restore --configuration Release --artifacts-path "$artifacts"; then
    echo "setup: could not build the conformance runner" >&2
    exit 1
fi
dotnet "$artifacts/bin/Conformance/release/Conformance.dll"
