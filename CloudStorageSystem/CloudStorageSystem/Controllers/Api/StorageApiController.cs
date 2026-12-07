using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.RateLimiting;
using Microsoft.Extensions.Options;

namespace CloudStorageSystem;

[ApiController, Route("api/storage"), Authorize(Policy = "StorageApi"), IgnoreAntiforgeryToken, EnableRateLimiting("api")]
[ProducesResponseType(typeof(ProblemDetails), 401)]
[ProducesResponseType(typeof(ProblemDetails), 403)]
[ProducesResponseType(typeof(ProblemDetails), 429)]
public sealed class StorageApiController(IStorageService storage, IOptions<SupabaseOptions> options, SignedLinks links) : ControllerBase
{
    private StorageIdentity Identity => HttpContext.Items[SupabaseBearer.IdentityKey] as StorageIdentity
        ?? throw new AppException(401, "A valid Supabase access token is required.");

    [HttpGet("buckets")]
    public async Task<ActionResult<BucketStatus[]>> Buckets(CancellationToken ct)
    {
        var identity = Identity;
        var buckets = await Task.WhenAll(options.Value.Buckets.Select(bucket => storage.InspectAsync(bucket.Name, identity, ct)));
        return buckets.Select(result => result.Status).ToArray();
    }

    [HttpGet("{bucket}/objects")]
    public Task<ObjectPage> Objects(string bucket, string? search, string? type, string? sort,
        int page = 1, int pageSize = 20, CancellationToken ct = default) =>
        storage.ListAsync(bucket, Identity, new ObjectQuery(search, type, sort, page, pageSize), ct);

    [HttpGet("{bucket}/metadata", Name = "StorageMetadata")]
    [ProducesResponseType(typeof(ProblemDetails), 404)]
    public Task<ObjectInfo> Metadata(string bucket, [FromQuery] string key, CancellationToken ct) =>
        storage.MetadataAsync(bucket, key, Identity, ct);

    [HttpPost("{bucket}/upload"), Consumes("multipart/form-data")]
    [ProducesResponseType(typeof(ObjectInfo), 201)]
    [ProducesResponseType(typeof(ProblemDetails), 413)]
    [ProducesResponseType(typeof(ProblemDetails), 415)]
    public async Task<ActionResult<ObjectInfo>> Upload(string bucket, IFormFile file, CancellationToken ct)
    {
        var result = await storage.UploadAsync(bucket, Identity, file, ct);
        return CreatedAtRoute("StorageMetadata", new { bucket, key = result.Key }, result);
    }

    [HttpGet("{bucket}/download")]
    [ProducesResponseType(typeof(FileStreamResult), 200, "application/octet-stream")]
    public async Task<IActionResult> Download(string bucket, [FromQuery] string key, CancellationToken ct)
    {
        var info = await storage.MetadataAsync(bucket, key, Identity, ct);
        return File(await storage.DownloadAsync(bucket, key, Identity, ct), info.ContentType, info.Filename);
    }

    [HttpDelete("{bucket}/objects")]
    public Task<DeletionResult[]> Delete(string bucket, DeleteInput request, CancellationToken ct) =>
        storage.DeleteAsync(bucket, request.Keys, Identity, ct);

    [HttpPost("{bucket}/signed-url")]
    public async Task<SignedObject> Sign(string bucket, SignedInput request, CancellationToken ct)
    {
        var upstream = await storage.SignAsync(bucket, request.Key, request.Seconds, Identity, ct);
        return links.Create(HttpContext, upstream, request.Key);
    }
}
