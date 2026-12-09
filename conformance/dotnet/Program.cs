using Microsoft.Kiota.Abstractions.Serialization;
using Microsoft.Kiota.Http.HttpClientLibrary.Middleware.Options;
using Plasma.Sdk.Helpers;
using Plasma.Sdk.V1.ImportJobs;
using Plasma.Sdk.V1.ImportJobs.Item;
using Plasma.Sdk.V1.ImportJobs.Item.Report;
using Plasma.Sdk.V1.Parts;
using Plasma.Sdk.V1.Parts.ByExternalId;

string[] inputs = ["PLASMA_BASE_URL", "PLASMA_CLIENT_ID", "PLASMA_CLIENT_SECRET"];
foreach (var input in inputs)
{
    if (string.IsNullOrEmpty(Environment.GetEnvironmentVariable(input)))
    {
        Console.Error.WriteLine($"{input} is required");
        return 1;
    }
}

var step = "auth";
try
{
    var rawOrigin = Environment.GetEnvironmentVariable(inputs[0])!;
    var origin = new Uri(rawOrigin, UriKind.Absolute);
    var authorityStart = rawOrigin.IndexOf("://", StringComparison.Ordinal);
    Require(authorityStart >= 0 && rawOrigin.IndexOfAny(['/', '?', '#'], authorityStart + 3) < 0,
        "expected an API origin");
    using var client = new PlasmaClient(origin, origin, TokenProvider.ClientCredentials(
        Environment.GetEnvironmentVariable(inputs[1])!, Environment.GetEnvironmentVariable(inputs[2])!));
    var runId = Guid.NewGuid().ToString("N");
    var replayId = $"replay-{runId}";
    var ownedIds = new HashSet<Guid>();
    (string Name, Func<CancellationToken, Task> Check, int Timeout)[] checks =
    [
        ("auth", async ct =>
        {
            var page = await client.Api.V1.Parts.GetAsPartsGetResponseAsync(
                config => config.QueryParameters.Limit = 1, ct);
            Require(page?.Data is not null, "protected parts page did not decode");
        }, 120),
        ("paging", ct => Paging(client, runId, ownedIds, ct), 180),
        ("idempotent-upsert", ct => Replay(client, replayId, ownedIds, ct), 120),
        ("if-match", ct => IfMatch(client, $"version-{runId}", ownedIds, ct), 120),
        ("change-feed", ct => ChangeFeed(client, $"feed-{runId}", ownedIds, ct), 120),
        ("import-report", ct => ImportReport(client, replayId, ct), 120),
    ];

    foreach (var check in checks)
    {
        step = check.Name;
        using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(check.Timeout));
        await check.Check(timeout.Token);
        Console.WriteLine($"PASS {step}");
    }
    return 0;
}
catch (Exception error)
{
    var message = error switch
    {
        ScenarioFailure failure => failure.Message,
        PlasmaApiException api => $"SDK request failed (HTTP {api.Status})",
        OperationCanceledException => "timed out",
        _ => error.GetType().Name,
    };
    Console.Error.WriteLine($"{step}: {message}");
}
return 1;

static void Require(bool condition, string message)
{
    if (!condition)
        throw new ScenarioFailure(message);
}

static ByExternalIdPutRequestBody PartBody(string externalId, string name = "SDK conformance part") =>
    new() { Name = name, PartNumber = externalId };

