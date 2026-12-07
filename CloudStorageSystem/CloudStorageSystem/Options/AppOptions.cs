using System.Text.RegularExpressions;

namespace CloudStorageSystem;

public sealed class SupabaseOptions
{
    public string Url { get; init; } = "";
    public string PublishableKey { get; init; } = "";
    public string PublicBucket { get; init; } = "public-files";
    public string PrivateBucket { get; init; } = "private-files";
    public string Audience { get; init; } = "authenticated";
    public string JwtVerification { get; init; } = "Jwks";
    public bool IsConfigured => Url.Length > 0 && PublishableKey.Length > 0;
    public string Origin => Url.TrimEnd('/');
    public string Issuer => Origin + "/auth/v1";
    public bool IsValid() =>
        Regex.IsMatch(PublicBucket, "^[a-zA-Z0-9_-]{1,100}$") &&
        Regex.IsMatch(PrivateBucket, "^[a-zA-Z0-9_-]{1,100}$") && PublicBucket != PrivateBucket &&
        Audience.Length is > 0 and <= 100 && JwtVerification is "Jwks" or "AuthServer" &&
        (Url.Length == 0 && PublishableKey.Length == 0 ||
         Uri.TryCreate(Url, UriKind.Absolute, out var uri) && uri.Scheme == "https" &&
         uri.AbsolutePath == "/" && uri.UserInfo.Length == 0 && uri.Query.Length == 0 && uri.Fragment.Length == 0 &&
         Regex.IsMatch(PublishableKey, "^sb_publishable_[a-zA-Z0-9_-]+$"));

    public IReadOnlyList<Bucket> Buckets => [new(PublicBucket, true), new(PrivateBucket, false)];
    public Bucket GetBucket(string name) => Buckets.FirstOrDefault(bucket => bucket.Name == name)
        ?? throw new AppException(404, "The requested bucket is not configured.");
}

public sealed class StorageOptions
{
    public static readonly int[] SignedDurations = [60, 300, 900, 3600];
    public int MaxFileSizeMB { get; init; } = 10;
    public int DefaultSignedUrlExpirationSeconds { get; init; } = 300;
    public int MaxSignedUrlExpirationSeconds { get; init; } = 3600;
    public string[] AllowedExtensions { get; set; } = [".jpg", ".jpeg", ".png", ".pdf", ".json"];
    public long MaxBytes => MaxFileSizeMB * 1024L * 1024;
    public bool IsValid() => MaxFileSizeMB is >= 1 and <= 25 && AllowedExtensions.Length > 0 &&
        AllowedExtensions.All(FileRules.Formats.ContainsKey) && SignedDurations.Contains(DefaultSignedUrlExpirationSeconds) &&
        DefaultSignedUrlExpirationSeconds <= MaxSignedUrlExpirationSeconds && MaxSignedUrlExpirationSeconds <= 3600;
}

public sealed class BenchmarkOptions
{
    public int DefaultIterations { get; init; } = 10;
    public int MaxIterations { get; init; } = 30;
    public int MaxFileSizeMB { get; init; } = 10;
    public int MaxConcurrentRequests { get; init; } = 5;
    public int MaxTransferredDataMB { get; init; } = 500;
    public int MaxTemporaryStorageMB { get; init; } = 50;
    public int AvailableStorageBudgetMB { get; init; } = 100;
    public int MaxDurationSeconds { get; init; } = 600;
    public string DataDirectory { get; init; } = "App_Data";
    public bool IsValid() => DefaultIterations >= 1 && DefaultIterations <= MaxIterations &&
        MaxIterations is >= 1 and <= 100 && MaxFileSizeMB is >= 1 and <= 25 &&
        MaxConcurrentRequests is >= 1 and <= 10 && MaxTransferredDataMB is >= 1 and <= 1024 &&
        MaxTemporaryStorageMB is >= 1 and <= 256 && AvailableStorageBudgetMB >= 1 &&
        MaxDurationSeconds is >= 30 and <= 900 && !string.IsNullOrWhiteSpace(DataDirectory);
}

public sealed class SecurityTestOptions
{
    public bool Enabled { get; init; }
    public string OwnerEmail { get; init; } = "";
    public string OwnerPassword { get; init; } = "";
    public string SecondEmail { get; init; } = "";
    public string SecondPassword { get; init; } = "";
}
