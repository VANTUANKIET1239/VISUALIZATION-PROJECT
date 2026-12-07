using System.Buffers;
using System.Collections.Concurrent;
using System.Diagnostics;
using System.Security.Cryptography;
using Microsoft.Extensions.Options;

namespace CloudStorageSystem;

public sealed class BenchmarkService(SupabaseStorageService cloud, ILocalStorageService local, IOptions<SupabaseOptions> supabase,
    IOptions<BenchmarkOptions> options, IOptions<StorageOptions> storage, BrowserSessions sessions, SupabaseAuthService auth)
{
    public static readonly int[] StandardSizes = [10, 100, 1024, 5120, 10240];

    public BenchmarkVolume Validate(BenchmarkInput input)
    {
        _ = supabase.Value.GetBucket(input.Bucket);
        var limits = options.Value;
        if (!supabase.Value.IsConfigured) throw new AppException(503, "Configure Supabase to run a cloud benchmark.");
        if (!storage.Value.AllowedExtensions.Contains(".json")) throw new AppException(400, "Benchmark fixtures require JSON uploads.");
        if (input.Iterations < 1 || input.Iterations > limits.MaxIterations || input.Concurrent &&
            (input.Concurrency < 2 || input.Concurrency > limits.MaxConcurrentRequests))
            throw new AppException(400, "Check the iteration and concurrency limits.");
        var sizes = input.SizesKiB;
        if (sizes.Length is < 1 or > 10 || sizes.Distinct().Count() != sizes.Length ||
            sizes.Any(size => size < 1 || size > Math.Min(limits.MaxFileSizeMB, storage.Value.MaxFileSizeMB) * 1024))
            throw new AppException(400, "Select at least one unique file size within the configured limit.");
        if ((!input.Upload && !input.Download) || (input.Integrity && !input.Download))
            throw new AppException(400, "Select at least one operation. SHA-256 verification requires downloads.");

        var trialsPerSize = input.Iterations + (input.WarmUp ? 1 : 0);
        var uploads = sizes.Sum(size => size * 1024L) * trialsPerSize;
        var downloads = input.Download ? uploads : 0;
        var temporary = sizes.Max() * 1024L * Math.Min(input.Iterations, input.Concurrent ? input.Concurrency : 1);
        if (uploads + downloads > limits.MaxTransferredDataMB * 1024L * 1024 ||
            temporary > Math.Min(limits.MaxTemporaryStorageMB, limits.AvailableStorageBudgetMB) * 1024L * 1024)
            throw new AppException(400, "This run exceeds a transfer or temporary storage budget.");
        return new(uploads, downloads, temporary, input.Local ? temporary : 0, trialsPerSize * sizes.Length);
    }

    public async Task<ExperimentReport> RunAsync(BenchmarkInput input, string sessionId, ExperimentRun run, CancellationToken ct)
    {
        Validate(input);
        var bucket = supabase.Value.GetBucket(input.Bucket);
        var rows = new ConcurrentBag<Measurement>();
        var cleanup = new ConcurrentBag<string>();
        using var stopOnCleanup = CancellationTokenSource.CreateLinkedTokenSource(ct);
        var mode = input.Concurrent ? $"Concurrent ×{input.Concurrency}" : "Sequential";
        var status = "Completed";
        string? error = null;
        try
        {
            await cloud.VerifyBucketAsync(bucket, await GetIdentityAsync(sessionId, run.Owner, ct), ct);
            foreach (var size in input.SizesKiB.Order())
            {
                var data = Fixture(size * 1024);
                var baseline = input.Integrity ? Integrity.Hash(data) : null;
                if (input.WarmUp) await Trial(0, size, data, baseline, stopOnCleanup.Token);
                await Parallel.ForEachAsync(Enumerable.Range(1, input.Iterations),
                    new ParallelOptions { MaxDegreeOfParallelism = input.Concurrent ? input.Concurrency : 1,
                        CancellationToken = stopOnCleanup.Token },
                    (iteration, token) => new ValueTask(Trial(iteration, size, data, baseline, token)));
            }
        }
        catch (OperationCanceledException) when (stopOnCleanup.IsCancellationRequested)
        {
            status = cleanup.IsEmpty ? "Cancelled" : "Failed";
            error = cleanup.IsEmpty ? "The run was cancelled or reached its time limit." : "The run stopped after a cleanup issue.";
        }
        catch (AppException appError)
        {
            status = "Failed";
            error = appError.Message;
        }
        return new(run.Id, run.Owner, run.Kind, status, run.StartedAt, DateTimeOffset.UtcNow, $"{bucket.Name} · {mode}",
            input, rows.OrderBy(row => row.SizeKiB).ThenBy(row => row.Iteration).ThenBy(row => row.Target)
                .ThenByDescending(row => row.Operation).ToArray(), [], cleanup.ToArray(), error);

        async Task Trial(int iteration, int size, byte[] data, byte[]? baseline, CancellationToken token)
        {
            token.ThrowIfCancellationRequested();
            var identity = await GetIdentityAsync(sessionId, run.Owner, token);
            var key = FileRules.NewKey(identity.UserId, new("fixture.json", FileRules.Formats[".json"], data.Length), run.Id);
            FileRules.DemandOwnedKey(identity.UserId, key, run.Id);
            var deleteCloud = true;
            try
            {
                var uploaded = await Record("Cloud", input.Upload ? "Upload" : "Stage", async () =>
                {
                    try { await cloud.UploadPreparedAsync(bucket, identity, key, "application/json", data.Length, new MemoryStream(data, false), token); }
                    catch (AppException failure) when (failure.Status is 400 or 401 or 403 or 404 or 409 or 413 or 429 or 507)
                    {
                        deleteCloud = false;
                        throw;
                    }
                    return null;
                });
                if (uploaded && input.Download)
                    await Record("Cloud", "Download", async () =>
                    {
                        await using var source = await cloud.OpenPreparedAsync(bucket, identity, key, token);
                        return await ConsumeAsync(source, data.Length, baseline, token);
                    });
            }
            finally
            {
                if (deleteCloud)
                {
                    using var cleanupDeadline = new CancellationTokenSource(TimeSpan.FromSeconds(15));
                    try
                    {
                        var deleted = await cloud.DeletePreparedAsync(bucket, identity, [key], cleanupDeadline.Token);
                        if (!deleted.Contains(key)) CleanupFailure($"Confirm removal of {bucket.Name}/{key}");
                    }
                    catch (Exception failure) when (failure is AppException or OperationCanceledException or IOException)
                    {
                        CleanupFailure($"Confirm removal of {bucket.Name}/{key}");
                    }
                }
            }

            if (input.Local)
            {
                var trial = Guid.NewGuid();
                var deleteLocal = false;
                try
                {
                    var written = await Record("Local", input.Upload ? "Write" : "Stage", async () =>
                    {
                        try { await local.WriteAsync(trial, data, token); deleteLocal = true; }
                        catch (FixtureCleanupException)
                        { CleanupFailure($"Confirm removal of local fixture {trial:N}.json"); throw; }
                        return null;
                    });
                    if (written && input.Download)
                        await Record("Local", "Read", async () =>
                        {
                            await using var source = local.Read(trial);
                            return await ConsumeAsync(source, data.Length, baseline, token);
                        });
                }
                finally
                {
                    if (deleteLocal)
                    {
                        try { local.Delete(trial); }
                        catch (Exception failure) when (failure is IOException or UnauthorizedAccessException)
                        { CleanupFailure($"Confirm removal of local fixture {trial:N}.json"); }
                    }
                }
            }
            run.Advance();

            async Task<bool> Record(string target, string operation, Func<Task<bool?>> action)
            {
                token.ThrowIfCancellationRequested();
                var stopwatch = Stopwatch.StartNew();
                Measurement observation;
                try
                {
                    var integrity = await action();
                    observation = new(target, operation, size, iteration, stopwatch.Elapsed.TotalMilliseconds, true, null, integrity,
                        integrity == false ? "SHA-256 mismatch." : null);
                }
                catch (Exception failure) when (failure is AppException or HttpRequestException or IOException or UnauthorizedAccessException)
                {
                    var appError = failure as AppException;
                    observation = new(target, operation, size, iteration, stopwatch.Elapsed.TotalMilliseconds, false,
                        appError?.UpstreamStatus, null, appError?.Message ?? "The transfer did not complete.");
                }
                if (iteration != 0) rows.Add(observation);
                return observation.Success;
            }
        }

        void CleanupFailure(string item)
        {
            cleanup.Add(item);
            stopOnCleanup.Cancel();
        }
    }

    private async Task<StorageIdentity> GetIdentityAsync(string id, Guid owner, CancellationToken ct)
    {
        var entry = sessions.Get(id) ?? throw new AppException(401, "The administrator’s session ended.");
        await entry.Gate.WaitAsync(ct);
        try
        {
            if (sessions.Get(id) != entry || entry.Session.User.Id != owner || entry.Mode != BrowserSessions.Interactive)
                throw new AppException(401, "The administrator’s session ended.");
            if (entry.Session.ExpiresAt < DateTimeOffset.UtcNow.AddMinutes(1))
                entry.Session = await auth.RefreshAsync(entry.Session.RefreshToken, ct);
            if (entry.Session.User.Id != owner || !entry.Session.User.IsAdministrator)
                throw new AppException(403, "Administrator authorization is no longer available.");
            return StorageIdentity.From(entry.Session);
        }
        finally { entry.Gate.Release(); }
    }

    internal static byte[] Fixture(int bytes)
    {
        var data = new byte[bytes];
        new Random(bytes).NextBytes(data);
        var alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"u8;
        var prefix = "{\"data\":\""u8;
        prefix.CopyTo(data);
        for (var i = prefix.Length; i < data.Length - 2; i++) data[i] = alphabet[data[i] % alphabet.Length];
        data[^2] = (byte)'"';
        data[^1] = (byte)'}';
        return data;
    }

    private static async Task<bool?> ConsumeAsync(Stream source, int expected, byte[]? baseline, CancellationToken ct)
    {
        var buffer = ArrayPool<byte>.Shared.Rent(65536);
        using var hash = baseline is null ? null : IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        var total = 0;
        try
        {
            int read;
            while ((read = await source.ReadAsync(buffer.AsMemory(), ct)) != 0)
            {
                total += read;
                if (total > expected) return baseline is null
                    ? throw new AppException(502, "The download exceeded its expected size.") : false;
                hash?.AppendData(buffer, 0, read);
            }
            if (hash is not null) return total == expected && hash.GetHashAndReset().AsSpan().SequenceEqual(baseline);
            if (total != expected) throw new AppException(502, "The download did not contain the expected byte count.");
            return null;
        }
        finally { ArrayPool<byte>.Shared.Return(buffer); }
    }
}
