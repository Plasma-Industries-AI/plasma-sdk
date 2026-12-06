using System.Collections.Concurrent;
using System.Net;
using System.Text.Json;
using Microsoft.AspNetCore.Http;
using Plasma.Sdk.Helpers;
using Plasma.Sdk.V1.Parts.ByExternalId;
using Plasma.Sdk.V1.Parts.Item;
using Xunit;
using Client = Plasma.Sdk.Helpers.PlasmaClient;

namespace Plasma.Sdk.Tests;

public sealed class PlasmaClientTests
{
    private static TokenProvider Credentials() => TokenProvider.ClientCredentials("test-client", "test-secret");

    [Fact]
    public async Task Concurrent_calls_share_a_token_and_renew_client_credentials_at_expiry()
    {
        var grants = new ConcurrentQueue<IFormCollection>();
        var bearer = new ConcurrentQueue<string>();
        var clock = new TestClock();
        await using var issuer = await StubServer.StartAsync(async context =>
        {
            if (context.Request.Path != "/oauth/token")
            {
                context.Response.StatusCode = 404;
                return;
            }
            grants.Enqueue(await context.Request.ReadFormAsync());
            await StubServer.TokenAsync(context, $"token-{grants.Count}");
        });
        await using var api = await StubServer.StartAsync(context =>
        {
            bearer.Enqueue(context.Request.Headers.Authorization.ToString());
            return StubServer.JsonAsync(context, 200, new { ok = true });
        });
        using var client = new Client(api.Url, issuer.Url,
            TokenProvider.ClientCredentials("shop client", "secret&value", "parts:read parts:write"), timeProvider: clock);

        await Task.WhenAll(Enumerable.Range(0, 12).Select(_ => client.Api.V1.Ping.GetAsPingGetResponseAsync()));
        Assert.Single(grants);
        Assert.Equal(12, bearer.Count);
        Assert.All(bearer, value => Assert.Equal("Bearer token-1", value));

        clock.Advance(TimeSpan.FromSeconds(100));
        await Task.WhenAll(Enumerable.Range(0, 12).Select(_ => client.Api.V1.Ping.GetAsPingGetResponseAsync()));
        Assert.Equal(2, grants.Count);
        Assert.All(bearer.Skip(12), value => Assert.Equal("Bearer token-2", value));
        Assert.All(grants, grant =>
        {
            Assert.Equal("client_credentials", grant["grant_type"].ToString());
            Assert.Equal("shop client", grant["client_id"].ToString());
            Assert.Equal("secret&value", grant["client_secret"].ToString());
            Assert.Equal("parts:read parts:write", grant["scope"].ToString());
        });
    }

