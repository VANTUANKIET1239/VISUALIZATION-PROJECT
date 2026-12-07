using System.ComponentModel.DataAnnotations;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.RateLimiting;
using Microsoft.Extensions.Options;

namespace CloudStorageSystem;

public sealed class AccountInput
{
    [Required, EmailAddress, StringLength(254)] public string Email { get; init; } = "";
    [Required, StringLength(128)] public string Password { get; init; } = "";
    public string? ReturnUrl { get; init; }
}

public sealed class ProfileInput
{
    [Required, StringLength(80)] public string DisplayName { get; init; } = "";
}

public sealed class AccountController(SupabaseAuthService auth, BrowserSessions sessions,
    IOptions<SupabaseOptions> settings) : Controller
{
    [HttpGet]
    public IActionResult Login(string? returnUrl) => AccountForm("Login", new AccountInput { ReturnUrl = returnUrl });

    [HttpPost, EnableRateLimiting("sensitive")]
    public async Task<IActionResult> Login(AccountInput input, CancellationToken ct)
    {
        if (!ModelState.IsValid) return AccountForm("Login", input);
        try
        {
            await SignInBrowserAsync(await auth.LoginAsync(input.Email.Trim(), input.Password, ct), BrowserSessions.Interactive);
            return Url.IsLocalUrl(input.ReturnUrl) ? LocalRedirect(input.ReturnUrl) : RedirectToAction("Index", "Home");
        }
        catch (AppException error)
        {
            ModelState.AddModelError("", error.Status is 400 or 401 or 403
                ? "Sign-in failed. Check your credentials and email confirmation." : error.Message);
            return AccountForm("Login", input);
        }
    }

    [HttpGet]
    public IActionResult Register() => AccountForm("Register", new AccountInput());

    [HttpPost, EnableRateLimiting("sensitive")]
    public async Task<IActionResult> Register(AccountInput input, CancellationToken ct)
    {
        if (input.Password.Length < 8) ModelState.AddModelError(nameof(input.Password), "Use at least eight characters.");
        if (!ModelState.IsValid) return AccountForm("Register", input);
        try
        {
            var session = await auth.RegisterAsync(input.Email.Trim(), input.Password, ct);
            if (session is null)
            {
                TempData["Notice"] = "If confirmation is required, check your email before signing in.";
                return RedirectToAction(nameof(Login));
            }
            await SignInBrowserAsync(session, BrowserSessions.Interactive);
            return RedirectToAction("Index", "Home");
        }
        catch (AppException error)
        {
            ModelState.AddModelError("", error.Message);
            return AccountForm("Register", input);
        }
    }

    [HttpGet]
    public IActionResult ForgotPassword() => AccountForm("ForgotPassword", new AccountInput());

    [HttpGet]
    public IActionResult ResendConfirmation() => AccountForm(nameof(ResendConfirmation), new AccountInput());

    [HttpPost, EnableRateLimiting("sensitive")]
    public async Task<IActionResult> ResendConfirmation([Required, EmailAddress, StringLength(254)] string email, CancellationToken ct)
    {
        if (!ModelState.IsValid) return AccountForm(nameof(ResendConfirmation), new AccountInput { Email = email });
        try { await auth.ResendConfirmationAsync(email.Trim(), ct); }
        catch (AppException error) when (error.Status is 400 or 401 or 403 or 404 or 422 or 429) { }
        catch (AppException error)
        {
            ModelState.AddModelError("", error.Message);
            return AccountForm(nameof(ResendConfirmation), new AccountInput { Email = email });
        }
        TempData["Notice"] = "If this address still needs confirmation, a new email will arrive shortly. Open the latest link.";
        return RedirectToAction(nameof(Login));
    }

    [HttpPost, EnableRateLimiting("sensitive")]
    public async Task<IActionResult> ForgotPassword([Required, EmailAddress, StringLength(254)] string email, CancellationToken ct)
    {
        if (!ModelState.IsValid) return AccountForm("ForgotPassword", new AccountInput { Email = email });
        try { await auth.RecoverAsync(email.Trim(), ct); }
        catch (AppException error) when (error.Status is 400 or 404 or 429) { }
        catch (AppException error)
        {
            ModelState.AddModelError("", error.Message);
            return AccountForm("ForgotPassword", new AccountInput { Email = email });
        }
        TempData["Notice"] = "If the account can receive a reset email, a recovery link will arrive shortly.";
        return RedirectToAction(nameof(Login));
    }

    [HttpGet]
    public IActionResult Verify(string? token_hash, string? type)
    {
        if (!ValidVerification(token_hash, type)) return VerificationUnavailable(type);
        return View(new VerificationInput(type!)); // The browser copies the hash from the email link only when submitting.
    }

    [HttpPost, EnableRateLimiting("sensitive")]
    public async Task<IActionResult> Verify(string token_hash, string type, CancellationToken ct)
    {
        if (!ValidVerification(token_hash, type)) return VerificationUnavailable(type);
        AuthSession session;
        try { session = await auth.VerifyAsync(token_hash, type, ct); }
        catch (AppException error) when (error.Status is 400 or 401 or 403 or 404)
        {
            return VerificationUnavailable(type);
        }
        if (type == "recovery")
        {
            await SignInBrowserAsync(session, BrowserSessions.Recovery);
            return RedirectToAction(nameof(ResetPassword));
        }
        await SignInBrowserAsync(session, BrowserSessions.Interactive);
        TempData["Notice"] = "Your email address is confirmed.";
        return RedirectToAction("Index", "Home");
    }

    [HttpGet, Authorize(Policy = BrowserSessions.RecoveryPolicy)]
    public IActionResult ResetPassword() => View();

    [HttpPost, Authorize(Policy = BrowserSessions.RecoveryPolicy), EnableRateLimiting("sensitive")]
    public async Task<IActionResult> ResetPassword([Required, StringLength(128, MinimumLength = 8)] string password, CancellationToken ct)
    {
        if (!ModelState.IsValid) return View();
        var session = StorageIdentity.BrowserSession(HttpContext);
        await auth.ChangePasswordAsync(session.AccessToken, password, ct);
        await EndSessionAsync(session, ct);
        TempData["Notice"] = "Password updated. Sign in with your new password.";
        return RedirectToAction(nameof(Login));
    }

    [HttpGet, Authorize]
    public async Task<IActionResult> Profile(CancellationToken ct) =>
        View(await auth.GetUserAsync(StorageIdentity.BrowserSession(HttpContext).AccessToken, ct));

    [HttpPost, Authorize, EnableRateLimiting("sensitive")]
    public async Task<IActionResult> Profile(ProfileInput input, CancellationToken ct)
    {
        var token = StorageIdentity.BrowserSession(HttpContext).AccessToken;
        if (!ModelState.IsValid) return View(await auth.GetUserAsync(token, ct));
        await auth.ChangeProfileAsync(token, input.DisplayName.Trim(), ct);
        TempData["Notice"] = "Profile updated.";
        return RedirectToAction(nameof(Profile));
    }

    [HttpPost, Authorize]
    public async Task<IActionResult> Logout(CancellationToken ct)
    {
        await EndSessionAsync(StorageIdentity.BrowserSession(HttpContext), ct);
        return RedirectToAction(nameof(Login));
    }

    [HttpGet]
    public IActionResult Denied()
    {
        Response.StatusCode = 403;
        return View("Error", "This page requires an authorized session.");
    }

    private IActionResult AccountForm(string action, AccountInput input)
    {
        ViewData["Configured"] = settings.Value.IsConfigured;
        ViewData["Action"] = action;
        return View("Form", input);
    }

    private IActionResult VerificationUnavailable(string? type)
    {
        Response.StatusCode = 400;
        return View("VerifyUnavailable", type == "recovery");
    }

    private static bool ValidVerification(string? hash, string? type) =>
        type is "email" or "signup" or "recovery" && hash is { Length: >= 20 and <= 256 } &&
        hash.All(character => char.IsAsciiLetterOrDigit(character) || character is '_' or '-');

    private async Task SignInBrowserAsync(AuthSession session, string mode)
    {
        sessions.Remove(User.FindFirst(BrowserSessions.SessionClaim)?.Value);
        var (id, expires) = sessions.Create(session, mode);
        await HttpContext.SignInAsync(BrowserSessions.Scheme,
            BrowserSessions.Principal(id, session.User.Id, mode, session.User.IsAdministrator),
            new AuthenticationProperties { ExpiresUtc = expires, IsPersistent = false });
    }

    private async Task EndSessionAsync(AuthSession session, CancellationToken ct)
    {
        sessions.Remove(User.FindFirst(BrowserSessions.SessionClaim)?.Value);
        await HttpContext.SignOutAsync(BrowserSessions.Scheme);
        try { await auth.LogoutAsync(session.AccessToken, ct); }
        catch (AppException error) when (error.Status is 400 or 401 or 403) { }
        catch (AppException) { TempData["Warning"] = "You’re signed out here. Supabase could not confirm remote session revocation."; }
    }
}

public sealed record VerificationInput(string Type);
