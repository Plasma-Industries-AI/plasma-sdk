using System.Net.Http.Headers;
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

public abstract record VersionedPart(Guid Id, string ETag);
public sealed record VersionedPart<T>(Guid Id, T Value, string ETag) : VersionedPart(Id, ETag);
public sealed record CursorPage<T>(IReadOnlyList<T> Items, string? NextCursor, bool? HasMore = null);

public sealed class PlasmaClient : IDisposable
{
    private readonly HttpClient issuerClient;
    private readonly HttpClient apiClient;

    public global::Plasma.Sdk.PlasmaClient Api { get; }

    public PlasmaClient(Uri baseUrl, Uri tokenIssuer, TokenProvider tokenProvider, int maxAttempts = 4,
        TimeProvider? timeProvider = null, TimeSpan? requestTimeout = null)
    {
        ValidateUrl(baseUrl, nameof(baseUrl));
        ValidateUrl(tokenIssuer, nameof(tokenIssuer));
        ArgumentNullException.ThrowIfNull(tokenProvider);
        ArgumentOutOfRangeException.ThrowIfLessThan(maxAttempts, 1);

        var clock = timeProvider ?? TimeProvider.System;
        issuerClient = new HttpClient(PlasmaTransport.CreateHandler())
        {
            BaseAddress = new Uri(tokenIssuer.AbsoluteUri.TrimEnd('/') + "/"),
            Timeout = requestTimeout ?? TimeSpan.FromSeconds(100),
        };
        var tokens = new TokenCache(issuerClient, tokenProvider, clock);
        apiClient = new HttpClient(new HeadersInspectionHandler
        {
            InnerHandler = new PlasmaTransport(baseUrl, tokens, maxAttempts, clock, issuerClient.Timeout),
        }) { Timeout = Timeout.InfiniteTimeSpan };
        var adapter = new HttpClientRequestAdapter(new AnonymousAuthenticationProvider(), httpClient: apiClient)
        {
            BaseUrl = baseUrl.AbsoluteUri.TrimEnd('/'),
        };
        Api = new global::Plasma.Sdk.PlasmaClient(adapter);
    }

    public IAsyncEnumerable<PartsGetResponse_data> ListPartsAsync(
        Action<PartsRequestBuilder.PartsRequestBuilderGetQueryParameters>? configure = null,
        CancellationToken cancellationToken = default) =>
        IterateAsync<PartsGetResponse_data>(async (cursor, ct) =>
        {
            var page = await Api.V1.Parts.GetAsPartsGetResponseAsync(config =>
            {
                configure?.Invoke(config.QueryParameters);
                if (cursor is not null)
                    config.QueryParameters.Cursor = cursor;
            }, ct).ConfigureAwait(false)
                ?? throw new InvalidDataException("Parts list returned an empty response.");
            return new CursorPage<PartsGetResponse_data>(page.Data ?? [], page.NextCursor, page.HasMore);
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
            if (page.HasMore == false || string.IsNullOrEmpty(page.NextCursor))
                yield break;
            if (page.NextCursor == cursor)
                throw new InvalidDataException("The API returned the same paging cursor twice.");
            cursor = page.NextCursor;
        } while (true);
    }

    public Task<VersionedPart<Part>> GetPartAsync(Guid id, CancellationToken cancellationToken = default) =>
        WithVersionAsync(headers => Api.V1.Parts[id].GetAsPartsGetResponseAsync(
            config => config.Options.Add(headers), cancellationToken), _ => id);

    public Task<VersionedPart<PartsPatchResponse>> UpdatePartAsync(VersionedPart version, PartsPatchRequestBody body,
        CancellationToken cancellationToken = default) =>
        WithVersionAsync(headers => Api.V1.Parts[version.Id].PatchAsPartsPatchResponseAsync(body, config =>
        {
            config.Options.Add(headers);
            config.Headers.Add("If-Match", version.ETag);
        }, cancellationToken), _ => version.Id);

    public Task<VersionedPart<ByExternalIdPutResponse>> UpsertPartAsync(string externalId, ByExternalIdPutRequestBody body,
        VersionedPart? version = null, CancellationToken cancellationToken = default)
    {
        ArgumentException.ThrowIfNullOrEmpty(externalId);
        return WithVersionAsync(headers => Api.V1.Parts.ByExternalId.PutAsByExternalIdPutResponseAsync(body, config =>
        {
            config.Options.Add(headers);
            config.QueryParameters.ExternalId = externalId;
            if (version is not null)
                config.Headers.Add("If-Match", version.ETag);
        }, cancellationToken), part => part.Id);
    }

    private static async Task<VersionedPart<T>> WithVersionAsync<T>(
        Func<HeadersInspectionHandlerOption, Task<T?>> send, Func<T, Guid?> getId) where T : class
    {
        var headers = new HeadersInspectionHandlerOption { InspectResponseHeaders = true };
        var part = await send(headers).ConfigureAwait(false);
        if (part is null || getId(part) is not { } id)
            throw new InvalidDataException("Part response did not contain a part ID.");
        if (!headers.ResponseHeaders.TryGetValue("ETag", out var values) ||
            values.SingleOrDefault() is not { } etag ||
            !EntityTagHeaderValue.TryParse(etag, out var parsed) || parsed.IsWeak || parsed.Tag == "*")
            throw new InvalidDataException("Part response did not return a strong ETag.");
        return new VersionedPart<T>(id, part, etag);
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
