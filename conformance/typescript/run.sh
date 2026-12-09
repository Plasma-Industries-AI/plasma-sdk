#!/usr/bin/env bash
set +x
set -eu

: "${PLASMA_BASE_URL:?PLASMA_BASE_URL is required}"
: "${PLASMA_CLIENT_ID:?PLASMA_CLIENT_ID is required}"
: "${PLASMA_CLIENT_SECRET:?PLASMA_CLIENT_SECRET is required}"

scenario_dir=$(cd -- "$(dirname -- "$0")" && pwd)
sdk_dir="$scenario_dir/../../typescript"
if ! run_dir=$(mktemp -d); then
    printf 'setup: could not create a temporary directory\n' >&2
    exit 1
fi
trap 'rm -rf -- "$run_dir"' EXIT

if ! (
    unset PLASMA_BASE_URL PLASMA_CLIENT_ID PLASMA_CLIENT_SECRET
    mkdir -p "$run_dir/typescript" "$run_dir/conformance/typescript" &&
    cp -R "$sdk_dir"/{package.json,package-lock.json,tsconfig.json,helpers,generated} "$run_dir/typescript/" &&
    cp "$scenario_dir"/{package.json,package-lock.json,scenario.ts} "$run_dir/conformance/typescript/" &&
    (cd "$run_dir/typescript" && npm ci --ignore-scripts && npm run build) &&
    (cd "$run_dir/conformance/typescript" && npm ci --ignore-scripts && npm run build)
) >"$run_dir/setup.log" 2>&1; then
    printf 'setup: could not install locked dependencies or build the SDK and scenario\n' >&2
    cat "$run_dir/setup.log" >&2
    exit 1
fi

node "$run_dir/conformance/typescript/dist/scenario.js"
