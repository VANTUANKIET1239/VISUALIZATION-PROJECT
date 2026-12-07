using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.RateLimiting;

namespace CloudStorageSystem;

[AllowAnonymous]
public sealed class SharedLinkController(SignedLinks links) : Controller
{
    [HttpGet("/share", Name = "ReadShare"), EnableRateLimiting("api"), ApiExplorerSettings(IgnoreApi = true)]
    public async Task<IActionResult> Read(string? ticket, CancellationToken ct)
    {
        var (content, name) = await links.OpenAsync(ticket, ct);
        var mime = FileRules.Formats.TryGetValue(Path.GetExtension(name).ToLowerInvariant(), out var format)
            ? format.Mime : "application/octet-stream";
        return File(content, mime, name);
    }
}
