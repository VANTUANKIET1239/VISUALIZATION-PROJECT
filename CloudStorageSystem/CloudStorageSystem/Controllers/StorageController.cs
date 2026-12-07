using System.Net.Http.Headers;
using System.Text.Json;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.RateLimiting;
using Microsoft.Extensions.Options;

namespace CloudStorageSystem;

[Authorize]
public sealed class StorageController(IStorageService storage, IOptions<SupabaseOptions> cloud, IOptions<StorageOptions> rules,
    SignedLinks links) : Controller
{
    [HttpGet]
    public async Task<IActionResult> Index(string? bucket, string? access, string? search, string? type, string? sort, int page = 1,
        CancellationToken ct = default)
    {
        var selected = access is "public" or "private"
            ? cloud.Value.Buckets.Single(candidate => candidate.Public == (access == "public"))
            : cloud.Value.GetBucket(bucket ?? cloud.Value.PrivateBucket);
        var query = new ObjectQuery(search, type, sort, page);
        ObjectPage results;
        try { results = await storage.ListAsync(selected.Name, StorageIdentity.FromBrowser(HttpContext), query, ct); }
        catch (AppException error) when (error.Status >= 500 || error.Status is 401 or 403 or 404 or 429)
        {
            ViewData["LoadError"] = error.Message;
            results = new([], 1, 20, 0, false);
        }
        return View(new StorageView(selected, query, results));
    }

    [HttpGet]
    public IActionResult Upload(string? bucket)
    {
        PrepareUpload(bucket);
        return View(Array.Empty<UploadOutcome>());
    }

    [HttpPost, EnableRateLimiting("sensitive")]
    public async Task<IActionResult> Upload(string bucket, List<IFormFile> files, CancellationToken ct)
    {
        if (files.Count is < 1 or > 10) throw new AppException(400, "Select between 1 and 10 files per request.");
        PrepareUpload(bucket);
        var identity = StorageIdentity.FromBrowser(HttpContext);
        var results = new List<UploadOutcome>();
        foreach (var file in files)
        {
            try { results.Add(new(FileRules.DisplayName(file.FileName), await storage.UploadAsync(bucket, identity, file, ct), null)); }
            catch (AppException error) { results.Add(new(FileRules.DisplayName(file.FileName), null, error.Message)); }
        }
        return Request.Headers.Accept.Any(value => value?.Contains("application/json") == true) ? Json(results) : View(results);
    }

    [HttpGet]
    public async Task<IActionResult> Download(string bucket, string key, CancellationToken ct)
    {
        var identity = StorageIdentity.FromBrowser(HttpContext);
        var info = await storage.MetadataAsync(bucket, key, identity, ct);
        return File(await storage.DownloadAsync(bucket, key, identity, ct), info.ContentType, info.Filename);
    }

    [HttpGet]
    public async Task<IActionResult> Preview(string bucket, string key, CancellationToken ct)
    {
        var identity = StorageIdentity.FromBrowser(HttpContext);
        var info = await storage.MetadataAsync(bucket, key, identity, ct);
        if (info.ContentType == "application/json")
        {
            const int limit = 512 * 1024;
            if (info.Size > limit) throw new AppException(413, "JSON previews are capped at 512 KiB. Download the file to view it.");
            await using var source = await storage.DownloadAsync(bucket, key, identity, ct);
            var bytes = new byte[limit + 1];
            var length = await source.ReadAtLeastAsync(bytes, bytes.Length, false, ct);
            if (length > limit) throw new AppException(413, "JSON previews are capped at 512 KiB.");
            try
            {
                using var json = JsonDocument.Parse(bytes.AsMemory(0, length));
                ViewData["Json"] = JsonSerializer.Serialize(json.RootElement, new JsonSerializerOptions { WriteIndented = true });
            }
            catch (JsonException) { throw new AppException(415, "The object is not valid JSON."); }
        }
        return View(info);
    }

    [HttpGet]
    public async Task<IActionResult> Media(string bucket, string key, CancellationToken ct)
    {
        var identity = StorageIdentity.FromBrowser(HttpContext);
        var info = await storage.MetadataAsync(bucket, key, identity, ct);
        if (info.ContentType is not ("image/jpeg" or "image/png" or "application/pdf"))
            throw new AppException(415, "This object cannot be displayed as media.");
        // Independently check the stored signature before serving inline, including objects uploaded outside this app.
        await using var source = await storage.DownloadAsync(bucket, key, identity, ct);
        using var buffer = new MemoryStream();
        var cap = rules.Value.MaxBytes;
        if (source.ContentLength > cap) throw new AppException(413, "Use download to open this file.");
        var chunk = new byte[64 * 1024];
        int read;
        while ((read = await source.ReadAsync(chunk.AsMemory(), ct)) > 0)
        {
            if (buffer.Length + read > cap) throw new AppException(413, "Use download to open this file.");
            await buffer.WriteAsync(chunk.AsMemory(0, read), ct);
        }
        buffer.Position = 0;
        await FileRules.ValidateAsync(buffer, info.Filename, info.ContentType, buffer.Length, rules.Value, ct);
        Response.Headers.ContentDisposition = new ContentDispositionHeaderValue("inline") { FileNameStar = info.Filename }.ToString();
        Response.Headers.ContentSecurityPolicy = "default-src 'none'; base-uri 'none'; frame-ancestors 'self'; form-action 'none'";
        return File(buffer.ToArray(), info.ContentType);
    }

    [HttpPost, EnableRateLimiting("sensitive")]
    public async Task<IActionResult> Delete(string bucket, string[] keys, string? singleKey, CancellationToken ct)
    {
        if (!string.IsNullOrEmpty(singleKey)) keys = [singleKey];
        if (keys.Length == 0)
        {
            TempData["Warning"] = "Select at least one object.";
            return RedirectToAction(nameof(Index), new { bucket });
        }
        var results = await storage.DeleteAsync(bucket, keys, StorageIdentity.FromBrowser(HttpContext), ct);
        TempData["Notice"] = $"{results.Count(result => result.Deleted)} object(s) deleted.";
        if (results.Any(result => !result.Deleted))
            TempData["Warning"] = $"{results.Count(result => !result.Deleted)} object(s) were unavailable or denied.";
        return RedirectToAction(nameof(Index), new { bucket });
    }

    [HttpPost, EnableRateLimiting("sensitive")]
    public async Task<IActionResult> Sign(string bucket, string key, int? seconds, CancellationToken ct)
    {
        var link = await storage.SignAsync(bucket, key, seconds, StorageIdentity.FromBrowser(HttpContext), ct);
        return Json(links.Create(HttpContext, link, key));
    }

    private void PrepareUpload(string? bucket)
    {
        ViewData["Buckets"] = cloud.Value.Buckets;
        ViewData["Selected"] = bucket ?? cloud.Value.PrivateBucket;
        ViewData["Rules"] = rules.Value;
    }
}
