using System.Net;
using System.Text.Json;

namespace Plasma.Sdk.Helpers;

public sealed record PlasmaViolation(string Path, string Code, string Message);
public sealed record PlasmaComponentPosition(int Position, Guid ComponentPartId, string Reason);

public sealed class PlasmaApiException : Exception
{
    public int Status { get; }
    public string? Code { get; }
    public string? RequestId { get; }
    public IReadOnlyList<PlasmaViolation> Violations { get; }
    public IReadOnlyList<PlasmaComponentPosition> Positions { get; }

    internal PlasmaApiException(HttpStatusCode status, string? code, string? requestId,
        string message, IReadOnlyList<PlasmaViolation>? violations = null,
        IReadOnlyList<PlasmaComponentPosition>? positions = null) : base(message)
    {
        Status = (int)status;
        Code = code;
        RequestId = requestId;
        Violations = violations ?? [];
        Positions = positions ?? [];
    }

    internal static async Task<PlasmaApiException> ReadAsync(HttpResponseMessage response,
        CancellationToken cancellationToken, bool isOAuthResponse = false)
    {
        var requestId = response.Headers.TryGetValues("X-Request-Id", out var values)
            ? values.FirstOrDefault() : null;
        var message = $"HTTP {(int)response.StatusCode}";
        try
        {
            await using var stream = await response.Content.ReadAsStreamAsync(cancellationToken).ConfigureAwait(false);
            using var document = await JsonDocument.ParseAsync(stream, cancellationToken: cancellationToken).ConfigureAwait(false);
            var body = document.RootElement;
            var error = body.String("error");
            var code = body.NonEmptyString("code");
            var violations = body.Array("violations").Select(ParseViolation).OfType<PlasmaViolation>();
            var positions = body.Array("positions").Select(ParsePosition).OfType<PlasmaComponentPosition>();
            return new PlasmaApiException(response.StatusCode, code ?? (isOAuthResponse ? error : null),
                body.NonEmptyString("request_id") ?? requestId,
                body.String("error_description") ?? error ?? message, Array.AsReadOnly(violations.ToArray()),
                Array.AsReadOnly(positions.ToArray()));
        }
        catch (JsonException)
        {
            return new PlasmaApiException(response.StatusCode, null, requestId, message);
        }
    }

    private static PlasmaViolation? ParseViolation(JsonElement item) =>
        item.String("path") is { } path && item.String("code") is { } code &&
        item.String("message") is { } message ? new PlasmaViolation(path, code, message) : null;

    private static PlasmaComponentPosition? ParsePosition(JsonElement item) =>
        item.Integer("position") is > 0 and var position &&
        Guid.TryParse(item.String("component_part_id"), out var partId) &&
        item.String("reason") is { } reason ? new PlasmaComponentPosition(position, partId, reason) : null;
}

internal static class JsonFields
{
    internal static IEnumerable<JsonElement> Array(this JsonElement body, string name) =>
        body.ValueKind == JsonValueKind.Object && body.TryGetProperty(name, out var value) &&
        value.ValueKind == JsonValueKind.Array ? value.EnumerateArray() : [];

    internal static string? String(this JsonElement body, string name) =>
        body.ValueKind == JsonValueKind.Object && body.TryGetProperty(name, out var value) &&
        value.ValueKind == JsonValueKind.String ? value.GetString() : null;

    internal static string? NonEmptyString(this JsonElement body, string name) =>
        body.String(name) is { Length: > 0 } value ? value : null;

    internal static int? Integer(this JsonElement body, string name) =>
        body.ValueKind == JsonValueKind.Object && body.TryGetProperty(name, out var value) &&
        value.ValueKind == JsonValueKind.Number && value.TryGetInt32(out var number) ? number : null;

    internal static string RequiredString(this JsonElement body, string name) =>
        body.String(name) is { Length: > 0 } value ? value : throw new InvalidDataException($"Missing OAuth field {name}.");

    internal static int PositiveSeconds(this JsonElement body, string name, int? fallback = null) =>
        (body.Integer(name) ?? fallback) is > 0 and var seconds
            ? seconds : throw new InvalidDataException($"Invalid OAuth field {name}.");
}
