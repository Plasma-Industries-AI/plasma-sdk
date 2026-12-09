#!/usr/bin/env bash
set +x
set -eu

: "${PLASMA_BASE_URL:?PLASMA_BASE_URL is required}"
: "${PLASMA_CLIENT_ID:?PLASMA_CLIENT_ID is required}"
: "${PLASMA_CLIENT_SECRET:?PLASMA_CLIENT_SECRET is required}"

if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))' >/dev/null 2>&1; then
    printf 'setup: Python 3.11 or newer is required\n' >&2
    exit 1
fi

scenario_dir=$(cd -- "$(dirname -- "$0")" && pwd)
if ! venv_dir=$(mktemp -d); then
    printf 'setup: could not create a temporary directory\n' >&2
    exit 1
fi
trap 'rm -rf -- "$venv_dir"' EXIT

if ! { python3 -m venv "$venv_dir" &&
    "$venv_dir/bin/python" -m pip --isolated install --disable-pip-version-check \
        --no-cache-dir --require-hashes --only-binary=:all: -r "$scenario_dir/requirements.lock"; } >/dev/null 2>&1; then
    printf 'setup: could not install locked Python dependencies\n' >&2
    exit 1
fi

cd -- "$scenario_dir/../.."
"$venv_dir/bin/python" -E -B -m conformance.python.scenario
