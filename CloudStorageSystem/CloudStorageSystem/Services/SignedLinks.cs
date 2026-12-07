using System.Security.Cryptography;
using System.Text.Json;
using Microsoft.AspNetCore.DataProtection;

namespace CloudStorageSystem;

public sealed class SignedLinks(IDataProtectionProvider protection, LinkGenerator links, SupabaseClient http)
{
    private readonly ITimeLimitedDataProtector _protector = protection.CreateProtector("CloudLab.PrivateDownload.v1").ToTimeLimitedDataProtector();

    internal sealed record Grant(string Path, string Filename);

    public SignedObject Create(HttpContext context, SignedObject upstream, string key)
    {
        const string route = "/storage/v1/object/sign/";
        if (upstream.Url.GetLeftPart(UriPartial.Authority) != http.Settings.Origin || !upstream.Url.AbsolutePath.StartsWith(route, StringComparison.Ordinal))
            throw new AppException(502, "Supabase returned an invalid signed link.");
        var grant = new Grant(upstream.Url.PathAndQuery, FileRules.DisplayName(FileRules.NameFromKey(key)));
        var ticket = _protector.Protect(JsonSerializer.Serialize(grant), upstream.ExpiresAt);
        var generated = links.GetUriByName(context, "ReadShare", new { ticket }, scheme: "https")
            ?? throw new InvalidOperationException("Share route is unavailable.");
        return new(new Uri(generated), upstream.ExpiresAt);
    }

    internal async Task<(ObjectStream Content, string Filename)> OpenAsync(string? ticket, CancellationToken ct)
    {
        if (ticket is not { Length: > 0 and <= 5500 }) throw Unavailable();
        Grant grant;
        try
        {
            grant = JsonSerializer.Deserialize<Grant>(_protector.Unprotect(ticket)) ?? throw Unavailable();
        }
        catch (Exception error) when (error is CryptographicException or FormatException or JsonException) { throw Unavailable(); }
        // A unique URL on each fetch avoids reusing an edge response cached before the Supabase signature expired.
        var response = await http.SendAsync(HttpMethod.Get, grant.Path + "&cacheNonce=" + Guid.NewGuid().ToString("N"),
            null, ct, operation: "read signed share", noCache: true, includeApiKey: false);
        try
        {
            await SupabaseClient.EnsureAsync(response, ct);
            return (new ObjectStream(response, await response.Content.ReadAsStreamAsync(ct)), grant.Filename);
        }
        catch { response.Dispose(); throw; }
    }

    private static AppException Unavailable() => new(404, "This share link is invalid or has expired.");
}
