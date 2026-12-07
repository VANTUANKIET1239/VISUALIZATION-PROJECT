using System.Globalization;
using System.Security.Claims;
using System.Text;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.RateLimiting;
using Microsoft.Extensions.Options;

namespace CloudStorageSystem;

[Authorize(Policy = BrowserSessions.AdminPolicy)]
public sealed class ExperimentsController(ExperimentQueue queue, ExperimentHistory history, BenchmarkService benchmark,
    IOptions<BenchmarkOptions> limits, IOptions<SupabaseOptions> settings, IOptions<SecurityTestOptions> security,
    IOptions<StorageOptions> storage) : Controller
{
    private Guid Owner => Guid.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier)!);

    [HttpGet("/Benchmark")]
    public IActionResult Performance()
    {
        ViewData["Buckets"] = settings.Value.Buckets;
        ViewData["Limits"] = limits.Value;
        var maxSize = Math.Min(limits.Value.MaxFileSizeMB, storage.Value.MaxFileSizeMB) * 1024;
        ViewData["MaxSizeKiB"] = maxSize;
        return View("Performance", new BenchmarkInput
        {
            Bucket = settings.Value.PrivateBucket, Iterations = limits.Value.DefaultIterations,
            SizesKiB = BenchmarkService.StandardSizes.Where(size => size <= maxSize).ToArray()
        });
    }

    [HttpPost("/Benchmark"), EnableRateLimiting("sensitive")]
    public IActionResult StartPerformance(BenchmarkInput input)
    {
        if (!ModelState.IsValid) throw new AppException(400, "Check the benchmark options.");
        var volume = benchmark.Validate(input);
        var id = User.FindFirstValue(BrowserSessions.SessionClaim)!;
        var run = queue.Start(Owner, "Performance", volume.Trials, (services, job, token) =>
            services.GetRequiredService<BenchmarkService>().RunAsync(input, id, job, token));
        return RedirectToAction(nameof(Run), new { id = run.Id });
    }

    [HttpGet("/Security")]
    public IActionResult Security()
    {
        ViewData["LiveEnabled"] = security.Value.Enabled;
        return View("Security", SecurityTestService.Cases);
    }

    [HttpPost("/Security"), EnableRateLimiting("sensitive")]
    public IActionResult StartSecurity()
    {
        var run = queue.Start(Owner, "Security", SecurityTestService.Cases.Length, (services, job, token) =>
            services.GetRequiredService<SecurityTestService>().RunAsync(job, token));
        return RedirectToAction(nameof(Run), new { id = run.Id });
    }

    [HttpGet("/Comparison")]
    public async Task<IActionResult> Comparison(CancellationToken ct)
    {
        var reports = await history.ListAsync(ct);
        return View("Comparison", reports.Where(report => report.Configuration?.Local == true).Take(8).ToArray());
    }

    [HttpGet("/Experiments")]
    public async Task<IActionResult> Index(CancellationToken ct)
    {
        ViewData["Current"] = queue.Current(Owner);
        return View("Index", (await history.ListAsync(ct)).Select(report => report.Summary).ToArray());
    }

    [HttpGet("/Experiments/{id:guid}")]
    public async Task<IActionResult> Run(Guid id, CancellationToken ct)
    {
        var report = await history.GetAsync(id, ct);
        if (report is not null)
        {
            var reports = await history.ListAsync(ct);
            ViewData["Comparable"] = reports.FirstOrDefault(other => Comparable(report, other));
            return View("Report", report);
        }
        var progress = queue.Current(Owner);
        return progress?.Id == id ? View("Running", progress) : NotFound();
    }

    [HttpGet("/Experiments/{id:guid}/progress")]
    public async Task<IActionResult> Progress(Guid id, CancellationToken ct)
    {
        var progress = queue.Current(Owner);
        if (progress?.Id == id) return Json(progress);
        var report = await history.GetAsync(id, ct);
        return report is null ? NotFound() : Json(new JobProgress(id, report.Kind, 1, 1, report.Status, true, report.Error));
    }

    [HttpPost("/Experiments/{id:guid}/cancel")]
    public IActionResult Cancel(Guid id)
    {
        queue.Cancel(id, Owner);
        return RedirectToAction(nameof(Run), new { id });
    }

    [HttpGet("/Experiments/{id:guid}/export")]
    public async Task<IActionResult> Export(Guid id, string? format, CancellationToken ct)
    {
        var report = await history.GetAsync(id, ct);
        if (report is null) return NotFound();
        if (format == "json" && report.Kind == "Performance")
            return File(System.Text.Json.JsonSerializer.SerializeToUtf8Bytes(report, new System.Text.Json.JsonSerializerOptions(
                System.Text.Json.JsonSerializerDefaults.Web) { WriteIndented = true }), "application/json", $"{id:N}.json");
        if (format is not (null or "csv")) throw new AppException(400, "This export format is unavailable.");

        var csv = new StringBuilder();
        if (report.Kind == "Security")
        {
            csv.AppendLine("id,description,expected,actual,http_status,milliseconds,status,timestamp_utc,details");
            foreach (var row in report.Checks)
                csv.AppendLine(Line(row.Id, row.Description, row.Expected, row.Actual, row.HttpStatus, row.Milliseconds,
                    row.Status, row.Timestamp.ToUniversalTime().ToString("O"), row.Detail));
        }
        else
        {
            csv.AppendLine("run_id,bucket,execution,target,operation,size_kib,iteration,milliseconds,success,http_status,integrity,details");
            foreach (var row in report.Measurements)
                csv.AppendLine(Line(report.Id, report.Configuration?.Bucket,
                    report.Configuration?.Concurrent == true ? "Concurrent" : "Sequential", row.Target, row.Operation,
                    row.SizeKiB, row.Iteration, row.Milliseconds, row.Success, row.HttpStatus, row.Integrity, row.Detail));
        }
        return File(Encoding.UTF8.GetBytes(csv.ToString()), "text/csv; charset=utf-8", $"{id:N}.csv");
    }

    private static string Line(params object?[] values) => string.Join(',', values.Select(value =>
    {
        var text = Convert.ToString(value, CultureInfo.InvariantCulture) ?? "";
        if (value is string && text.Length > 0 && text[0] is '=' or '+' or '-' or '@' or '\t' or '\r' or '\n')
            text = "'" + text;
        return "\"" + text.Replace("\"", "\"\"") + "\"";
    }));

    private static bool Comparable(ExperimentReport original, ExperimentReport other) =>
        original.Status == "Completed" && other.Status == "Completed" &&
        original.Configuration is { } a && other.Configuration is { } b && a.Concurrent != b.Concurrent &&
        a.Bucket == b.Bucket && a.Iterations == b.Iterations && a.WarmUp == b.WarmUp && a.Upload == b.Upload &&
        a.Download == b.Download && a.Integrity == b.Integrity && a.Local == b.Local &&
        a.SizesKiB.Order().SequenceEqual(b.SizesKiB.Order());
}
