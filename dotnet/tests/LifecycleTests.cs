using System.Collections.Concurrent;
using Microsoft.AspNetCore.Http;
using Plasma.Sdk.Helpers;
using Xunit;
using Client = Plasma.Sdk.Helpers.PlasmaClient;

namespace Plasma.Sdk.Tests;

public sealed class LifecycleTests
{
    [Fact]
    public async Task OAuth_uses_the_configured_issuer_path()
    {
        var paths = new ConcurrentQueue<string>();
        await using var server = await StubServer.StartAsync(context =>
        {
            paths.Enqueue(context.Request.Path.ToString());
            return context.Request.Path switch
            {
                { Value: "/tenant/plasma/oauth/token" } => StubServer.TokenAsync(context),
                { Value: "/v1/ping" } => StubServer.JsonAsync(context, 200, new { ok = true }),
                _ => StubServer.JsonAsync(context, 404, new { error = "wrong_issuer_path" }),
            };
        });
        using var client = new Client(server.Url, new Uri(server.Url, "tenant/plasma"),
            TokenProvider.ClientCredentials("client", "secret"));

        await client.Api.V1.Ping.GetAsPingGetResponseAsync();

        Assert.Equal(new[] { "/tenant/plasma/oauth/token", "/v1/ping" }, paths);
    }

    [Fact]
    public async Task Client_credentials_reissue_with_the_secret_even_if_a_refresh_token_is_returned()
    {
        var forms = new ConcurrentQueue<IFormCollection>();
        var clock = new TestClock();
        await using var server = await StubServer.StartAsync(async context =>
        {
            if (context.Request.Path == "/oauth/token")
            {
                forms.Enqueue(await context.Request.ReadFormAsync());
                await StubServer.TokenAsync(context, refreshToken: "unused");
                return;
            }
            await StubServer.JsonAsync(context, 200, new { ok = true });
        });
        using var client = new Client(server.Url, server.Url, TokenProvider.ClientCredentials("client", "secret"),
            timeProvider: clock);
        await client.Api.V1.Ping.GetAsPingGetResponseAsync();
        clock.Advance(TimeSpan.FromSeconds(100));
        await client.Api.V1.Ping.GetAsPingGetResponseAsync();

        Assert.Equal(2, forms.Count);
        Assert.All(forms, form =>
        {
            Assert.Equal("client_credentials", form["grant_type"].ToString());
            Assert.Equal("secret", form["client_secret"].ToString());
        });
    }

    [Fact]
    public async Task Rejected_device_refresh_reauthorizes_in_the_same_call()
    {
        var grants = new ConcurrentQueue<string>();
        var clock = new TestClock();
        var displayed = 0;
        await using var server = await StubServer.StartAsync(async context =>
        {
            if (context.Request.Path == "/oauth/device_authorization")
            {
                await StubServer.JsonAsync(context, 200, new
                {
                    device_code = "device", user_code = "ABCD",
                    verification_uri = "https://example.test/activate", expires_in = 90, interval = 2,
                });
                return;
            }
            if (context.Request.Path == "/oauth/token")
            {
                var form = await context.Request.ReadFormAsync();
                var grant = form["grant_type"].ToString();
                grants.Enqueue(grant);
                if (grant == "refresh_token")
                    await StubServer.JsonAsync(context, 400, new { error = "invalid_grant" });
                else
                    await StubServer.TokenAsync(context, refreshToken: "rotation");
                return;
            }
            await StubServer.JsonAsync(context, 200, new { ok = true });
        });
        using var client = new Client(server.Url, server.Url, TokenProvider.DeviceGrant("client", (_, _) =>
        {
            displayed++;
            return ValueTask.CompletedTask;
        }), timeProvider: clock);
        await client.Api.V1.Ping.GetAsPingGetResponseAsync();
        clock.Advance(TimeSpan.FromSeconds(100));
        await client.Api.V1.Ping.GetAsPingGetResponseAsync();

        const string deviceGrant = "urn:ietf:params:oauth:grant-type:device_code";
        Assert.Equal(new[] { deviceGrant, "refresh_token", deviceGrant }, grants);
        Assert.Equal(2, displayed);
    }

