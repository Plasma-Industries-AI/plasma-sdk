using System.Runtime.CompilerServices;
using Microsoft.Kiota.Abstractions.Authentication;
using Microsoft.Kiota.Http.HttpClientLibrary;
using Microsoft.Kiota.Http.HttpClientLibrary.Middleware;
using Microsoft.Kiota.Http.HttpClientLibrary.Middleware.Options;
using Plasma.Sdk.V1.Parts;
using Plasma.Sdk.V1.Parts.ByExternalId;
using Plasma.Sdk.V1.Parts.Item;
using Part = Plasma.Sdk.V1.Parts.Item.PartsGetResponse;

namespace Plasma.Sdk.Helpers;

public sealed record VersionedPart(Guid Id, Part Value, string ETag);
public sealed record CursorPage<T>(IReadOnlyList<T> Items, string? NextCursor);

public sealed class PlasmaClient : IDisposable
{
    private readonly HttpClient issuerClient;
    private readonly HttpClient apiClient;

    public global::Plasma.Sdk.PlasmaClient Api { get; }

    public PlasmaClient(Uri baseUrl, Uri tokenIssuer, TokenProvider tokenProvider, int maxAttempts = 4,
        TimeProvider? timeProvider = null)
    {
        ValidateUrl(baseUrl, nameof(baseUrl));
        ValidateUrl(tokenIssuer, nameof(tokenIssuer));
        ArgumentNullException.ThrowIfNull(tokenProvider);
        ArgumentOutOfRangeException.ThrowIfLessThan(maxAttempts, 1);

        var clock = timeProvider ?? TimeProvider.System;
        issuerClient = new HttpClient(new SocketsHttpHandler { AllowAutoRedirect = false, UseCookies = false })
        {
            BaseAddress = tokenIssuer,
        };
        var tokens = new TokenCache(issuerClient, tokenProvider, clock);
        apiClient = new HttpClient(new HeadersInspectionHandler
        {
            InnerHandler = new PlasmaTransport(baseUrl, tokens, maxAttempts, clock),
        });
        var adapter = new HttpClientRequestAdapter(new AnonymousAuthenticationProvider(), httpClient: apiClient)
        {
            BaseUrl = baseUrl.AbsoluteUri.TrimEnd('/'),
        };
        Api = new global::Plasma.Sdk.PlasmaClient(adapter);
    }

    public IAsyncEnumerable<PartsGetResponse_data> ListPartsAsync(CancellationToken cancellationToken = default) =>
        IterateAsync<PartsGetResponse_data>(async (cursor, ct) =>
        {
            var page = await Api.V1.Parts.GetAsPartsGetResponseAsync(
                config => config.QueryParameters.Cursor = cursor, ct).ConfigureAwait(false)
                ?? throw new InvalidDataException("Parts list returned an empty response.");
            return new CursorPage<PartsGetResponse_data>(page.Data ?? [], page.NextCursor);
        }, cancellationToken);

    public static async IAsyncEnumerable<T> IterateAsync<T>(
        Func<string?, CancellationToken, Task<CursorPage<T>>> fetchPage,
        [EnumeratorCancellation] CancellationToken cancellationToken = default)
    {
        ArgumentNullException.ThrowIfNull(fetchPage);
        string? cursor = null;
        do
        {
            cancellationToken.ThrowIfCancellationRequested();
            var page = await fetchPage(cursor, cancellationToken).ConfigureAwait(false);
            foreach (var item in page.Items)
            {
                cancellationToken.ThrowIfCancellationRequested();
                yield return item;
            }
            if (page.NextCursor is not null && page.NextCursor == cursor)
                throw new InvalidDataException("The API returned the same paging cursor twice.");
            cursor = page.NextCursor;
        } while (!string.IsNullOrEmpty(cursor));
    }

    public async Task<VersionedPart> GetPartAsync(Guid id, CancellationToken cancellationToken = default)
    {
        var headers = new HeadersInspectionHandlerOption { InspectResponseHeaders = true };
        var part = await Api.V1.Parts[id].GetAsPartsGetResponseAsync(
            config => config.Options.Add(headers), cancellationToken).ConfigureAwait(false)
            ?? throw new InvalidDataException("Part read returned an empty response.");
        if (!headers.ResponseHeaders.TryGetValue("ETag", out var values) ||
            values.SingleOrDefault() is not { } etag ||
            !System.Net.Http.Headers.EntityTagHeaderValue.TryParse(etag, out var parsed) || parsed.IsWeak ||
            parsed.Tag == "*")
            throw new InvalidDataException("Part read did not return a strong ETag.");
        return new VersionedPart(id, part, etag);
    }

    public Task<PartsPatchResponse?> UpdatePartAsync(VersionedPart version, PartsPatchRequestBody body,
        CancellationToken cancellationToken = default) =>
        Api.V1.Parts[version.Id].PatchAsPartsPatchResponseAsync(body,
            config => config.Headers.Add("If-Match", version.ETag), cancellationToken);

    public Task<ByExternalIdPutResponse?> UpsertPartAsync(string externalId, ByExternalIdPutRequestBody body,
        string? ifMatch = null, CancellationToken cancellationToken = default)
    {
        ArgumentException.ThrowIfNullOrEmpty(externalId);
        return Api.V1.Parts.ByExternalId.PutAsByExternalIdPutResponseAsync(body, config =>
        {
            config.QueryParameters.ExternalId = externalId;
            if (ifMatch is not null)
                config.Headers.Add("If-Match", ifMatch);
        }, cancellationToken);
    }

    public void Dispose()
    {
        apiClient.Dispose();
        issuerClient.Dispose();
    }

    private static void ValidateUrl(Uri url, string parameter)
    {
        if (url is null || !url.IsAbsoluteUri ||
            url.Scheme != Uri.UriSchemeHttps && !(url.Scheme == Uri.UriSchemeHttp && url.IsLoopback) ||
            url.UserInfo.Length != 0 || url.Query.Length != 0 || url.Fragment.Length != 0)
            throw new ArgumentException("Use an absolute HTTPS URL, or HTTP for a loopback server.", parameter);
    }
}
