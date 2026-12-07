using System.Collections.Concurrent;
using System.IdentityModel.Tokens.Jwt;
using System.Net;
using System.Net.Http.Json;
using System.Security.Claims;
using System.Security.Cryptography;
using System.Text.Json;
using CloudStorageSystem;
using Microsoft.IdentityModel.Tokens;
using Xunit;

namespace CloudStorageSystem.Tests;

internal sealed class MockCloud : HttpMessageHandler, IHttpClientFactory
{
    internal const string Origin = "https://mock-supabase.invalid";
    internal const string Key = "sb_publishable_test_fixture";
    internal static readonly Guid Ordinary = Guid.Parse("11111111-2222-4333-8444-555555555555");
    internal static readonly Guid Admin = Guid.Parse("aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee");
    private readonly RSA _signer = RSA.Create(2048);
    private readonly DateTimeOffset _created = DateTimeOffset.UtcNow;
    internal readonly ConcurrentDictionary<(string Bucket, string Key), byte[]> Objects = new();
    internal readonly ConcurrentBag<string> Deleted = new();
    internal readonly ConcurrentBag<string> TokensUsedForData = new();
    internal int Refreshes;
    internal int VerificationAttempts;
    internal string? ConfirmationEmail;
    internal bool WrongVisibility;
    internal bool BucketMetadataUnavailable;
    internal bool UploadDenied;

    public HttpClient CreateClient(string name) => new(this, false);

    internal string Token(Guid id, string? issuer = null, string audience = "authenticated", bool expired = false, bool wrongKey = false)
    {
        using var alternate = wrongKey ? RSA.Create(2048) : null;
        var key = new RsaSecurityKey(alternate ?? _signer) { KeyId = "test-key" };
        var token = new JwtSecurityToken(issuer ?? Origin + "/auth/v1", audience,
            [new Claim("sub", id.ToString("D")), new Claim("role", "authenticated")],
            DateTime.UtcNow.AddMinutes(-15), DateTime.UtcNow.AddMinutes(expired ? -4 : 5),
            new SigningCredentials(key, SecurityAlgorithms.RsaSha256));
        return new JwtSecurityTokenHandler().WriteToken(token);
    }

    protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken ct)
    {
        Assert.Equal("mock-supabase.invalid", request.RequestUri!.Host);
        var path = Uri.UnescapeDataString(request.RequestUri.AbsolutePath);
        var authorization = request.Headers.Authorization?.Parameter;
        if (path.StartsWith("/storage/v1/object/sign/") && request.Method == HttpMethod.Get)
        {
            var asset = path["/storage/v1/object/sign/".Length..].Split('/', 2);
            if (request.RequestUri.Query.Contains("token=test.signed.token", StringComparison.Ordinal) &&
                Objects.TryGetValue((asset[0], asset[1]), out var objectBytes))
                return new HttpResponseMessage(HttpStatusCode.OK) { Content = new ByteArrayContent(objectBytes) };
            return Status(HttpStatusCode.Forbidden);
        }
        Assert.Equal(Key, Assert.Single(request.Headers.GetValues("apikey")));
        if (path.EndsWith("/.well-known/jwks.json", StringComparison.Ordinal))
        {
            var publicKey = _signer.ExportParameters(false);
            return Body(new { keys = new[] { new { kty = "RSA", kid = "test-key", use = "sig", alg = "RS256",
                n = Base64UrlEncoder.Encode(publicKey.Modulus), e = Base64UrlEncoder.Encode(publicKey.Exponent) } } });
        }
        if (path.EndsWith("/resend", StringComparison.Ordinal))
        {
            Assert.Null(authorization);
            using var payload = JsonDocument.Parse(await request.Content!.ReadAsStringAsync(ct));
            Assert.Equal("signup", payload.RootElement.GetProperty("type").GetString());
            ConfirmationEmail = payload.RootElement.GetProperty("email").GetString();
            return Body(new { });
        }
        if (path.EndsWith("/verify", StringComparison.Ordinal))
        {
            Interlocked.Increment(ref VerificationAttempts);
            using var payload = JsonDocument.Parse(await request.Content!.ReadAsStringAsync(ct));
            Assert.Equal("email", payload.RootElement.GetProperty("type").GetString());
            if (payload.RootElement.GetProperty("token_hash").GetString() != "fixture_confirmation_valid")
                return Status(HttpStatusCode.BadRequest);
            return Body(new
            {
                access_token = Token(Ordinary), refresh_token = "mock-refresh-confirmed", expires_in = 3600,
                user = Account(Ordinary)
            });
        }
        if (path.EndsWith("/token", StringComparison.Ordinal))
        {
            using var data = JsonDocument.Parse(await request.Content!.ReadAsStringAsync(ct));
            var refreshing = request.RequestUri.Query.Contains("refresh_token", StringComparison.Ordinal);
            if (refreshing) Interlocked.Increment(ref Refreshes);
            var account = data.RootElement.TryGetProperty("email", out var email) ? email.GetString() : null;
            var id = account == "admin@example.test" ? Admin : Ordinary;
            return Body(new
            {
                access_token = Token(id), refresh_token = $"mock-refresh-{id}", expires_in = account == "refresh@example.test" ? 30 : 3600,
                user = Account(id)
            });
        }
        if (path.EndsWith("/logout", StringComparison.Ordinal)) return new(HttpStatusCode.NoContent);
        if (path.EndsWith("/user", StringComparison.Ordinal) && authorization is not null)
            return Body(Account(UserFrom(authorization)));
        if (authorization is null) return Status(HttpStatusCode.Unauthorized);
        var user = UserFrom(authorization);
        if (path.StartsWith("/storage/v1/bucket/", StringComparison.Ordinal))
        {
            if (BucketMetadataUnavailable) return Status(HttpStatusCode.NotFound);
            var name = path.Split('/').Last();
            return Body(new { name, @public = WrongVisibility || name == "public-files" });
        }
        var parts = path["/storage/v1/object/".Length..].Split('/');
        TokensUsedForData.Add(authorization);
        if (parts[0] == "list")
        {
            using var input = JsonDocument.Parse(await request.Content!.ReadAsStringAsync(ct));
            var prefix = input.RootElement.GetProperty("prefix").GetString() + "/";
            var search = input.RootElement.TryGetProperty("search", out var term) ? term.GetString()! : "";
            var offset = input.RootElement.GetProperty("offset").GetInt32();
            var limit = input.RootElement.GetProperty("limit").GetInt32();
            var matched = Objects.Where(item => item.Key.Bucket == parts[1] && item.Key.Key.StartsWith(prefix) &&
                    item.Key.Key.StartsWith($"{user:D}/"))
                .Select(item => (item.Key.Key[prefix.Length..], item.Value)).
                Where(item => item.Item1.Contains(search, StringComparison.OrdinalIgnoreCase))
                .OrderBy(item => item.Item1).Skip(offset).Take(limit)
                .Select(item => new { name = item.Item1, id = "fixture", created_at = _created, metadata = new { size = item.Value.Length } });
            return Body(matched.ToArray());
        }
        if (request.Method == HttpMethod.Delete)
        {
            using var input = JsonDocument.Parse(await request.Content!.ReadAsStringAsync(ct));
            var keys = input.RootElement.GetProperty("prefixes").EnumerateArray().Select(item => item.GetString()!);
            var removed = keys.Where(key => key.StartsWith($"{user:D}/") && Objects.TryRemove((parts[0], key), out _)).ToArray();
            foreach (var key in removed) Deleted.Add(key);
            return Body(removed.Select(name => new { name }).ToArray());
        }
        var isRead = parts[0] is "authenticated" or "sign";
        var keyName = string.Join('/', parts.Skip(isRead ? 2 : 1));
        var bucket = parts[isRead ? 1 : 0];
        if (!keyName.StartsWith($"{user:D}/")) return Status(HttpStatusCode.Forbidden);
        if (!isRead && request.Method == HttpMethod.Post)
        {
            if (UploadDenied) return Status(HttpStatusCode.Forbidden);
            Assert.Equal("false", Assert.Single(request.Headers.GetValues("x-upsert")));
            var data = await request.Content!.ReadAsByteArrayAsync(ct);
            return Objects.TryAdd((bucket, keyName), data) ? Body(new { Key = keyName }) : Status(HttpStatusCode.Conflict);
        }
        if (!Objects.TryGetValue((bucket, keyName), out var bytes)) return Status(HttpStatusCode.NotFound);
        return parts[0] == "sign" ? Body(new { signedURL = $"/object/sign/{bucket}/{keyName}?token=test.signed.token" })
            : new HttpResponseMessage(HttpStatusCode.OK) { Content = new ByteArrayContent(bytes) };
    }

    private static Guid UserFrom(string token) => Guid.Parse(new JwtSecurityTokenHandler().ReadJwtToken(token).Subject);
    private static object Account(Guid id) => new { id, email = id == Admin ? "admin@example.test" : "user@example.test",
        email_confirmed_at = DateTimeOffset.UtcNow, app_metadata = new { role = id == Admin ? "administrator" : "user" },
        user_metadata = new { display_name = id == Admin ? "Admin Fixture" : "Ordinary Fixture", role = "administrator" }, is_anonymous = false };

    private static HttpResponseMessage Body(object data) => new(HttpStatusCode.OK) { Content = JsonContent.Create(data) };
    private static HttpResponseMessage Status(HttpStatusCode code) => new(code);
    protected override void Dispose(bool disposing) { if (disposing) _signer.Dispose(); base.Dispose(disposing); }
}
