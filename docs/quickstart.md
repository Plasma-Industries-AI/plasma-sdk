# Public API v1 quickstart

Run these examples from a checkout of this repository against a sandbox organization. Each sample obtains an OAuth token, lists parts, creates a part through the external-ID upsert, and reads one page of the change feed.

## Set up the sandbox

1. Sign in to the sandbox as an organization admin. In **Organization settings → Integrations → Service principals**, select **Create service principal**.
2. Name the principal, choose a role with organization access, enable **Work instructions editor** so you can grant `parts:write`, and select `parts:read`, `parts:write`, and `sync:read`. Save the client ID and secret when they appear.
3. Have your sandbox administrator register an active source system linked to the new principal. To register it via the administration API, use the admin web session to send `POST /orgs/{orgId}/source-systems` with `{"name":"Quickstart MES","kind":"mes","service_principal_id":"<principal UUID>"}`. Use the principal's `id` from `GET /orgs/{orgId}/service-principals` in the same admin session. API access must be enabled for the organization.
4. Set `PLASMA_API_URL` to the sandbox API origin and `PLASMA_TOKEN_ISSUER` to its OAuth issuer origin. Omit path suffixes such as `/v1` and `/oauth/token`. Set `PLASMA_CLIENT_ID` and `PLASMA_CLIENT_SECRET` from step 2 using your shell's secret injection or environment settings.

On its first request, the SDK posts a form to the issuer's `/oauth/token` using the `client_credentials` grant, then sends the access token as a bearer token to the API.

## .NET

Use .NET SDK 10 and run from the repository root.

```sh
dotnet run --project dotnet/helpers/Example/Plasma.Sdk.Example.csproj -- quickstart-dotnet-001
```

[View the .NET sample](../dotnet/helpers/Example/Program.cs).

## Python

Use Python 3.11 or newer and run from the repository root.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r python/helpers/requirements.txt
python -m python.helpers.list_and_upsert quickstart-python-001
```

[View the Python sample](../python/helpers/list_and_upsert.py).

## TypeScript

Use Node.js 22.12+, 24, or 26+, as specified in [package.json](../typescript/package.json).

```sh
cd typescript
npm ci
npm run build
node dist/helpers/list-and-upsert.js quickstart-typescript-001
```

[View the TypeScript sample](../typescript/helpers/list-and-upsert.ts).

## Read the result and continue the feed

An empty parts list is valid on the first run. The sample prints the upserted part's Plasma ID. Use a fresh external ID each time you run the create example. To update an existing part, read its current ETag and send it as `If-Match` on the upsert.

The initial `GET /v1/changes` request omits the cursor. The feed excludes writes from the caller's own source system, so it can be empty even after a successful upsert. To see a change in the sandbox, have another authorized principal create or update a part.

For a continuous integration, reuse the sample's change-feed call without repeating the upsert. Process the page before saving its `next_cursor`. Pass that opaque value as `cursor` on the next call (the samples accept it as `PLASMA_CHANGE_CURSOR`). Drain pages while `has_more` is true, then poll again using the saved cursor. If no cursor has been returned, keep omitting it. A `410 cursor_expired` means you must rebuild your view from a fresh snapshot and start a new feed traversal.

## Install from a package registry

Once a coordinated release is available, use the same tagged version for the package and the examples linked above.

| Language | Install and run |
| --- | --- |
| .NET | In a .NET 10 console project, run `dotnet add package Plasma.Sdk`. Replace the project's `Program.cs` with the linked sample and run `dotnet run -- quickstart-dotnet-001`. |
| Python | In an activated virtual environment, run `python -m pip install plasma-sdk`, then `python -m plasma_sdk.helpers.list_and_upsert quickstart-python-001`. |
| TypeScript | In an npm project, run `npm install @plasma-industries-ai/sdk`, then `node node_modules/@plasma-industries-ai/sdk/dist/helpers/list-and-upsert.js quickstart-typescript-001`. |
