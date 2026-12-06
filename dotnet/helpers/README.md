# Plasma .NET SDK

Reference `Plasma.Sdk.csproj` from a .NET 10 project. Set `PLASMA_API_URL` and `PLASMA_TOKEN_ISSUER` to your API and OAuth origins. For this example, use a service principal with `parts:read` and `parts:write` and an active source system.

```csharp
using Plasma.Sdk.Helpers;
using Plasma.Sdk.V1.Parts.ByExternalId;

using var client = new PlasmaClient(
    new Uri(Environment.GetEnvironmentVariable("PLASMA_API_URL")!),
    new Uri(Environment.GetEnvironmentVariable("PLASMA_TOKEN_ISSUER")!),
    TokenProvider.ClientCredentials(
        Environment.GetEnvironmentVariable("PLASMA_CLIENT_ID")!,
        Environment.GetEnvironmentVariable("PLASMA_CLIENT_SECRET")!,
        "parts:read parts:write"));

await foreach (var part in client.ListPartsAsync())
    Console.WriteLine(part.PartNumber);

var body = new ByExternalIdPutRequestBody { Name = "Valve assembly" };
var created = await client.UpsertPartAsync("erp-valve-42", body);
```

The create example assumes a new external ID. To update an existing part, read it with `GetPartAsync(partId)` and pass the returned `VersionedPart` to `UpdatePartAsync`, or pass its `ETag` to `UpsertPartAsync` for that part's external ID. A stale version surfaces as `PlasmaApiException` with status 412.

For interactive authorization, use `TokenProvider.DeviceGrant` and provide a callback that displays the verification URI and user code. For other generated operations use `client.Api.V1`. Use `PlasmaClient.IterateAsync` with an operation returning a `CursorPage<T>` for other cursor-based endpoints.