    [Fact]
    public async Task A_terminal_401_renews_the_next_request_and_a_late_401_keeps_the_new_token()
    {
        var grants = 0;
        var requests = new ConcurrentQueue<string>();
        var held = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        var release = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        await using var server = await StubServer.StartAsync(async context =>
        {
            if (context.Request.Path == "/oauth/token")
            {
                await StubServer.TokenAsync(context, $"token-{Interlocked.Increment(ref grants)}");
                return;
            }
            var header = context.Request.Headers.Authorization.ToString();
            requests.Enqueue(header);
            if (context.Request.Path == "/late")
            {
                held.TrySetResult();
                await release.Task.WaitAsync(context.RequestAborted);
            }
            await StubServer.JsonAsync(context, header == "Bearer token-1" ? 401 : 200, new { code = "invalid_token" });
        });
        using var client = new Client(server.Url, server.Url, TokenProvider.ClientCredentials("client", "secret"));

        var late = client.Api.V1.Ping.WithUrl(new Uri(server.Url, "late").AbsoluteUri).GetAsPingGetResponseAsync();
        await held.Task;
        try
        {
            var error = await Assert.ThrowsAsync<PlasmaApiException>(() => client.Api.V1.Ping.GetAsPingGetResponseAsync());
            Assert.Equal(401, error.Status);
            Assert.Equal(2, requests.Count);
            await client.Api.V1.Ping.GetAsPingGetResponseAsync();
        }
        finally
        {
            release.TrySetResult();
            await Assert.ThrowsAsync<PlasmaApiException>(() => late);
        }
        await client.Api.V1.Ping.GetAsPingGetResponseAsync();

        Assert.Equal(new[] { "Bearer token-1", "Bearer token-1", "Bearer token-2", "Bearer token-2" }, requests);
        Assert.Equal(2, grants);
    }

    [Fact]
    public async Task A_slow_response_is_cancelled_by_its_own_attempt_timeout()
    {
        var requests = 0;
        await using var server = await StubServer.StartAsync(async context =>
        {
            if (context.Request.Path == "/oauth/token")
            {
                await StubServer.TokenAsync(context);
                return;
            }
            Interlocked.Increment(ref requests);
            await context.Response.StartAsync(context.RequestAborted);
            await Task.Delay(Timeout.InfiniteTimeSpan, context.RequestAborted);
        });
        using var client = new Client(server.Url, server.Url, TokenProvider.ClientCredentials("client", "secret"),
            requestTimeout: TimeSpan.FromSeconds(1));

        await Assert.ThrowsAnyAsync<OperationCanceledException>(() => client.Api.V1.Ping.GetAsPingGetResponseAsync());

        Assert.Equal(1, requests);
    }

    [Fact]
    public async Task Paging_rejects_a_repeated_cursor_when_more_pages_are_advertised()
    {
        var calls = 0;
        await using var server = await StubServer.StartAsync(context =>
        {
            if (context.Request.Path == "/oauth/token")
                return StubServer.TokenAsync(context);
            Interlocked.Increment(ref calls);
            return StubServer.JsonAsync(context, 200, new
            {
                data = Array.Empty<string>(), next_cursor = "repeated", has_more = true,
            });
        });
        using var client = new Client(server.Url, server.Url, TokenProvider.ClientCredentials("client", "secret"));

        await Assert.ThrowsAsync<InvalidDataException>(async () =>
        {
            await foreach (var part in client.ListPartsAsync())
                Assert.Fail("The stub yielded an unexpected part.");
        });

        Assert.Equal(2, calls);
    }

    [Fact]
    public async Task Paging_stops_on_the_checkpoint_when_has_more_is_false()
    {
        var calls = 0;
        await using var server = await StubServer.StartAsync(context =>
        {
            if (context.Request.Path == "/oauth/token")
                return StubServer.TokenAsync(context);
            var count = Interlocked.Increment(ref calls);
            return StubServer.JsonAsync(context, 200, new
            {
                data = Array.Empty<string>(), next_cursor = "checkpoint", has_more = count == 1,
            });
        });
        using var client = new Client(server.Url, server.Url, TokenProvider.ClientCredentials("client", "secret"));

        await foreach (var part in client.ListPartsAsync())
            Assert.Fail("The stub yielded an unexpected part.");

        Assert.Equal(2, calls);
    }
}