    [Fact]
    public async Task Device_grant_polls_and_uses_each_rotated_refresh_token()
    {
        var forms = new ConcurrentQueue<IFormCollection>();
        var bearer = new ConcurrentQueue<string>();
        var clock = new TestClock();
        var authorizations = new List<DeviceAuthorization>();
        var serverPolls = 0;
        var refreshes = 0;
        await using var server = await StubServer.StartAsync(async context =>
        {
            switch (context.Request.Path.Value)
            {
                case "/oauth/device_authorization":
                    forms.Enqueue(await context.Request.ReadFormAsync());
                    await StubServer.JsonAsync(context, 200, new
                    {
                        device_code = "private-code", user_code = "ABCD",
                        verification_uri = "https://example.test/activate",
                        verification_uri_complete = "https://example.test/activate?code=ABCD",
                        expires_in = 90, interval = 2,
                    });
                    return;
                case "/oauth/token":
                    var form = await context.Request.ReadFormAsync();
                    forms.Enqueue(form);
                    if (form["grant_type"] == "refresh_token")
                    {
                        var rotation = Interlocked.Increment(ref refreshes);
                        await StubServer.TokenAsync(context, $"renewed-{rotation}", $"rotation-{rotation}");
                        return;
                    }
                    switch (Interlocked.Increment(ref serverPolls))
                    {
                        case 1:
                            await StubServer.JsonAsync(context, 400, new { error = "authorization_pending" });
                            return;
                        case 2:
                            await StubServer.JsonAsync(context, 400, new { error = "slow_down" });
                            return;
                        default:
                            await StubServer.TokenAsync(context, "approved", "rotation-0");
                            return;
                    }
                default:
                    bearer.Enqueue(context.Request.Headers.Authorization.ToString());
                    await StubServer.JsonAsync(context, 200, new { ok = true });
                    return;
            }
        });
        using var client = new Client(server.Url, server.Url, TokenProvider.DeviceGrant("human-client", (display, _) =>
        {
            authorizations.Add(display);
            return ValueTask.CompletedTask;
        }, "parts:read"), timeProvider: clock);

        await client.Api.V1.Ping.GetAsPingGetResponseAsync();
        for (var rotation = 0; rotation < 2; rotation++)
        {
            clock.Advance(TimeSpan.FromSeconds(100));
            await Task.WhenAll(client.Api.V1.Ping.GetAsPingGetResponseAsync(),
                client.Api.V1.Ping.GetAsPingGetResponseAsync());
        }

        var authorization = Assert.Single(authorizations);
        Assert.Equal("ABCD", authorization.UserCode);
        Assert.Equal(new Uri("https://example.test/activate"), authorization.VerificationUri);
        Assert.Equal(new Uri("https://example.test/activate?code=ABCD"), authorization.VerificationUriComplete);
        Assert.Equal(new[] { 2d, 2d, 7d }, clock.Delays.Select(delay => delay.TotalSeconds));
        Assert.Equal(new[] { "Bearer approved", "Bearer renewed-1", "Bearer renewed-1", "Bearer renewed-2", "Bearer renewed-2" }, bearer);
        Assert.Equal("parts:read", forms.First()["scope"].ToString());
        Assert.All(forms, form => Assert.Equal("human-client", form["client_id"].ToString()));
        Assert.All(forms.Skip(1).Take(3), form =>
        {
            Assert.Equal("urn:ietf:params:oauth:grant-type:device_code", form["grant_type"].ToString());
            Assert.Equal("private-code", form["device_code"].ToString());
            Assert.False(form.ContainsKey("scope"));
        });
        Assert.Equal(new[] { "rotation-0", "rotation-1" }, forms.Skip(4).Select(form => form["refresh_token"].ToString()));
    }

    [Fact]
    public async Task Device_authorization_stops_at_expiry_without_an_early_poll()
    {
        var paths = new ConcurrentQueue<string>();
        var clock = new TestClock();
        await using var server = await StubServer.StartAsync(context =>
        {
            paths.Enqueue(context.Request.Path.ToString());
            return StubServer.JsonAsync(context, 200, new
            {
                device_code = "private-code", user_code = "ABCD",
                verification_uri = "https://example.test/activate", expires_in = 3, interval = 5,
            });
        });
        using var client = new Client(server.Url, server.Url,
            TokenProvider.DeviceGrant("device-client", (_, _) => ValueTask.CompletedTask), timeProvider: clock);

        var error = await Assert.ThrowsAsync<PlasmaApiException>(() => client.Api.V1.Ping.GetAsPingGetResponseAsync());

        Assert.Equal("expired_token", error.Code);
        Assert.Equal("/oauth/device_authorization", Assert.Single(paths));
        Assert.Equal(TimeSpan.FromSeconds(3), Assert.Single(clock.Delays));
    }

