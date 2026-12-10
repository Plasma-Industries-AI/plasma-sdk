# Plasma SDK

Start with the [.NET, Python, and TypeScript quickstarts](docs/quickstart.md) or see the [API compatibility policy and limits](docs/api-policy.md).

The pinned public API description lives at `spec/openapi.v1.json`. Kiota generates the C#, Python, and TypeScript clients under each language's `generated/` directory. Handwritten code belongs in `helpers/`.

Install the Kiota version in `generators/kiota.version` and make `kiota`, `jq`, and `python3` available on your PATH. Regenerate after updating the spec with `bash generators/generate.sh` and `python3 generators/error-reference.py`. The generated clients require a request adapter configured with the API base URL.

CI checks that the generated trees match the pinned spec. Run `python3 -m unittest discover -s tests -v` to exercise the sync and regeneration pipeline locally.

The sync workflow runs daily and can be dispatched from `main`. It downloads the configured `PLASMA_API_SPEC_URL` and reconciles a single PR when the spec or generated clients change. Pass the optional `spec_url` input on a manual run to use a different OpenAPI URL and reconcile a separate PR from `automation/sync-v1-spec-override`.

## DEV MES acceptance preflight

Install this checkout's Python package with `python -m pip install -e ./python` in a virtual
environment. Run from the repository root with a current `plasma-infra` checkout.

```sh
python examples/acceptance/mes_dev.py --infra /path/to/plasma-infra
```

The preflight checks OAuth discovery and the pinned API spec on DEV, verifies the public error
shape for an anonymous request, and checks that the DEV web host responds.

For the scoped service-principal read, provision a principal in the DEV sandbox, inject
`PLASMA_CLIENT_ID` and `PLASMA_CLIENT_SECRET` into the environment, and add `--service-read`.
For the scoped device read, add `--device-client <registered-DEV-public-client-id>` and approve
the displayed code as the DEV user after switching back to the parent organization. The default preflight and both scoped reads leave test records alone.

Use `--sandbox-resources` and `--sandbox-import` for resource and bulk-load writes. Give the
principal the corresponding read and write scopes. For bulk load, pass
`--import-released-revision <id>` with a released revision owned by that same source. These options create uniquely named fixtures
and leave them for verification. Use only a dedicated test source in DEV.

Use `--reconcile` with a fresh dedicated source that owns no existing records. Set
`PLASMA_RECONCILE_CLIENT_ID` and `PLASMA_RECONCILE_CLIENT_SECRET` with `parts:read`, `parts:write`,
`sync:read` and `sync:write`. Reconciliation
treats the fixture as the source's complete snapshot. Configure another DEV source as the feed
observer with `PLASMA_OBSERVER_CLIENT_ID`, `PLASMA_OBSERVER_CLIENT_SECRET`, and the
`parts:read` and `sync:read` scopes. Run this separately from the resource and bulk-load writes.

Use `--results-session <id>` with a provisioned service-advisor results principal to check a dispatched
fixture through the generated results and findings clients and locate the session in the feed.
Supply `PLASMA_RESULTS_CLIENT_ID` and `PLASMA_RESULTS_CLIENT_SECRET` with `results:read` and
`sync:read`.

The `--conformance` option delegates the common SDK assertions to the shared Python conformance
runner when it is present. For a results fixture with attached media, grant `results:media` and add `--require-evidence`.
Use `--expected-finality complete` for a completed, unapproved session and `--expected-finality final` after approval.

Use `--dispatch <order-id> <operation-id> <mapped-badge> <serial>` with `operation-starts:write`
to start and cancel a disposable dispatch. Use `--release-request <revision-id>` with
`revisions:release` for a Plasma-owned draft and finish the signature in the DEV browser.
Use `--rate-limit` with a disposable `parts:read` principal to verify that its DEV read budget
returns a 429 with throttle headers.
