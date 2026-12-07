using Microsoft.AspNetCore.Mvc;
using Microsoft.Extensions.Options;

namespace CloudStorageSystem;

public sealed class HomeController(IStorageService storage, IOptions<SupabaseOptions> settings, ExperimentHistory history) : Controller
{
    [HttpGet]
    public async Task<IActionResult> Index(CancellationToken ct)
    {
        var authenticated = User.HasClaim(BrowserSessions.ModeClaim, BrowserSessions.Interactive);
        var buckets = settings.Value.Buckets;
        ViewData["Configured"] = settings.Value.IsConfigured;
        if (!authenticated)
            return View(new DashboardView(buckets.Select(bucket => new BucketStatus(bucket, false, null, null,
                settings.Value.IsConfigured ? "Sign in to verify access." : "Project settings are required.")).ToArray(), [], []));
        var identity = StorageIdentity.FromBrowser(HttpContext);
        var results = await Task.WhenAll(buckets.Select(bucket => storage.InspectAsync(bucket.Name, identity, ct)));
        var reports = User.IsInRole(BrowserSessions.AdminPolicy) ? await history.ListAsync(ct) : [];
        return View(new DashboardView(results.Select(item => item.Status).ToArray(),
            results.SelectMany(item => item.Objects).ToArray(),
            reports.Where(report => report.Kind == "Performance").Take(4).Select(report => report.Summary).ToArray()));
    }
}