    [Fact]
    public async Task Parts_iteration_follows_opaque_cursors_and_upsert_uses_the_generated_write()
    {
        const string cursor = "page +/=?";
        const string externalId = " ERP/part +1 ";
        var requests = new ConcurrentQueue<(string Method, string Path, string Cursor, string ExternalId, string Key, string IfMatch)>();
        var first = Guid.NewGuid();
        var second = Guid.NewGuid();
        var filters = new ConcurrentQueue<(string PartNumber, string Limit)>();
        var writes = 0;
        await using var server = await StubServer.StartAsync(context =>
        {
            if (context.Request.Path == "/oauth/token")
                return StubServer.TokenAsync(context);
            var req = context.Request;
            var pageCursor = req.Query["cursor"].ToString();
            requests.Enqueue((req.Method, req.Path, pageCursor, req.Query["external_id"].ToString(),
                req.Headers["Idempotency-Key"].ToString(), req.Headers.IfMatch.ToString()));
            if (HttpMethods.IsPut(req.Method))
            {
                var write = Interlocked.Increment(ref writes);
                context.Response.Headers.ETag = $"\"write-{write}\"";
                return StubServer.JsonAsync(context, write == 1 ? 201 : 200, new { id = second, name = "Replacement" });
            }
            filters.Enqueue((req.Query["part_number"].ToString(), req.Query["limit"].ToString()));
            var firstPage = pageCursor.Length == 0;
            return StubServer.JsonAsync(context, 200, new
            {
                data = new[] { new { id = firstPage ? first : second } },
                next_cursor = firstPage ? cursor : null,
                has_more = firstPage,
            });
        });
        using var client = new Client(server.Url, server.Url, Credentials());

        var partIds = new List<Guid?>();
        await foreach (var part in client.ListPartsAsync(query =>
        {
            query.PartNumber = "PN +A";
            query.Limit = 25;
        }))
            partIds.Add(part.Id);
        var body = new ByExternalIdPutRequestBody { Name = "Replacement" };
        var created = await client.UpsertPartAsync(externalId, body);
        var updated = await client.UpsertPartAsync(externalId, body, created);

        Assert.Equal(new Guid?[] { first, second }, partIds);
        Assert.Equal(new[] { ("PN +A", "25"), ("PN +A", "25") }, filters);
        Assert.Equal(second, updated.Id);
        Assert.Equal("\"write-2\"", updated.ETag);
        Assert.Equal("\"write-1\"", created.ETag);
        Assert.Collection(requests,
            initial => Assert.Equal(("GET", "/v1/parts", "", "", "", ""), initial),
            next => Assert.Equal(("GET", "/v1/parts", cursor, "", "", ""), next),
            write =>
            {
                Assert.Equal(("PUT", "/v1/parts/by-external-id", "", externalId),
                    (write.Method, write.Path, write.Cursor, write.ExternalId));
                Assert.True(Guid.TryParse(write.Key, out _));
                Assert.Empty(write.IfMatch);
            },
            write => Assert.Equal("\"write-1\"", write.IfMatch));
    }

    [Fact]
    public async Task Retry_after_and_jitter_preserve_the_same_body_and_key_within_each_write()
    {
        var requests = new ConcurrentQueue<(string Key, string IfMatch, string Body)>();
        var clock = new TestClock();
        var id = Guid.NewGuid();
        await using var server = await StubServer.StartAsync(async context =>
        {
            if (context.Request.Path == "/oauth/token")
            {
                await StubServer.TokenAsync(context);
                return;
            }
            var req = context.Request;
            using var reader = new StreamReader(req.Body);
            requests.Enqueue((req.Headers["Idempotency-Key"].ToString(), req.Headers.IfMatch.ToString(),
                await reader.ReadToEndAsync()));
            switch (requests.Count)
            {
                case 1:
                    context.Response.Headers.RetryAfter = "2";
                    await StubServer.JsonAsync(context, 429, new { code = "rate_limited" });
                    break;
                case 2:
                    context.Response.Headers.RetryAfter = clock.GetUtcNow().AddSeconds(4).ToString("R");
                    await StubServer.JsonAsync(context, 429, new { code = "rate_limited" });
                    break;
                case 3:
                    await StubServer.JsonAsync(context, 503, new { code = "service_unavailable" });
                    break;
                case 4:
                    await StubServer.JsonAsync(context, 409, new { code = "revision_busy" });
                    break;
                default:
                    context.Response.Headers.ETag = "\"tag-next\"";
                    await StubServer.JsonAsync(context, 200, new { id, name = "Pump" });
                    break;
            }
        });
        using var client = new Client(server.Url, server.Url, Credentials(), maxAttempts: 5, timeProvider: clock);
        var body = new ByExternalIdPutRequestBody { Name = "Pump" };

        await client.UpsertPartAsync("pump", body, new VersionedPart<Guid>(id, id, "\"tag\""));
        await client.UpsertPartAsync("pump", body);
        await client.Api.V1.Parts.ByExternalId.PutAsByExternalIdPutResponseAsync(body, config =>
        {
            config.QueryParameters.ExternalId = "pump";
            config.Headers.Add("Idempotency-Key", "caller-provided");
        });

        var attempts = requests.ToArray();
        Assert.Equal(7, attempts.Length);
        Assert.True(Guid.TryParse(attempts[0].Key, out _));
        using var payload = JsonDocument.Parse(attempts[0].Body);
        Assert.Equal("Pump", payload.RootElement.GetProperty("name").GetString());
        Assert.Equal("\"tag\"", attempts[0].IfMatch);
        Assert.All(attempts.Take(5), attempt => Assert.Equal(attempts[0], attempt));
        Assert.NotEqual(attempts[0].Key, attempts[5].Key);
        Assert.Equal("caller-provided", attempts[6].Key);
        Assert.Collection(clock.Delays,
            delta => Assert.Equal(TimeSpan.FromSeconds(2), delta),
            date => Assert.Equal(TimeSpan.FromSeconds(4), date),
            unavailable => Assert.InRange(unavailable.TotalMilliseconds, 400, 800),
            busy => Assert.InRange(busy.TotalMilliseconds, 800, 1600));
    }

