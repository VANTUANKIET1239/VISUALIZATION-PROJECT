using System.Diagnostics;
using System.Net.Http.Headers;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.Extensions.Options;

namespace CloudStorageSystem;

public sealed class SupabaseStorageService(SupabaseClient http, IOptions<StorageOptions> options,
    ILogger<SupabaseStorageService> logger) : IStorageService
{
    private const int PageLimit = 100;
    private const int ScanLimit = 4000;
    private const string Root = "/storage/v1";

    public async Task<(BucketStatus Status, IReadOnlyList<ObjectInfo> Objects)> InspectAsync(
        string name, StorageIdentity identity, CancellationToken ct)
    {
        var bucket = http.Settings.GetBucket(name);
        try
        {
            await VerifyBucketAsync(bucket, identity, ct);
            var (items, partial) = await ScanAsync(bucket, identity, ct);
            return (new(bucket, true, items.Count, items.Sum(item => item.Size), "Bucket metadata and own-prefix listing verified.", partial), items);
        }
        catch (AppException error) { return (new(bucket, false, null, null, error.Message), []); }
    }

    public async Task<ObjectPage> ListAsync(string name, StorageIdentity identity, ObjectQuery query, CancellationToken ct)
    {
        if (query.Page is < 1 or > 4000 || query.PageSize is < 1 or > 100 || query.Search?.Length > 140 ||
            query.Type is not (null or "" or "images" or "documents" or "data") ||
            query.Sort is not (null or "" or "newest" or "oldest" or "name" or "name-desc" or "largest" or "smallest"))
            throw new AppException(400, "Check the requested page, search, filter or sort values.");
        var (items, partial) = await ScanAsync(http.Settings.GetBucket(name), identity, ct);
        var filtered = items.Where(item => (string.IsNullOrWhiteSpace(query.Search) ||
            item.Filename.Contains(query.Search.Trim(), StringComparison.OrdinalIgnoreCase)) &&
            (string.IsNullOrEmpty(query.Type) || item.Category == query.Type));
        var sorted = query.Sort switch
        {
            "name" => filtered.OrderBy(item => item.Filename, StringComparer.OrdinalIgnoreCase),
            "name-desc" => filtered.OrderByDescending(item => item.Filename, StringComparer.OrdinalIgnoreCase),
            "largest" => filtered.OrderByDescending(item => item.Size),
            "smallest" => filtered.OrderBy(item => item.Size),
            "oldest" => filtered.OrderBy(item => item.CreatedAt),
            _ => filtered.OrderByDescending(item => item.CreatedAt)
        };
        var ordered = sorted.ThenBy(item => item.Key, StringComparer.Ordinal).ToArray();
        return new(ordered.Skip((query.Page - 1) * query.PageSize).Take(query.PageSize).ToArray(),
            query.Page, query.PageSize, ordered.Length, partial);
    }

    public async Task<ObjectInfo> MetadataAsync(string name, string key, StorageIdentity identity, CancellationToken ct)
    {
        var bucket = http.Settings.GetBucket(name);
        FileRules.DemandOwnedKey(identity.UserId, key);
        var slash = key.LastIndexOf('/');
        var leaf = key[(slash + 1)..];
        for (var offset = 0; offset < ScanLimit; offset += PageLimit)
        {
            var matches = await ListPrefixAsync(bucket, identity, key[..slash], offset, PageLimit, ct, leaf);
            var exact = matches.FirstOrDefault(item => !item.Folder && item.Name == leaf);
            if (exact is not null) return ToInfo(bucket, key, exact);
            if (matches.Length < PageLimit) break;
        }
        throw new AppException(404, "The object was not found in your storage.");
    }

    public async Task<ObjectInfo> UploadAsync(string name, StorageIdentity identity, IFormFile file, CancellationToken ct)
    {
        var bucket = http.Settings.GetBucket(name);
        await using var data = file.OpenReadStream();
        var validated = await FileRules.ValidateAsync(data, file.FileName, file.ContentType, file.Length, options.Value, ct);
        await VerifyBucketAsync(bucket, identity, ct);
        var key = FileRules.NewKey(identity.UserId, validated);
        await UploadPreparedAsync(bucket, identity, key, validated.Format.Mime, validated.Length, data, ct);
        return new(key, validated.Filename, validated.Format.Mime, validated.Length, DateTimeOffset.UtcNow, bucket,
            bucket.Public ? PublicUrl(bucket, key) : null);
    }

    public async Task<ObjectStream> DownloadAsync(string name, string key, StorageIdentity identity, CancellationToken ct)
    {
        var bucket = http.Settings.GetBucket(name);
        FileRules.DemandOwnedKey(identity.UserId, key);
        return await OpenPreparedAsync(bucket, identity, key, ct);
    }

    public async Task<DeletionResult[]> DeleteAsync(string name, IReadOnlyList<string> keys, StorageIdentity identity, CancellationToken ct)
    {
        var bucket = http.Settings.GetBucket(name);
        if (keys.Count is < 1 or > 50) throw new AppException(400, "Select between 1 and 50 objects.");
        var distinct = keys.Distinct(StringComparer.Ordinal).ToArray();
        foreach (var key in distinct) FileRules.DemandOwnedKey(identity.UserId, key);
        var deleted = await DeletePreparedAsync(bucket, identity, distinct, ct);
        return distinct.Select(key => deleted.Contains(key) ? new DeletionResult(key, true, "Deleted.")
            : new DeletionResult(key, false, "Object was unavailable or could not be deleted.")).ToArray();
    }

    public async Task<SignedObject> SignAsync(string name, string key, int? seconds, StorageIdentity identity, CancellationToken ct)
    {
        var bucket = http.Settings.GetBucket(name);
        FileRules.DemandOwnedKey(identity.UserId, key);
        var duration = seconds ?? options.Value.DefaultSignedUrlExpirationSeconds;
        if (bucket.Public) throw new AppException(400, "Signed links are available for private storage.");
        if (!StorageOptions.SignedDurations.Contains(duration) || duration > options.Value.MaxSignedUrlExpirationSeconds)
            throw new AppException(400, "The selected signed link lifetime is not available.");
        await VerifyBucketAsync(bucket, identity, ct);
        return await SignPreparedAsync(bucket, identity, key, duration, ct);
    }

    internal async Task VerifyBucketAsync(Bucket bucket, StorageIdentity identity, CancellationToken ct)
    {
        using var response = await http.SendAsync(HttpMethod.Get, $"{Root}/bucket/{bucket.Name}", identity.Token, ct, operation: "bucket info");
        try { await SupabaseClient.EnsureAsync(response, ct); }
        catch (AppException error) when (error.Status is 403 or 404)
        {
            throw new AppException(error.Status,
                $"Supabase could not verify bucket '{bucket.Name}'. Check its exact bucket ID and the SELECT policy on storage.buckets for signed-in users.",
                error.UpstreamStatus);
        }
        var metadata = await SupabaseClient.ReadAsync<Bucket>(response, ct);
        if (metadata.Name != bucket.Name || metadata.Public != bucket.Public)
            throw new AppException(409, "The live bucket visibility or ID differs from the app settings.");
    }

    internal Uri PublicUrl(Bucket bucket, string key) => new(http.Settings.Origin + ObjectPath(bucket, key, "public"));
    internal static string ObjectPath(Bucket bucket, string key, string? mode = null) =>
        $"{Root}/object/{(mode is null ? "" : mode + "/")}{bucket.Name}/{string.Join('/', key.Split('/').Select(Uri.EscapeDataString))}";

    internal async Task UploadPreparedAsync(Bucket bucket, StorageIdentity identity, string key, string mime, long length,
        Stream stream, CancellationToken ct)
    {
        var started = Stopwatch.GetTimestamp();
        var succeeded = false;
        try
        {
            using var content = new StreamContent(stream);
            content.Headers.ContentType = new MediaTypeHeaderValue(mime);
            content.Headers.ContentLength = length;
            using var response = await http.SendAsync(HttpMethod.Post, ObjectPath(bucket, key), identity.Token, ct,
                content: content, operation: "upload", cacheSeconds: bucket.Public ? 60 : 0);
            try { await SupabaseClient.EnsureAsync(response, ct); }
            catch (AppException error) when (error.Status == 403)
            {
                throw new AppException(403,
                    $"Supabase denied the upload to '{bucket.Name}'. Check the authenticated INSERT policy on storage.objects.",
                    error.UpstreamStatus);
            }
            catch (AppException error) when (error.Status == 404)
            {
                throw new AppException(404, $"Supabase could not find the upload destination '{bucket.Name}'.", error.UpstreamStatus);
            }
            succeeded = true;
        }
        finally
        {
            logger.LogInformation("Upload user {UserId} bucket {Bucket} bytes {Bytes} success {Success} duration {ElapsedMs:F1} ms",
                identity.UserId, bucket.Name, length, succeeded, Stopwatch.GetElapsedTime(started).TotalMilliseconds);
        }
    }

    internal async Task<ObjectStream> OpenPreparedAsync(Bucket bucket, StorageIdentity identity, string key, CancellationToken ct)
    {
        var response = await http.SendAsync(HttpMethod.Get, ObjectPath(bucket, key, "authenticated"), identity.Token, ct,
            operation: "download", noCache: !bucket.Public);
        try
        {
            await SupabaseClient.EnsureAsync(response, ct);
            return new ObjectStream(response, await response.Content.ReadAsStreamAsync(ct));
        }
        catch { response.Dispose(); throw; }
    }

    internal async Task<HashSet<string>> DeletePreparedAsync(Bucket bucket, StorageIdentity identity, string[] keys, CancellationToken ct)
    {
        using var response = await http.SendAsync(HttpMethod.Delete, $"{Root}/object/{bucket.Name}", identity.Token, ct,
            json: new { prefixes = keys }, operation: "delete");
        await SupabaseClient.EnsureAsync(response, ct);
        var deleted = await SupabaseClient.ReadAsync<StorageEntry[]>(response, ct);
        return deleted.Select(item => item.Name).ToHashSet(StringComparer.Ordinal);
    }

    internal async Task<SignedObject> SignPreparedAsync(Bucket bucket, StorageIdentity identity, string key, int seconds, CancellationToken ct)
    {
        var started = DateTimeOffset.UtcNow;
        using var response = await http.SendAsync(HttpMethod.Post, ObjectPath(bucket, key, "sign"), identity.Token, ct,
            json: new { expiresIn = seconds }, operation: "sign");
        await SupabaseClient.EnsureAsync(response, ct);
        var payload = await SupabaseClient.ReadAsync<JsonElement>(response, ct);
        if (payload.ValueKind != JsonValueKind.Object || !payload.TryGetProperty("signedURL", out var raw) ||
            raw.ValueKind != JsonValueKind.String)
            throw new AppException(502, "Supabase returned an invalid signed link.");
        var path = raw.GetString()!;
        if (path.StartsWith("/object/sign/", StringComparison.Ordinal)) path = Root + path;
        var expected = ObjectPath(bucket, key, "sign");
        var tokenIndex = path.LastIndexOf("?token=", StringComparison.Ordinal);
        if (tokenIndex < 0 || Uri.UnescapeDataString(path[..tokenIndex]) != $"{Root}/object/sign/{bucket.Name}/{key}" ||
            !Regex.IsMatch(path[(tokenIndex + 7)..], "^[a-zA-Z0-9_.-]+$"))
            throw new AppException(502, "Supabase returned an invalid signed link.");
        return new(new Uri(http.Settings.Origin + expected + path[tokenIndex..]), started.AddSeconds(seconds));
    }

    private async Task<(List<ObjectInfo> Items, bool Partial)> ScanAsync(Bucket bucket, StorageIdentity identity, CancellationToken ct)
    {
        var folders = new Queue<string>(FileRules.Categories.Select(category => $"{identity.UserId:D}/{category}"));
        var seen = new HashSet<string>(folders, StringComparer.Ordinal);
        var items = new Dictionary<string, ObjectInfo>(StringComparer.Ordinal);
        var read = 0;
        while (folders.TryDequeue(out var prefix))
        {
            for (var offset = 0; ; offset += PageLimit)
            {
                var page = await ListPrefixAsync(bucket, identity, prefix, offset, PageLimit, ct);
                foreach (var item in page)
                {
                    if (++read > ScanLimit) return (items.Values.ToList(), true);
                    if (!FileRules.IsSegment(item.Name)) continue;
                    var key = $"{prefix}/{item.Name}";
                    if (item.Folder)
                    {
                        if (prefix.Count(character => character == '/') < 10 && seen.Add(key)) folders.Enqueue(key);
                    }
                    else items[key] = ToInfo(bucket, key, item);
                }
                if (page.Length < PageLimit) break;
            }
        }
        return (items.Values.ToList(), false);
    }

    private async Task<StorageEntry[]> ListPrefixAsync(Bucket bucket, StorageIdentity identity, string prefix,
        int offset, int limit, CancellationToken ct, string? exact = null)
    {
        var body = new Dictionary<string, object>
        {
            ["prefix"] = prefix, ["offset"] = offset, ["limit"] = limit,
            ["sortBy"] = new { column = "name", order = "asc" }
        };
        if (exact is not null) body["search"] = exact;
        using var response = await http.SendAsync(HttpMethod.Post, $"{Root}/object/list/{bucket.Name}", identity.Token, ct,
            json: body,
            operation: "list");
        await SupabaseClient.EnsureAsync(response, ct);
        return await SupabaseClient.ReadAsync<StorageEntry[]>(response, ct);
    }

    private ObjectInfo ToInfo(Bucket bucket, string key, StorageEntry entry)
    {
        var filename = FileRules.NameFromKey(key);
        var mime = FileRules.Formats.TryGetValue(Path.GetExtension(filename).ToLowerInvariant(), out var format)
            ? format.Mime : "application/octet-stream";
        return new(key, filename, mime, Math.Max(0, entry.Size), entry.CreatedAt ?? DateTimeOffset.UnixEpoch,
            bucket, bucket.Public ? PublicUrl(bucket, key) : null);
    }
}
