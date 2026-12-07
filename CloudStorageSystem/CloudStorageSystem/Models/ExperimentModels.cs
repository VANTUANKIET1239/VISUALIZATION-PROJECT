using System.ComponentModel.DataAnnotations;
using System.Diagnostics;

namespace CloudStorageSystem;

public sealed class BenchmarkInput
{
    [Required] public string Bucket { get; init; } = "";
    public int[] SizesKiB { get; init; } = [];
    public int Iterations { get; init; } = 10;
    public bool Concurrent { get; init; }
    public int Concurrency { get; init; } = 3;
    public bool Upload { get; init; } = true;
    public bool Download { get; init; } = true;
    public bool Integrity { get; init; } = true;
    public bool Local { get; init; } = true;
    public bool WarmUp { get; init; }
}

public sealed record BenchmarkVolume(long UploadBytes, long DownloadBytes, long TemporaryBytes, long LocalTemporaryBytes, int Trials);
public sealed record Measurement(string Target, string Operation, int SizeKiB, int Iteration, double Milliseconds,
    bool Success, int? HttpStatus, bool? Integrity, string? Detail);
public sealed record Metrics(string Target, string Operation, int SizeKiB, int Attempts, int Succeeded, double? Mean,
    double? Median, double? P95, double? StandardDeviation, double? Minimum, double? Maximum, double? Throughput,
    double SuccessRate, double? IntegrityRate);
public sealed record SecurityResult(string Id, string Description, string Expected, string Actual, int? HttpStatus,
    double Milliseconds, string Status, DateTimeOffset Timestamp, string? Detail);
public sealed record SecurityCase(string Description, string Expectation);
public sealed record ExperimentSummary(Guid Id, string Kind, string Status, DateTimeOffset StartedAt, string Description,
    int Observations, int CleanupIssues);
public sealed record ExperimentReport(Guid Id, Guid Owner, string Kind, string Status, DateTimeOffset StartedAt,
    DateTimeOffset FinishedAt, string Description, BenchmarkInput? Configuration, IReadOnlyList<Measurement> Measurements,
    IReadOnlyList<SecurityResult> Checks, IReadOnlyList<string> CleanupIssues, string? Error)
{
    public ExperimentSummary Summary => new(Id, Kind, Status, StartedAt, Description, Measurements.Count + Checks.Count, CleanupIssues.Count);
}
public sealed record JobProgress(Guid Id, string Kind, int Completed, int Total, string Status, bool Finished, string? Error);

public static class BenchmarkMath
{
    public static IReadOnlyList<Metrics> Aggregate(IEnumerable<Measurement> source) => source
        .Where(row => row.Operation != "Stage")
        .GroupBy(row => (row.Target, row.Operation, row.SizeKiB))
        .OrderBy(group => group.Key.Target).ThenBy(group => group.Key.Operation).ThenBy(group => group.Key.SizeKiB)
        .Select(group => Summarize(group.Key.Target, group.Key.Operation, group.Key.SizeKiB, group.ToArray())).ToArray();

    public static Metrics Summarize(string target, string operation, int size, Measurement[] rows)
    {
        var observed = rows.Where(row => row.Success).Select(row => row.Milliseconds).Order().ToArray();
        var hashes = rows.Where(row => row.Integrity.HasValue).ToArray();
        var count = observed.Length;
        var mean = count == 0 ? (double?)null : observed.Average();
        var median = count == 0 ? (double?)null : (observed[(count - 1) / 2] + observed[count / 2]) / 2;
        var p95 = count == 0 ? (double?)null : observed[(int)Math.Ceiling(0.95 * count) - 1];
        var variation = count < 2 ? (double?)null : Math.Sqrt(observed.Sum(value => Math.Pow(value - mean!.Value, 2)) / (count - 1));
        var rates = observed.Where(value => value > 0).Select(value => size / 1024d / (value / 1000d)).ToArray();
        return new(target, operation, size, rows.Length, count, mean, median, p95, variation,
            count == 0 ? null : observed[0], count == 0 ? null : observed[^1],
            rates.Length == 0 ? null : rates.Average(), rows.Length == 0 ? 0 : 100d * count / rows.Length,
            hashes.Length == 0 ? null : 100d * hashes.Count(row => row.Integrity == true) / hashes.Length);
    }
}