    [Theory]
    [InlineData(400, "invalid_request", 1)]
    [InlineData(409, "record_externally_owned", 1)]
    [InlineData(500, "internal_error", 2)]
    public async Task Errors_preserve_wire_details_and_retry_only_eligible_statuses(int status, string code, int attempts)
    {
        var calls = 0;
        var componentId = Guid.NewGuid();
        await using var server = await StubServer.StartAsync(context =>
        {
            if (context.Request.Path == "/oauth/token")
                return StubServer.TokenAsync(context);
            Interlocked.Increment(ref calls);
            context.Response.Headers["X-Request-Id"] = "header-id";
            return StubServer.JsonAsync(context, status, new
            {
                code, error = "Request failed", request_id = "body-id",
                violations = new[] { new { path = "name", code = "required", message = "Supply a name" } },
                positions = new[] { new { position = 3, component_part_id = componentId, reason = "archived" } },
            });
        });
        using var client = new Client(server.Url, server.Url, Credentials(), maxAttempts: 2, timeProvider: new TestClock());

        var error = await Assert.ThrowsAsync<PlasmaApiException>(() => client.Api.V1.Parts.GetAsPartsGetResponseAsync());

        Assert.Equal(attempts, calls);
        Assert.Equal(status, error.Status);
        Assert.Equal(code, error.Code);
        Assert.Equal("body-id", error.RequestId);
        Assert.Equal("Request failed", error.Message);
        Assert.Equal(new PlasmaViolation("name", "required", "Supply a name"), Assert.Single(error.Violations));
        Assert.Equal(new PlasmaComponentPosition(3, componentId, "archived"), Assert.Single(error.Positions));
    }

    [Theory]
    [InlineData(502, "", null, "HTTP 502")]
    [InlineData(400, """{"error":"Request failed"}""", null, "Request failed")]
    [InlineData(400, """{"code":"","request_id":""}""", null, "HTTP 400")]
    [InlineData(400, """{"error":"Request failed","code":"http_error"}""", "http_error", "Request failed")]
    public async Task Response_errors_only_use_explicit_codes(int status, string body, string? code, string message)
    {
        await using var server = await StubServer.StartAsync(context =>
        {
            if (context.Request.Path == "/oauth/token")
                return StubServer.TokenAsync(context);
            context.Response.StatusCode = status;
            context.Response.Headers["X-Request-Id"] = "proxy-id";
            context.Response.ContentType = "application/json";
            return context.Response.WriteAsync(body);
        });
        using var client = new Client(server.Url, server.Url, Credentials(), maxAttempts: 1);

        var error = await Assert.ThrowsAsync<PlasmaApiException>(() => client.Api.V1.Parts.GetAsPartsGetResponseAsync());

        Assert.Equal(code, error.Code);
        Assert.Equal(message, error.Message);
        Assert.Equal(status, error.Status);
        Assert.Equal("proxy-id", error.RequestId);
    }

