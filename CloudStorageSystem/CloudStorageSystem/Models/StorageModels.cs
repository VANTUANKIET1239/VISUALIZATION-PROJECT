using System.ComponentModel.DataAnnotations;
using System.Net;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace CloudStorageSystem;

public sealed class AppException(int status, string message, int? upstreamStatus = null) : Exception(message)
{
    public int Status { get; } = status;
    public int? UpstreamStatus { get; } = upstreamStatus;
}

public sealed record Bucket(string Name, bool Public);
public sealed record BucketStatus(Bucket Bucket, bool Connected, long? Objects, long? Bytes, string Message, bool Partial = false);
public sealed record ObjectInfo(string Key, string Filename, string ContentType, long Size, DateTimeOffset CreatedAt, Bucket Bucket, Uri? PublicUrl)
{
    public string Category => FileRules.Formats.TryGetValue(Path.GetExtension(Filename).ToLowerInvariant(), out var format)
        ? format.Category : "other";
}

public sealed record ObjectQuery(
    string? Search, string? Type, string? Sort = "newest", int Page = 1, int PageSize = 20);
public sealed record ObjectPage(IReadOnlyList<ObjectInfo> Items, int Page, int PageSize, int Total, bool Partial);
public sealed record SignedObject(Uri Url, DateTimeOffset ExpiresAt);
public sealed record DeletionResult(string Key, bool Deleted, string Message);
public sealed record SignedInput([Required] string Key, int? Seconds);
public sealed record DeleteInput([Required] string[] Keys);
public sealed record UploadOutcome(string Filename, ObjectInfo? Object, string? Error);
public sealed record StorageView(Bucket Bucket, ObjectQuery Query, ObjectPage Results);
public sealed record DashboardView(IReadOnlyList<BucketStatus> Buckets, IReadOnlyList<ObjectInfo> Objects,
    IReadOnlyList<ExperimentSummary> Recent);

public sealed record StorageEntry(
    string Name, string? Id,
    [property: JsonPropertyName("created_at")] DateTimeOffset? CreatedAt,
    JsonElement? Metadata)
{
    public bool Folder => Id is null && Metadata is null;
    public long Size => Metadata is JsonElement metadata && metadata.TryGetProperty("size", out var size) &&
        size.ValueKind == JsonValueKind.Number && size.TryGetInt64(out var bytes) ? bytes : 0;
}

// The stream owns the HTTP response so MVC can dispose both after copying the body.
public sealed class ObjectStream(HttpResponseMessage response, Stream source) : Stream
{
    public long? ContentLength => response.Content.Headers.ContentLength;
    public override bool CanRead => source.CanRead;
    public override bool CanSeek => false;
    public override bool CanWrite => false;
    public override long Length => throw new NotSupportedException();
    public override long Position { get => throw new NotSupportedException(); set => throw new NotSupportedException(); }
    public override int Read(byte[] buffer, int offset, int count) => source.Read(buffer, offset, count);
    public override Task<int> ReadAsync(byte[] buffer, int offset, int count, CancellationToken token) =>
        source.ReadAsync(buffer, offset, count, token);
    public override ValueTask<int> ReadAsync(Memory<byte> buffer, CancellationToken token = default) => source.ReadAsync(buffer, token);
    public override void Flush() => throw new NotSupportedException();
    public override long Seek(long offset, SeekOrigin origin) => throw new NotSupportedException();
    public override void SetLength(long value) => throw new NotSupportedException();
    public override void Write(byte[] buffer, int offset, int count) => throw new NotSupportedException();
    protected override void Dispose(bool disposing)
    {
        if (disposing) response.Dispose();
        base.Dispose(disposing);
    }
}