static async Task Paging(PlasmaClient client, string runId, HashSet<Guid> ownedIds, CancellationToken ct)
{
    var expected = new HashSet<Guid>();
    var earliest = DateTimeOffset.MaxValue;
    Guid? source = null;
    for (var index = 0; index < 3; index++)
    {
        var externalId = $"page-{index}-{runId}";
        var part = await client.UpsertPartAsync(externalId, PartBody(externalId), cancellationToken: ct);
        source ??= part.Value.SourceSystemId;
        if (source is null || part.Value.SourceSystemId != source || part.Value.UpdatedAt is not { } updated)
            throw new ScenarioFailure("incomplete or inconsistent paging fixture");
        earliest = updated < earliest ? updated : earliest;
        Require(expected.Add(part.Id), "fixture upserts repeated a part ID");
    }
    ownedIds.UnionWith(expected);
    var updatedSince = earliest.AddSeconds(-1);

    while (true)
    {
        var seen = new HashSet<Guid>();
        var pages = 0;
        await foreach (var part in PlasmaClient.IterateAsync<PartsGetResponse_data>(async (cursor, token) =>
        {
            var page = await client.Api.V1.Parts.GetAsPartsGetResponseAsync(config =>
            {
                config.QueryParameters.Cursor = cursor;
                config.QueryParameters.Limit = 1;
                config.QueryParameters.SourceSystem = source;
                config.QueryParameters.UpdatedSince = updatedSince;
            }, token);
            var data = page?.Data ?? throw new ScenarioFailure("parts page did not decode");
            Require(data.Count <= 1, "parts page exceeded the requested size");
            pages++;
            return new(data, page!.NextCursor, page.HasMore);
        }, ct))
            Require(part.Id is { } id && seen.Add(id), "parts traversal returned a missing or repeated ID");

        if (expected.IsSubsetOf(seen))
        {
            Require(pages >= 2, "parts traversal did not cross a page boundary");
            return;
        }
        await Task.Delay(TimeSpan.FromSeconds(5), ct);
    }
}

static async Task Replay(PlasmaClient client, string externalId, HashSet<Guid> ownedIds, CancellationToken ct)
{
    var body = PartBody(externalId);
    const string replayHeader = "Idempotent-Replayed";
    var key = Guid.NewGuid().ToString();
    Task<ByExternalIdPutResponse?> Upsert(HeadersInspectionHandlerOption headers) =>
        client.Api.V1.Parts.ByExternalId.PutAsByExternalIdPutResponseAsync(body, config =>
        {
            config.QueryParameters.ExternalId = externalId;
            config.Headers.Add("Idempotency-Key", key);
            config.Options.Add(headers);
        }, ct);

    var initialHeaders = new HeadersInspectionHandlerOption { InspectResponseHeaders = true };
    var created = await Upsert(initialHeaders);
    Require(!initialHeaders.ResponseHeaders.ContainsKey(replayHeader), "first upsert was unexpectedly replayed");

    var repeatedHeaders = new HeadersInspectionHandlerOption { InspectResponseHeaders = true };
    var replayed = await Upsert(repeatedHeaders);
    Require(repeatedHeaders.ResponseHeaders.TryGetValue(replayHeader, out var values) && values.SequenceEqual(["true"]),
        "repeated key did not return a replayed response");
    if (created?.Id is not { } id || replayed?.Id != id)
        throw new ScenarioFailure("upsert replay did not return the original part ID");
    var listed = new List<Guid?>();
    await foreach (var part in client.ListPartsAsync(query =>
    {
        query.PartNumber = externalId;
        query.Limit = 1;
    }, ct))
        listed.Add(part.Id);
    Require(listed.Count == 1 && listed[0] == id, "expected exactly one listed fixture");
    ownedIds.Add(id);
}

static async Task IfMatch(PlasmaClient client, string externalId, HashSet<Guid> ownedIds, CancellationToken ct)
{
    var original = await client.UpsertPartAsync(externalId, PartBody(externalId), cancellationToken: ct);
    ownedIds.Add(original.Id);
    var updated = await client.UpsertPartAsync(externalId, PartBody(externalId, "Updated"), original, ct);
    Require(updated.Id == original.Id && updated.Value.Name == "Updated" && updated.ETag != original.ETag,
        "conditional update did not apply and advance the ETag");
    try
    {
        await client.UpsertPartAsync(externalId, PartBody(externalId, "Stale"), original, ct);
    }
    catch (PlasmaApiException error) when (error.Status == 412 && error.Code == "precondition_failed")
    {
        return;
    }
    throw new ScenarioFailure("stale update succeeded");
}

