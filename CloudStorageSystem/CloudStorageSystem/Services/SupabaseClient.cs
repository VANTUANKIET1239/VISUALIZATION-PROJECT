using System.Diagnostics;
using System.Net;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text.Json;
using Microsoft.Extensions.Options;

namespace CloudStorageSystem;

public sealed class SupabaseClient(IHttpClientFactory clients, IOptions<SupabaseOptions> settings, ILogger<SupabaseClient> logger)
{
    public SupabaseOptions Settings => settings.Value;

    public async Task<HttpResponseMessage> SendAsync(HttpMethod method, string path, string? token,
        CancellationToken cancellationToken, object? json = null, HttpContent? content = null, string? operation = null,
        bool noCache = false, bool includeApiKey = true, bool replaceFixture = false, int? cacheSeconds = null)
    {
        if (!Settings.IsConfigured)
            throw new AppException(503, "Supabase setup is required. Configure the project URL and publishable key.");
        using var request = new HttpRequestMessage(method, Settings.Origin + path);
        if (includeApiKey) request.Headers.Add("apikey", Settings.PublishableKey);
        if (token is not null) request.Headers.Authorization = new AuthenticationHeaderValue("Bearer", token);
        if (noCache) request.Headers.CacheControl = new CacheControlHeaderValue { NoCache = true, NoStore = true };
        if (cacheSeconds is int maxAge) request.Headers.CacheControl = new CacheControlHeaderValue { MaxAge = TimeSpan.FromSeconds(maxAge) };
        request.Content = content ?? (json is null ? null : JsonContent.Create(json));
        if (content is not null) request.Headers.Add("x-upsert", replaceFixture ? "true" : "false");
        using var client = clients.CreateClient("Supabase");
        var started = Stopwatch.GetTimestamp();
        try
        {
            var response = await client.SendAsync(request, HttpCompletionOption.ResponseHeadersRead, cancellationToken);
            logger.LogInformation("Supabase {Operation} responded {Status} in {ElapsedMs:F1} ms",
                operation ?? "request", (int)response.StatusCode, Stopwatch.GetElapsedTime(started).TotalMilliseconds);
            return response;
        }
        catch (HttpRequestException)
        {
            throw new AppException(502, "Supabase could not be reached.");
        }
        catch (OperationCanceledException) when (!cancellationToken.IsCancellationRequested)
        {
            throw new AppException(504, "Supabase did not respond in time.");
        }
    }

    public static async Task<T> ReadAsync<T>(HttpResponseMessage response, CancellationToken cancellationToken)
    {
        try
        {
            return await response.Content.ReadFromJsonAsync<T>(cancellationToken)
                ?? throw new AppException(502, "Supabase returned an empty response.");
        }
        catch (JsonException) { throw new AppException(502, "Supabase returned an unexpected response."); }
    }

    public static async Task EnsureAsync(HttpResponseMessage response, CancellationToken cancellationToken)
    {
        if (response.IsSuccessStatusCode) return;
        var upstream = (int)response.StatusCode;
        var code = "";
        try
        {
            const int maxErrorBytes = 16384;
            if (response.Content.Headers.ContentLength is null or (> 0 and <= maxErrorBytes))
            {
                await using var content = await response.Content.ReadAsStreamAsync(cancellationToken);
                var bytes = new byte[maxErrorBytes + 1];
                var length = await content.ReadAtLeastAsync(bytes, bytes.Length, false, cancellationToken);
                if (length is > 0 and <= maxErrorBytes)
                {
                    using var json = JsonDocument.Parse(bytes.AsMemory(0, length));
                    var body = json.RootElement;
                    if (body.ValueKind == JsonValueKind.Object)
                        foreach (var property in new[] { "code", "statusCode", "error" })
                            if (body.TryGetProperty(property, out var value) && value.ValueKind == JsonValueKind.String &&
                                !string.IsNullOrEmpty(value.GetString())) { code = value.GetString()!; break; }
                }
            }
        }
        catch (JsonException) { }
        throw (code, upstream) switch
        {
            ("NoSuchKey" or "NoSuchBucket" or "404", _) or (_, 404) => new AppException(404, "The requested resource is unavailable.", upstream),
            ("AccessDenied" or "Unauthorized" or "403", _) or (_, 403) => new AppException(403, "Supabase denied access.", upstream),
            ("InvalidJWT" or "bad_jwt" or "session_not_found" or "refresh_token_not_found" or "401", _) or (_, 401) =>
                new AppException(401, "The Supabase session has expired or is invalid.", upstream),
            ("Duplicate" or "KeyAlreadyExists" or "409", _) or (_, 409) => new AppException(409, "An object already exists at this key.", upstream),
            ("EntityTooLarge" or "413", _) or (_, 413) => new AppException(413, "The object exceeds the bucket limit.", upstream),
            ("InvalidMimeType" or "invalid_mime_type" or "415", _) or (_, 415) =>
                new AppException(415, "The bucket does not allow this file's content type.", upstream),
            ("StorageQuotaExceeded" or "QuotaExceeded", _) or (_, 507) => new AppException(507, "The storage quota has been reached.", upstream),
            (_, 429) => new AppException(429, "Supabase is rate limiting requests. Try again later.", upstream),
            (_, 400 or 422) => new AppException(400, "Supabase rejected the request. Check the submitted details or project configuration.", upstream),
            _ => new AppException(502, "Supabase could not complete the operation.", upstream)
        };
    }
}
