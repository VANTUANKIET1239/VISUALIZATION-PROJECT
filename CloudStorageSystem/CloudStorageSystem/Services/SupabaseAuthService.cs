using System.Text.Json;
using System.Text.Json.Serialization;

namespace CloudStorageSystem;

public sealed record UserAccount(Guid Id, string? Email, bool IsAnonymous,
    DateTimeOffset? EmailConfirmedAt, JsonElement AppMetadata, JsonElement UserMetadata)
{
    public string? Name => MetadataString(UserMetadata, "display_name");
    public bool IsAdministrator => MetadataString(AppMetadata, "role") == "administrator";
    private static string? MetadataString(JsonElement metadata, string property) =>
        metadata.ValueKind == JsonValueKind.Object && metadata.TryGetProperty(property, out var value) &&
        value.ValueKind == JsonValueKind.String ? value.GetString() : null;
}

public sealed record AuthSession(string AccessToken, string RefreshToken, DateTimeOffset ExpiresAt, UserAccount User);

public sealed class SupabaseAuthService(SupabaseClient http)
{
    private static readonly JsonSerializerOptions JsonOptions = new(JsonSerializerDefaults.Web)
        { PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower };

    private sealed record TokenResponse(string? AccessToken, string? RefreshToken, int ExpiresIn, UserAccount? User);

    public Task<AuthSession> LoginAsync(string email, string password, CancellationToken ct) =>
        SessionAsync("/token?grant_type=password", new { email, password }, ct);

    public Task<AuthSession> RefreshAsync(string refreshToken, CancellationToken ct) =>
        SessionAsync("/token?grant_type=refresh_token", new { refresh_token = refreshToken }, ct);

    public Task<AuthSession> VerifyAsync(string hash, string type, CancellationToken ct) =>
        SessionAsync("/verify", new { token_hash = hash, type }, ct);

    public async Task<AuthSession?> RegisterAsync(string email, string password, CancellationToken ct)
    {
        using var response = await RequestAsync(HttpMethod.Post, "/signup", null, new { email, password }, ct);
        var data = await response.Content.ReadFromJsonAsync<TokenResponse>(JsonOptions, ct);
        return data?.AccessToken is null ? null : ToSession(data);
    }

    public async Task ResendConfirmationAsync(string email, CancellationToken ct)
    {
        using var response = await RequestAsync(HttpMethod.Post, "/resend", null, new { email, type = "signup" }, ct);
    }

    public async Task RecoverAsync(string email, CancellationToken ct)
    {
        using var response = await RequestAsync(HttpMethod.Post, "/recover", null, new { email }, ct);
    }

    public async Task LogoutAsync(string token, CancellationToken ct)
    {
        using var response = await RequestAsync(HttpMethod.Post, "/logout?scope=local", token, null, ct);
    }

    public Task<UserAccount> GetUserAsync(string token, CancellationToken ct) =>
        UserRequestAsync(HttpMethod.Get, token, null, ct);
    public Task<UserAccount> ChangePasswordAsync(string token, string password, CancellationToken ct) =>
        UserRequestAsync(HttpMethod.Put, token, new { password }, ct);
    public Task<UserAccount> ChangeProfileAsync(string token, string displayName, CancellationToken ct) =>
        UserRequestAsync(HttpMethod.Put, token, new { data = new { display_name = displayName } }, ct);

    private async Task<UserAccount> UserRequestAsync(HttpMethod method, string token, object? payload, CancellationToken ct)
    {
        using var response = await RequestAsync(method, "/user", token, payload, ct);
        return await response.Content.ReadFromJsonAsync<UserAccount>(JsonOptions, ct)
            ?? throw new AppException(502, "Supabase returned an invalid user response.");
    }

    private async Task<AuthSession> SessionAsync(string endpoint, object payload, CancellationToken ct)
    {
        using var response = await RequestAsync(HttpMethod.Post, endpoint, null, payload, ct);
        var data = await response.Content.ReadFromJsonAsync<TokenResponse>(JsonOptions, ct);
        return ToSession(data);
    }

    private static AuthSession ToSession(TokenResponse? data)
    {
        if (data is not { AccessToken.Length: > 0, RefreshToken.Length: > 0, ExpiresIn: > 0, User.Id: var id } ||
            id == Guid.Empty || data.User.IsAnonymous)
            throw new AppException(401, "Supabase did not establish a signed-in user session.");
        return new(data.AccessToken, data.RefreshToken, DateTimeOffset.UtcNow.AddSeconds(data.ExpiresIn), data.User);
    }

    private async Task<HttpResponseMessage> RequestAsync(HttpMethod method, string endpoint, string? token, object? payload, CancellationToken ct)
    {
        var response = await http.SendAsync(method, "/auth/v1" + endpoint, token, ct, json: payload, operation: "auth");
        try { await SupabaseClient.EnsureAsync(response, ct); return response; }
        catch { response.Dispose(); throw; }
    }
}