static async Task ChangeFeed(PlasmaClient client, string externalId, HashSet<Guid> ownedIds, CancellationToken ct)
{
    async Task<string?> Drain(string? cursor, HashSet<string> seen, CancellationToken token)
    {
        while (true)
        {
            var page = await client.Api.V1.Changes.GetAsChangesGetResponseAsync(config =>
            {
                config.QueryParameters.Cursor = cursor;
                config.QueryParameters.Limit = 1000;
            }, token);
            var data = page?.Data ?? throw new ScenarioFailure("change feed page did not decode");
            foreach (var item in data)
            {
                if (string.IsNullOrEmpty(item.Id) || item.RecordId is not { } id ||
                    item.RecordType is null || item.Op is null || item.ChangedAt is null)
                    throw new ScenarioFailure("change feed returned an incomplete event");
                Require(seen.Add(item.Id), "change feed repeated an event");
                Require(!ownedIds.Contains(id), "change feed echoed a part written by its own source");
            }
            if (page!.HasMore != true)
                return page.NextCursor;
            Require(!string.IsNullOrEmpty(page.NextCursor) && page.NextCursor != cursor,
                "change feed cursor did not advance");
            cursor = page.NextCursor;
        }
    }

    var priorEvents = new HashSet<string>();
    var checkpoint = await Drain(null, priorEvents, ct);
    var part = await client.UpsertPartAsync(externalId, PartBody(externalId), cancellationToken: ct);
    ownedIds.Add(part.Id);
    using var resume = CancellationTokenSource.CreateLinkedTokenSource(ct);
    resume.CancelAfter(TimeSpan.FromSeconds(15));
    try
    {
        while (true)
        {
            var next = await Drain(checkpoint, new HashSet<string>(priorEvents), resume.Token);
            if (!string.IsNullOrEmpty(next) && next != checkpoint)
                return;
            await Task.Delay(TimeSpan.FromSeconds(1), resume.Token);
        }
    }
    catch (OperationCanceledException) when (resume.IsCancellationRequested && !ct.IsCancellationRequested)
    {
        throw new ScenarioFailure("timed out waiting for the change-feed cursor to advance");
    }
}

static async Task ImportReport(PlasmaClient client, string externalId, CancellationToken ct)
{
    var row = new ImportJobsPostRequestBody_rows
    {
        RecordType = "part",
        Payload = new()
        {
            ImportJobsPostRequestBodyRowsPayloadMember1 = new()
            {
                AdditionalData =
                {
                    ["external_id"] = externalId,
                    ["fields"] = new UntypedObject(new Dictionary<string, UntypedNode>
                    {
                        ["name"] = new UntypedString("Proposed name"),
                        ["part_number"] = new UntypedString(externalId),
                    }),
                },
            },
        },
    };
    var created = await client.Api.V1.ImportJobs.PostAsImportJobsPostResponseAsync(new()
    {
        Kind = ImportJobsPostRequestBody_kind.Reconcile,
        DryRun = true,
        Rows = [row],
    }, cancellationToken: ct);
    var id = created?.Id ?? throw new ScenarioFailure("import job returned no ID");
    var job = client.Api.V1.ImportJobs[id];
    while (true)
    {
        var status = await job.GetAsImportJobsGetResponseAsync(cancellationToken: ct);
        switch (status?.Status)
        {
            case ImportJobsGetResponse_status.Succeeded:
                Require(status.FailedCount == 0, "import job reported failed rows");
                break;
            case ImportJobsGetResponse_status.Failed:
            case ImportJobsGetResponse_status.Cancelled:
                throw new ScenarioFailure("import job did not succeed");
            case null:
                throw new ScenarioFailure("import job status did not decode");
            default:
                await Task.Delay(TimeSpan.FromSeconds(1), ct);
                continue;
        }
        break;
    }

    await foreach (var entry in PlasmaClient.IterateAsync<ReportGetResponse.ReportGetResponse_data>(async (cursor, token) =>
    {
        var page = await job.Report.GetAsReportGetResponseAsync(config => config.QueryParameters.Cursor = cursor, token);
        var data = page?.Data ?? throw new ScenarioFailure("import report page did not decode");
        return new(data, page!.NextCursor, page.HasMore);
    }, ct))
    {
        if (entry.ReconciliationDifferenceDifferent is { } difference && difference.ExternalId == externalId)
        {
            Require(difference.ChangedFields?.Contains("name") == true, "report omitted the changed name");
            return;
        }
    }
    throw new ScenarioFailure("report omitted the typed difference for the fixture");
}

sealed class ScenarioFailure(string message) : Exception(message);
