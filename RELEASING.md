# Releasing the SDKs

The release workflow publishes `Plasma.Sdk` to NuGet, `plasma-sdk` to PyPI and
`@plasma-industries-ai/sdk` to npm. The GitHub `release` environment is managed in
`plasma-infra/github/plasma_sdk.tf`. It requires a designated reviewer, and the
SDK release approver team controls `v*` tags.

## One-time registry setup

A registry owner registers the publisher in each registry before the first
release. Use GitHub owner `Plasma-Industries-AI`, repository `plasma-sdk`, workflow
filename `release.yml` and environment `release` in all three registrations.

| Registry | Setup |
| --- | --- |
| NuGet | Open **Trusted Publishing** in the account menu. Create a GitHub Actions policy scoped to `Plasma.Sdk` with permission to publish new packages and versions. Confirm that the Tofu-managed GitHub Actions `NUGET_USER` variable contains the NuGet profile username used by the policy. Check that the policy is active immediately before releasing. A pending policy for a private repository can expire after seven days. [NuGet trusted publishing](https://learn.microsoft.com/en-us/nuget/nuget-org/trusted-publishing) |
| PyPI | Add a pending publisher for `plasma-sdk` from account settings for the first release. For an existing project, use **Manage → Publishing**. [PyPI trusted publishing](https://docs.pypi.org/trusted-publishers/adding-a-publisher/) · [PyPI pending publishers](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) |
| npm | Use **Settings → Trusted Publisher** on `@plasma-industries-ai/sdk` and permit direct `npm publish`. If the package page does not exist, a maintainer must first establish ownership with an interactive, 2FA-approved `npm publish --access public` bootstrap at a version distinct from the first coordinated release. Verify package ownership and availability before choosing that bootstrap version. [npm trusted publishing](https://docs.npmjs.com/trusted-publishers/) · [Creating a scoped public package](https://docs.npmjs.com/creating-and-publishing-scoped-public-packages/) |

## First release preconditions

- The pinned spec and generated clients include the shared `ErrorResponse` schema.
- All three SDKs decode the import-job report unions in the
  [TypeScript](typescript/test/import-job-report.test.ts),
  [.NET](dotnet/tests/ImportJobReportTests.cs), and
  [Python](python/tests/test_import_job_report.py) decode tests run by
  `pipeline-tests`.
- `plasma-sdk` is public after the repository-history scan.
- Production serves [`/v1/openapi.json`](https://api.useplasma.ai/v1/openapi.json),
  and the response matches `spec/openapi.v1.json` in the commit to be tagged.

The `pipeline-tests` job in [SDK CI](.github/workflows/ci.yml) builds and checks
all three packages without uploading them to a registry. Engineering pushes the
first release tag after all preconditions and the registry setup are complete.

## Publish

1. Verify the publisher registrations and confirm the packages are cleared for public distribution.
2. Use a reviewed commit on `main` with the same version in
   `dotnet/helpers/Plasma.Sdk.csproj`, `python/pyproject.toml` and
   `typescript/package.json` (with a matching `package-lock.json`).
3. Run `python3 scripts/check-release.py v0.1.0` with the intended tag. The release
   accepts stable three-part versions. A mismatch, existing version or registry
   lookup error fails the check.
4. Dispatch [`sdk-conformance`](https://github.com/Plasma-Industries-AI/plasma-bff/actions/workflows/sdk-conformance.yml)
   from the `plasma-bff` `main` branch. Set `sdk_ref` to the full SHA of the SDK
   commit you will tag. Before pushing the tag, verify that the run succeeded
   and its summary shows that exact SHA. Save the run link for the release notes.
5. An authorized tagger pushes that tag on the reviewed commit. Once all three
   builds pass, a designated reviewer approves the `release` deployment in Actions.
   The workflow requests short-lived registry credentials through GitHub OIDC.
6. Verify all three registry listings at the tagged version. If a newer tag
   replaces a pending run in GitHub's concurrency queue, check the pending tag's
   run status before proceeding.
7. Create the GitHub Release for the existing tag after all three listings are
   verified. Include the conformance run link in the release notes and publish
   them from the SDK checkout with
   `gh release create vX.Y.Z --verify-tag --notes-file release-notes.md`,
   substituting the tag you pushed.

## Recover from a partial release

One registry can fail while the others finish publishing. Inspect each job and
verify exact versions on all three registries. If no registry has accepted the
version, fix the external failure and rerun. If any registry accepted it, the
version is consumed. Withdraw an unsafe version where it landed, then release
a new version through the full workflow.

- **NuGet** — Open the package's **Manage package** page, select the affected
  version, choose **Listing**, clear the listing option and save.
  [NuGet package unlisting](https://learn.microsoft.com/en-us/nuget/nuget-org/policies/deleting-packages)
- **PyPI** — Open **Manage → Releases**, select **Options → Yank** for that
  version, and record the reason.
  [PyPI yanking](https://docs.pypi.org/project-management/yanking/)
- **npm** — Run `npm deprecate @plasma-industries-ai/sdk@VERSION "REASON"`.
  If `latest` points to that version, move it to the last known-good version
  when available. Use `npm unpublish @plasma-industries-ai/sdk@VERSION` only when
  the registry's unpublish policy permits withdrawal and removal is required.
  [npm unpublish policy](https://docs.npmjs.com/policies/unpublish/) · [npm dist-tag](https://docs.npmjs.com/cli/commands/npm-dist-tag/)