    [Fact]
    public async Task A_part_update_retains_the_etag_from_its_own_read()
    {
        var id = Guid.NewGuid();
        var reads = 0;
        var versions = new ConcurrentQueue<(string Path, string ETag, string IdempotencyKey)>();
        await using var server = await StubServer.StartAsync(context =>
        {
            if (context.Request.Path == "/oauth/token")
                return StubServer.TokenAsync(context);
            if (HttpMethods.IsGet(context.Request.Method))
            {
                context.Response.Headers.ETag = $"\"v{Interlocked.Increment(ref reads)}\"";
                return StubServer.JsonAsync(context, 200, new { id });
            }
            var etag = context.Request.Headers.IfMatch.ToString();
            versions.Enqueue((context.Request.Path, etag, context.Request.Headers["Idempotency-Key"].ToString()));
            if (etag != "\"v2\"")
                return StubServer.JsonAsync(context, 412, new { code = "precondition_failed" });
            context.Response.Headers.ETag = "\"v3\"";
            return StubServer.JsonAsync(context, 200, new { id, name = "Rename" });
        });
        using var client = new Client(server.Url, server.Url, Credentials());
        var oldVersion = await client.GetPartAsync(id);
        var currentVersion = await client.GetPartAsync(id);
        var body = new PartsPatchRequestBody { Name = "Rename" };

        var error = await Assert.ThrowsAsync<PlasmaApiException>(() => client.UpdatePartAsync(oldVersion, body));
        var updated = await client.UpdatePartAsync(currentVersion, body);

        Assert.Equal((int)HttpStatusCode.PreconditionFailed, error.Status);
        Assert.Equal("Rename", updated.Value.Name);
        Assert.Equal("\"v3\"", updated.ETag);
        Assert.Equal(new[] { ($"/v1/parts/{id}", "\"v1\""), ($"/v1/parts/{id}", "\"v2\"") }, versions.Select(write => (write.Path, write.ETag)));
        Assert.All(versions, write => Assert.True(Guid.TryParse(write.IdempotencyKey, out _),
            "The PATCH has no generated idempotency key."));
    }

    [Fact]
    public async Task Absolute_request_urls_and_redirects_cannot_send_credentials_to_another_origin()
    {
        var foreignHits = 0;
        var tokenRequests = 0;
        await using var foreign = await StubServer.StartAsync(context =>
        {
            Interlocked.Increment(ref foreignHits);
            return StubServer.JsonAsync(context, 200, new { });
        });
        await using var server = await StubServer.StartAsync(context =>
        {
            if (context.Request.Path == "/oauth/token")
            {
                Interlocked.Increment(ref tokenRequests);
                return StubServer.TokenAsync(context);
            }
            context.Response.Headers["X-Request-Id"] = "proxy-id";
            context.Response.Redirect(foreign.Url.AbsoluteUri);
            return context.Response.WriteAsync("Redirect");
        });
        using var client = new Client(server.Url, server.Url, Credentials());

        await Assert.ThrowsAsync<InvalidOperationException>(() =>
            client.Api.V1.Parts.WithUrl(new Uri(foreign.Url, "/v1/parts").AbsoluteUri).GetAsPartsGetResponseAsync());
        Assert.Equal(0, tokenRequests);
        var error = await Assert.ThrowsAsync<PlasmaApiException>(() => client.Api.V1.Parts.GetAsPartsGetResponseAsync());
        Assert.Equal((int)HttpStatusCode.Found, error.Status);
        Assert.Null(error.Code);
        Assert.Equal("HTTP 302", error.Message);
        Assert.Equal("proxy-id", error.RequestId);
        Assert.Equal(1, tokenRequests);
        Assert.Equal(0, foreignHits);
    }
}
