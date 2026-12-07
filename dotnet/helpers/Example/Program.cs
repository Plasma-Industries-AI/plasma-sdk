using Plasma.Sdk.Helpers;

if (args.Length != 1)
{
    Console.Error.WriteLine("Usage: pass a new external part ID.");
    return 1;
}

using var client = new PlasmaClient(
    new Uri(RequiredEnvironmentVariable("PLASMA_API_URL")),
    new Uri(RequiredEnvironmentVariable("PLASMA_TOKEN_ISSUER")),
    TokenProvider.ClientCredentials(
        RequiredEnvironmentVariable("PLASMA_CLIENT_ID"),
        RequiredEnvironmentVariable("PLASMA_CLIENT_SECRET"),
        "parts:read parts:write sync:read"));

await foreach (var part in client.ListPartsAsync())
    Console.WriteLine(part.PartNumber);

var created = await client.UpsertPartAsync(args[0], new() { Name = "Valve assembly" });
Console.WriteLine($"Upserted {created.Id}");

var cursor = Environment.GetEnvironmentVariable("PLASMA_CHANGE_CURSOR");
var changes = await client.Api.V1.Changes.GetAsChangesGetResponseAsync(config =>
    config.QueryParameters.Cursor = string.IsNullOrEmpty(cursor) ? null : cursor)
    ?? throw new InvalidOperationException("The change feed response was empty.");
var nextCursor = string.IsNullOrEmpty(changes.NextCursor) ? "(none)" : changes.NextCursor;
Console.WriteLine($"Changes: {changes.Data?.Count ?? 0}. More: {changes.HasMore}. Next cursor: {nextCursor}");
return 0;

static string RequiredEnvironmentVariable(string name) =>
    Environment.GetEnvironmentVariable(name) is { Length: > 0 } value
        ? value
        : throw new InvalidOperationException($"Set {name}.");
