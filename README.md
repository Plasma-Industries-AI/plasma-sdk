# Plasma SDK

Start with the [.NET, Python, and TypeScript quickstarts](docs/quickstart.md) or see the [API compatibility policy and limits](docs/api-policy.md).

The pinned public API description lives at `spec/openapi.v1.json`. Kiota generates the C#, Python, and TypeScript clients under each language's `generated/` directory. Handwritten code belongs in `helpers/`.

Install the Kiota version in `generators/kiota.version` and make `kiota`, `jq`, and `python3` available on your PATH. Regenerate after updating the spec with `bash generators/generate.sh` and `python3 generators/error-reference.py`. The generated clients require a request adapter configured with the API base URL.

CI checks that the generated trees match the pinned spec. Run `python3 -m unittest discover -s tests -v` to exercise the sync and regeneration pipeline locally.

The sync workflow runs daily and can be dispatched from `main`. It downloads the configured `PLASMA_API_SPEC_URL` and reconciles a single PR when the spec or generated clients change. Pass the optional `spec_url` input on a manual run to use a different OpenAPI URL and reconcile a separate PR from `automation/sync-v1-spec-override`.
