namespace CloudStorageSystem;

public interface IStorageService
{
    Task<(BucketStatus Status, IReadOnlyList<ObjectInfo> Objects)> InspectAsync(string bucket, StorageIdentity identity, CancellationToken ct);
    Task<ObjectPage> ListAsync(string bucket, StorageIdentity identity, ObjectQuery query, CancellationToken ct);
    Task<ObjectInfo> MetadataAsync(string bucket, string key, StorageIdentity identity, CancellationToken ct);
    Task<ObjectInfo> UploadAsync(string bucket, StorageIdentity identity, IFormFile file, CancellationToken ct);
    Task<ObjectStream> DownloadAsync(string bucket, string key, StorageIdentity identity, CancellationToken ct);
    Task<DeletionResult[]> DeleteAsync(string bucket, IReadOnlyList<string> keys, StorageIdentity identity, CancellationToken ct);
    Task<SignedObject> SignAsync(string bucket, string key, int? seconds, StorageIdentity identity, CancellationToken ct);
}
