using System.Security.Cryptography;
using System.Text.Json;
using Microsoft.Extensions.Options;

namespace CloudStorageSystem;

public sealed class ExperimentFiles
{
    public string History { get; }
    public string Working { get; }

    public ExperimentFiles(IWebHostEnvironment environment, IOptions<BenchmarkOptions> options)
    {
        var root = Path.GetFullPath(options.Value.DataDirectory, environment.ContentRootPath);
        var web = Path.GetFullPath(environment.WebRootPath ?? Path.Combine(environment.ContentRootPath, "wwwroot"));
        var relative = Path.GetRelativePath(web, root);
        if (!Path.IsPathRooted(relative) && relative != ".." && !relative.StartsWith(".." + Path.DirectorySeparatorChar))
            throw new InvalidOperationException("Benchmark:DataDirectory must be outside the public web root.");
        History = Path.Combine(root, "history");
        Working = Path.Combine(root, "local");
    }
}

public interface ILocalStorageService
{
    Task WriteAsync(Guid trial, ReadOnlyMemory<byte> data, CancellationToken ct);
    Stream Read(Guid trial);
    void Delete(Guid trial);
}

public sealed class LocalStorageService(ExperimentFiles files) : ILocalStorageService
{
    private string Filename(Guid trial) => Path.Combine(files.Working, $"{trial:N}.json");

    public async Task WriteAsync(Guid trial, ReadOnlyMemory<byte> data, CancellationToken ct)
    {
        Directory.CreateDirectory(files.Working);
        var created = false;
        try
        {
            await using var stream = new FileStream(Filename(trial), FileMode.CreateNew, FileAccess.Write, FileShare.None,
                65536, FileOptions.Asynchronous | FileOptions.SequentialScan);
            created = true;
            await stream.WriteAsync(data, ct);
            await stream.FlushAsync(ct);
        }
        catch
        {
            if (created)
            {
                try { Delete(trial); }
                catch (Exception error) when (error is IOException or UnauthorizedAccessException)
                { throw new FixtureCleanupException(); }
            }
            throw;
        }
    }

    public Stream Read(Guid trial) => new FileStream(Filename(trial), FileMode.Open, FileAccess.Read, FileShare.Read,
        65536, FileOptions.Asynchronous | FileOptions.SequentialScan);
    public void Delete(Guid trial) => File.Delete(Filename(trial));
}

public sealed class FixtureCleanupException : IOException;

public static class Integrity
{
    public static byte[] Hash(ReadOnlySpan<byte> data) => SHA256.HashData(data);
    public static ValueTask<byte[]> HashAsync(Stream source, CancellationToken ct) => SHA256.HashDataAsync(source, ct);
}

public sealed class ExperimentHistory(ExperimentFiles files, ILogger<ExperimentHistory> logger)
{
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web) { WriteIndented = true };

    public async Task SaveAsync(ExperimentReport report, CancellationToken ct)
    {
        Directory.CreateDirectory(files.History);
        var filename = Filename(report.Id);
        var staging = filename + ".pending";
        try
        {
            await using (var file = new FileStream(staging, FileMode.CreateNew, FileAccess.Write, FileShare.None, 65536, true))
                await JsonSerializer.SerializeAsync(file, report, Json, ct);
            File.Move(staging, filename);
        }
        finally { File.Delete(staging); }
    }

    public async Task<ExperimentReport?> GetAsync(Guid id, CancellationToken ct)
    {
        try
        {
            await using var stream = File.OpenRead(Filename(id));
            return await JsonSerializer.DeserializeAsync<ExperimentReport>(stream, Json, ct);
        }
        catch (IOException error) when (error is FileNotFoundException or DirectoryNotFoundException) { return null; }
        catch (JsonException)
        {
            logger.LogWarning("Experiment record {Id} is unreadable", id);
            return null;
        }
    }

    public async Task<IReadOnlyList<ExperimentReport>> ListAsync(CancellationToken ct)
    {
        if (!Directory.Exists(files.History)) return [];
        var results = new List<ExperimentReport>();
        foreach (var file in Directory.EnumerateFiles(files.History, "*.json").OrderByDescending(File.GetLastWriteTimeUtc).Take(100))
            if (Guid.TryParseExact(Path.GetFileNameWithoutExtension(file), "N", out var id) && await GetAsync(id, ct) is { } report)
                results.Add(report);
        return results.OrderByDescending(report => report.StartedAt).ToArray();
    }

    private string Filename(Guid id) => Path.Combine(files.History, $"{id:N}.json");
}
