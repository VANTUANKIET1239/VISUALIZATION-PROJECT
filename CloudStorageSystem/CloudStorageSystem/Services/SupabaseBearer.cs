using System.IdentityModel.Tokens.Jwt;
using System.Security.Claims;
using System.Text.Encodings.Web;
using Microsoft.AspNetCore.Authentication;
using Microsoft.Extensions.Options;
using Microsoft.IdentityModel.Tokens;

namespace CloudStorageSystem;

public sealed class SupabaseTokenVerifier(SupabaseClient http, SupabaseAuthService auth)
{
    private readonly SemaphoreSlim _gate = new(1, 1);
    private SecurityKey[] _keys = [];
    private DateTimeOffset _loaded;

    public async Task<Guid> VerifyAsync(string token, CancellationToken ct)
    {
        var settings = http.Settings;
        var handler = new JwtSecurityTokenHandler { MapInboundClaims = false, MaximumTokenSizeInBytes = 16384 };
        if (!settings.IsConfigured || !handler.CanReadToken(token))
            throw new AppException(401, "A valid Supabase access token is required.");
        var jwt = handler.ReadJwtToken(token);
        if (settings.JwtVerification == "AuthServer")
        {
            var user = await auth.GetUserAsync(token, ct);
            if (user.IsAnonymous || user.Id == Guid.Empty || jwt.Subject != user.Id.ToString("D") ||
                jwt.Issuer != settings.Issuer || !jwt.Audiences.Contains(settings.Audience) ||
                jwt.Payload.Expiration is null || jwt.ValidTo <= DateTime.UtcNow || jwt.ValidFrom > DateTime.UtcNow)
                throw new AppException(401, "The token is outside the accepted project or lifetime.");
        }
        else
        {
            var keys = await GetKeysAsync(jwt.Header.Kid, ct);
            handler.ValidateToken(token, new TokenValidationParameters
            {
                ValidIssuer = settings.Issuer,
                ValidAudience = settings.Audience,
                ValidAlgorithms = [SecurityAlgorithms.EcdsaSha256, SecurityAlgorithms.RsaSha256],
                ValidateIssuerSigningKey = true,
                ValidateLifetime = true,
                RequireExpirationTime = true,
                RequireSignedTokens = true,
                ClockSkew = TimeSpan.FromSeconds(10),
                IssuerSigningKeys = keys
            }, out _);
        }
        if (!Guid.TryParseExact(jwt.Subject, "D", out var id) || id == Guid.Empty ||
            !jwt.Claims.Any(claim => claim is { Type: "role", Value: "authenticated" }) ||
            jwt.Claims.Any(claim => claim.Type == "is_anonymous" && claim.Value.Equals("true", StringComparison.OrdinalIgnoreCase)))
            throw new AppException(401, "The token does not identify a signed-in Supabase user.");
        return id;
    }

    private async Task<SecurityKey[]> GetKeysAsync(string? keyId, CancellationToken ct)
    {
        if (string.IsNullOrEmpty(keyId)) throw new AppException(401, "The token has no signing key identifier.");
        await _gate.WaitAsync(ct);
        try
        {
            var age = DateTimeOffset.UtcNow - _loaded;
            if (age >= TimeSpan.FromMinutes(5) || age >= TimeSpan.FromSeconds(30) && !_keys.Any(key => key.KeyId == keyId))
            {
                using var response = await http.SendAsync(HttpMethod.Get, "/auth/v1/.well-known/jwks.json", null, ct, operation: "jwks");
                await SupabaseClient.EnsureAsync(response, ct);
                var set = new JsonWebKeySet(await response.Content.ReadAsStringAsync(ct));
                _keys = set.GetSigningKeys().Where(key => key.KeyId is not null).ToArray();
                _loaded = DateTimeOffset.UtcNow;
            }
            return _keys.Where(key => key.KeyId == keyId).ToArray();
        }
        finally { _gate.Release(); }
    }
}

public sealed class SupabaseBearer(IOptionsMonitor<AuthenticationSchemeOptions> options, ILoggerFactory logger,
    UrlEncoder encoder, SupabaseTokenVerifier verifier) : AuthenticationHandler<AuthenticationSchemeOptions>(options, logger, encoder)
{
    public const string SchemeName = "SupabaseBearer";
    public static readonly object IdentityKey = new();

    protected override async Task<AuthenticateResult> HandleAuthenticateAsync()
    {
        var header = Request.Headers.Authorization.ToString();
        if (!header.StartsWith("Bearer ", StringComparison.OrdinalIgnoreCase)) return AuthenticateResult.NoResult();
        var token = header[7..].Trim();
        try
        {
            using var deadline = CancellationTokenSource.CreateLinkedTokenSource(Context.RequestAborted);
            deadline.CancelAfter(TimeSpan.FromSeconds(15));
            var user = await verifier.VerifyAsync(token, deadline.Token);
            Context.Items[IdentityKey] = new StorageIdentity(user, token);
            var identity = new ClaimsIdentity([new Claim(ClaimTypes.NameIdentifier, user.ToString("D"))], SchemeName);
            return AuthenticateResult.Success(new AuthenticationTicket(new ClaimsPrincipal(identity), SchemeName));
        }
        catch (Exception exception) when (exception is SecurityTokenException or ArgumentException ||
            exception is AppException { Status: 400 or 401 or 403 or 404 })
        {
            return AuthenticateResult.Fail("The Supabase access token is invalid or expired.");
        }
        catch (OperationCanceledException) when (!Context.RequestAborted.IsCancellationRequested)
        {
            throw new AppException(504, "Supabase token verification timed out.");
        }
    }

    protected override Task HandleChallengeAsync(AuthenticationProperties properties)
    {
        Response.Headers.WWWAuthenticate = "Bearer";
        return Results.Problem(statusCode: 401, title: "A valid Supabase Bearer access token is required.").ExecuteAsync(Context);
    }
}
