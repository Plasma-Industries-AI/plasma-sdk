using System.Net;
using System.Net.Http.Headers;

namespace Plasma.Sdk.Helpers;

internal sealed class PlasmaTransport(Uri apiBase, TokenCache tokens, int maxAttempts, TimeProvider clock,
    TimeSpan requestTimeout) : HttpMessageHandler
{
    private const string IdempotencyKey = "Idempotency-Key";
    private readonly HttpClient http = new(CreateHandler()) { Timeout = requestTimeout };

    internal static SocketsHttpHandler CreateHandler() => new()
    {
        AllowAutoRedirect = false,
        UseCookies = false,
        PooledConnectionLifetime = TimeSpan.FromMinutes(5),
    };

    protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage request,
        CancellationToken cancellationToken)
    {
        if (request.RequestUri is not { } uri ||
            !string.Equals(uri.GetLeftPart(UriPartial.Authority), apiBase.GetLeftPart(UriPartial.Authority),
                StringComparison.OrdinalIgnoreCase))
            throw new InvalidOperationException("Request URL is outside the configured API origin.");

        if (request.Method.Method is "POST" or "PUT" or "PATCH" or "DELETE" &&
            !request.Headers.Contains(IdempotencyKey))
            request.Headers.Add(IdempotencyKey, Guid.NewGuid().ToString());

        var content = request.Content is null
            ? null : await request.Content.ReadAsByteArrayAsync(cancellationToken).ConfigureAwait(false);
        for (var attempt = 1; ; attempt++)
        {
            using var outgoing = new HttpRequestMessage(request.Method, uri)
            {
                Version = request.Version,
                VersionPolicy = request.VersionPolicy,
            };
            foreach (var header in request.Headers)
                outgoing.Headers.TryAddWithoutValidation(header.Key, header.Value);
            if (content is not null)
            {
                outgoing.Content = new ByteArrayContent(content);
                foreach (var header in request.Content!.Headers)
                    outgoing.Content.Headers.TryAddWithoutValidation(header.Key, header.Value);
            }
            var accessToken = await tokens.GetAsync(cancellationToken).ConfigureAwait(false);
            outgoing.Headers.Authorization = new AuthenticationHeaderValue("Bearer", accessToken.Value);

            var response = await http.SendAsync(outgoing, cancellationToken).ConfigureAwait(false);
            if (response.StatusCode == HttpStatusCode.Unauthorized)
                tokens.Invalidate(accessToken);
            if (response.IsSuccessStatusCode)
                return response;
            TimeSpan delay;
            using (response)
            {
                var error = await PlasmaApiException.ReadAsync(response, cancellationToken).ConfigureAwait(false);
                if (attempt >= maxAttempts || !ShouldRetry(error))
                    throw error;
                var ceiling = Math.Min(5_000, 200 * Math.Pow(2, Math.Min(attempt - 1, 5)));
                delay = TimeSpan.FromMilliseconds(ceiling * (0.5 + Random.Shared.NextDouble() / 2));
                var retryAfter = response.Headers.RetryAfter;
                var minimum = retryAfter?.Delta ?? (retryAfter?.Date - clock.GetUtcNow());
                if (minimum > delay)
                    delay = minimum.Value;
            }
            await TokenProvider.WaitAsync(delay, clock, cancellationToken).ConfigureAwait(false);
        }
    }

    protected override void Dispose(bool disposing)
    {
        if (disposing)
            http.Dispose();
        base.Dispose(disposing);
    }

    private static bool ShouldRetry(PlasmaApiException error) =>
        error.Status is >= 500 and <= 599 ||
        error.Status == (int)HttpStatusCode.TooManyRequests ||
        error.Status == (int)HttpStatusCode.Conflict && error.Code == "revision_busy";
}
