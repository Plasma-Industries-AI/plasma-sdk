using Plasma.Sdk.Helpers;

if (args.Length != 1)
    throw new ArgumentException("Pass a new external part ID.");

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

var changes = await client.Api.V1.Changes.GetAsChangesGetResponseAsync(config =>
    config.QueryParameters.Cursor = Environment.GetEnvironmentVariable("PLASMA_CHANGE_CURSOR"))
    ?? throw new InvalidOperationException("The change feed response was empty.");
Console.WriteLine($"Changes: {changes.Data?.Count ?? 0}. More: {changes.HasMore}. Next cursor: {changes.NextCursor}");

static string RequiredEnvironmentVariable(string name) =>
    Environment.GetEnvironmentVariable(name) is { Length: > 0 } value
        ? value
        : throw new InvalidOperationException($"Set {name}.");
