using System.Security.Claims;
using System.Security.Cryptography;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.Extensions.Caching.Memory;

namespace CloudStorageSystem;

public sealed class BrowserSessions
{
    public const string Scheme = CookieAuthenticationDefaults.AuthenticationScheme;
    public const string SessionClaim = "browser_session";
    public const string ModeClaim = "session_mode";
    public const string AdminPolicy = "Administrator";
    public const string RecoveryPolicy = "Recovery";
    public const string Interactive = "interactive";
    public const string Recovery = "recovery";
    public static readonly TimeSpan Lifetime = TimeSpan.FromHours(12);
    private readonly MemoryCache _sessions = new(new MemoryCacheOptions { SizeLimit = 5000 });

    public sealed class Entry(AuthSession session, string mode)
    {
        public AuthSession Session { get; set; } = session;
        public string Mode { get; } = mode;
        public SemaphoreSlim Gate { get; } = new(1, 1);
    }

    public (string Id, DateTimeOffset Expires) Create(AuthSession session, string mode)
    {
        var id = Convert.ToHexString(RandomNumberGenerator.GetBytes(32));
        var expires = DateTimeOffset.UtcNow.Add(mode == Recovery ? TimeSpan.FromMinutes(10) : Lifetime);
        _sessions.Set(id, new Entry(session, mode), new MemoryCacheEntryOptions { AbsoluteExpiration = expires, Size = 1 });
        if (Get(id) is null) throw new AppException(503, "Session capacity is temporarily full.");
        return (id, expires);
    }

    public Entry? Get(string? id) => id is null ? null : _sessions.Get<Entry>(id);
    public void Remove(string? id) { if (id is not null) _sessions.Remove(id); }

    public static ClaimsPrincipal Principal(string id, Guid user, string mode, bool administrator)
    {
        var claims = new List<Claim>
        {
            new(ClaimTypes.NameIdentifier, user.ToString("D")), new(SessionClaim, id), new(ModeClaim, mode),
            new(ClaimTypes.Role, "User")
        };
        if (mode == Interactive && administrator) claims.Add(new Claim(ClaimTypes.Role, AdminPolicy));
        return new ClaimsPrincipal(new ClaimsIdentity(claims, Scheme));
    }
}

public sealed class BrowserCookieEvents(BrowserSessions sessions, SupabaseAuthService auth) : CookieAuthenticationEvents
{
    public static readonly object CurrentSessionKey = new();

    public override async Task ValidatePrincipal(CookieValidatePrincipalContext context)
    {
        var id = context.Principal?.FindFirstValue(BrowserSessions.SessionClaim);
        var entry = sessions.Get(id);
        if (entry is null)
        {
            context.RejectPrincipal();
            await context.HttpContext.SignOutAsync(BrowserSessions.Scheme);
            return;
        }
        var ct = context.HttpContext.RequestAborted;
        await entry.Gate.WaitAsync(ct);
        try
        {
            if (sessions.Get(id) != entry)
            {
                context.RejectPrincipal();
                return;
            }
            if (entry.Session.ExpiresAt <= DateTimeOffset.UtcNow.AddMinutes(1))
            {
                using var deadline = CancellationTokenSource.CreateLinkedTokenSource(ct);
                deadline.CancelAfter(TimeSpan.FromSeconds(15));
                var refreshed = await auth.RefreshAsync(entry.Session.RefreshToken, deadline.Token);
                if (refreshed.User.Id != entry.Session.User.Id)
                    throw new AppException(401, "Please sign in again.");
                entry.Session = refreshed;
            }
            context.HttpContext.Items[CurrentSessionKey] = entry.Session;
            context.ReplacePrincipal(BrowserSessions.Principal(id!, entry.Session.User.Id, entry.Mode, entry.Session.User.IsAdministrator));
        }
        catch (AppException exception) when (exception.Status is 400 or 401 or 403)
        {
            sessions.Remove(id);
            context.RejectPrincipal();
            await context.HttpContext.SignOutAsync(BrowserSessions.Scheme);
        }
        catch (OperationCanceledException) when (!ct.IsCancellationRequested)
        {
            throw new AppException(504, "Session renewal timed out. Try again shortly.");
        }
        finally { entry.Gate.Release(); }
    }
}

public sealed record StorageIdentity(Guid UserId, string Token)
{
    public static StorageIdentity From(AuthSession session) => new(session.User.Id, session.AccessToken);
    public static AuthSession BrowserSession(HttpContext context) =>
        context.Items[BrowserCookieEvents.CurrentSessionKey] as AuthSession
        ?? throw new AppException(401, "Please sign in again.");
    public static StorageIdentity FromBrowser(HttpContext context) => From(BrowserSession(context));
}
