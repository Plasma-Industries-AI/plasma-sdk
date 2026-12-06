using System.Net;
using System.Net.Http.Json;
using System.Text.Json;

namespace Plasma.Sdk.Helpers;

public sealed record DeviceAuthorization(string UserCode, Uri VerificationUri, Uri? VerificationUriComplete);

public sealed class TokenProvider
{
    private readonly string clientId;
    private readonly string? clientSecret;
    private readonly string? scope;
    private readonly Func<DeviceAuthorization, CancellationToken, ValueTask>? showCode;

    private TokenProvider(string clientId, string? clientSecret, string? scope,
        Func<DeviceAuthorization, CancellationToken, ValueTask>? showCode)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(clientId);
        this.clientId = clientId;
        this.clientSecret = clientSecret;
        this.scope = scope;
        this.showCode = showCode;
    }

    public static TokenProvider ClientCredentials(string clientId, string clientSecret, string? scope = null)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(clientSecret);
        return new TokenProvider(clientId, clientSecret, scope, null);
    }

    public static TokenProvider DeviceGrant(string clientId,
        Func<DeviceAuthorization, CancellationToken, ValueTask> showCode, string? scope = null)
    {
        ArgumentNullException.ThrowIfNull(showCode);
        return new TokenProvider(clientId, null, scope, showCode);
    }

    internal bool UsesDeviceGrant => showCode is not null;

    internal async Task<JsonElement> IssueAsync(HttpClient issuer, TimeProvider clock, string? refreshToken,
        CancellationToken cancellationToken)
    {
        if (refreshToken is not null)
            return await PostAsync(issuer, "oauth/token", cancellationToken, ("client_id", clientId),
                ("grant_type", "refresh_token"), ("refresh_token", refreshToken)).ConfigureAwait(false);

        if (clientSecret is not null)
            return await PostAsync(issuer, "oauth/token", cancellationToken, ("client_id", clientId),
                ("grant_type", "client_credentials"), ("client_secret", clientSecret), ("scope", scope)).ConfigureAwait(false);

        var started = clock.GetTimestamp();
        var device = await PostAsync(issuer, "oauth/device_authorization", cancellationToken,
            ("client_id", clientId), ("scope", scope)).ConfigureAwait(false);
        var expiresIn = TimeSpan.FromSeconds(device.PositiveSeconds("expires_in"));
        var interval = TimeSpan.FromSeconds(device.PositiveSeconds("interval", 5));
        var deviceCode = device.RequiredString("device_code");
        var verification = new Uri(device.RequiredString("verification_uri"), UriKind.Absolute);
        var complete = device.String("verification_uri_complete") is { } url ? new Uri(url, UriKind.Absolute) : null;
        await showCode!(new DeviceAuthorization(device.RequiredString("user_code"), verification, complete),
            cancellationToken).ConfigureAwait(false);

        for (var remaining = expiresIn - clock.GetElapsedTime(started); remaining > TimeSpan.Zero;
            remaining = expiresIn - clock.GetElapsedTime(started))
        {
            await WaitAsync(interval < remaining ? interval : remaining, clock, cancellationToken).ConfigureAwait(false);
            if (clock.GetElapsedTime(started) >= expiresIn)
                break;
            try
            {
                return await PostAsync(issuer, "oauth/token", cancellationToken, ("client_id", clientId),
                    ("grant_type", "urn:ietf:params:oauth:grant-type:device_code"),
                    ("device_code", deviceCode)).ConfigureAwait(false);
            }
            catch (PlasmaApiException error) when (error.Status == (int)HttpStatusCode.BadRequest &&
                error.Code is "authorization_pending" or "slow_down")
            {
                if (error.Code == "slow_down")
                    interval += TimeSpan.FromSeconds(5);
            }
        }
        throw new PlasmaApiException(HttpStatusCode.BadRequest, "expired_token", null, "Device authorization expired.");
    }

    internal static async Task WaitAsync(TimeSpan duration, TimeProvider clock, CancellationToken cancellationToken)
    {
        var maxTimerDelay = TimeSpan.FromDays(1);
        while (duration > maxTimerDelay)
        {
            await Task.Delay(maxTimerDelay, clock, cancellationToken).ConfigureAwait(false);
            duration -= maxTimerDelay;
        }
        await Task.Delay(duration, clock, cancellationToken).ConfigureAwait(false);
    }

    private static async Task<JsonElement> PostAsync(HttpClient issuer, string path, CancellationToken cancellationToken,
        params (string Key, string? Value)[] fields)
    {
        using var form = new FormUrlEncodedContent(fields
            .Where(field => field.Value is not null)
            .Select(field => KeyValuePair.Create(field.Key, field.Value!)));
        using var response = await issuer.PostAsync(path, form, cancellationToken).ConfigureAwait(false);
        if (!response.IsSuccessStatusCode)
            throw await PlasmaApiException.ReadAsync(response, cancellationToken, isOAuthResponse: true).ConfigureAwait(false);
        return await response.Content.ReadFromJsonAsync<JsonElement>(cancellationToken).ConfigureAwait(false);
    }
}

internal sealed class TokenCache(HttpClient issuer, TokenProvider provider, TimeProvider clock)
{
    private readonly SemaphoreSlim mutex = new(1);
    private AccessToken? accessToken;
    private string? refreshToken;

    internal sealed record AccessToken(string Value, long IssuedAt, TimeSpan Lifetime);

    internal void Invalidate(AccessToken rejected) => Interlocked.CompareExchange(ref accessToken, null, rejected);

    internal async Task<AccessToken> GetAsync(CancellationToken cancellationToken)
    {
        await mutex.WaitAsync(cancellationToken).ConfigureAwait(false);
        try
        {
            if (Volatile.Read(ref accessToken) is { } current && clock.GetElapsedTime(current.IssuedAt) < current.Lifetime)
                return current;
            JsonElement token;
            try
            {
                token = await provider.IssueAsync(issuer, clock, refreshToken, cancellationToken).ConfigureAwait(false);
            }
            catch (PlasmaApiException error) when (refreshToken is not null && error.Code == "invalid_grant")
            {
                refreshToken = null;
                token = await provider.IssueAsync(issuer, clock, null, cancellationToken).ConfigureAwait(false);
            }
            if (!string.Equals(token.RequiredString("token_type"), "Bearer", StringComparison.OrdinalIgnoreCase))
                throw new InvalidDataException("The issuer did not return a Bearer token.");
            var seconds = token.PositiveSeconds("expires_in");
            var renewed = new AccessToken(token.RequiredString("access_token"), clock.GetTimestamp(),
                TimeSpan.FromSeconds(seconds - Math.Min(30, seconds * 0.1)));
            if (provider.UsesDeviceGrant)
                refreshToken = token.String("refresh_token") ?? refreshToken;
            Volatile.Write(ref accessToken, renewed);
            return renewed;
        }
        finally
        {
            mutex.Release();
        }
    }
}
