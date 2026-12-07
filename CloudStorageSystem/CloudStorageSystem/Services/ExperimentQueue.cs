using System.Threading.Channels;
using Microsoft.Extensions.Options;

namespace CloudStorageSystem;

public sealed class ExperimentRun(Guid id, Guid owner, string kind, int total)
{
    private int _completed;
    private JobProgress? _final;
    public Guid Id { get; } = id;
    public Guid Owner { get; } = owner;
    public string Kind { get; } = kind;
    public DateTimeOffset StartedAt { get; } = DateTimeOffset.UtcNow;
    internal CancellationTokenSource Stop { get; } = new();
    public void Advance() => Interlocked.Increment(ref _completed);
    public JobProgress Progress => Volatile.Read(ref _final) ?? new(Id, Kind, Volatile.Read(ref _completed), total,
        Stop.IsCancellationRequested ? "Cancelling" : "Running", false, null);
    internal void Finish(string status, string? error) => Volatile.Write(ref _final,
        new JobProgress(Id, Kind, Volatile.Read(ref _completed), total, status, true, error));
}

public sealed class ExperimentQueue(IServiceScopeFactory scopes, ExperimentHistory history, IOptions<BenchmarkOptions> options,
    ILogger<ExperimentQueue> logger) : BackgroundService
{
    private sealed record Work(ExperimentRun Run, Func<IServiceProvider, ExperimentRun, CancellationToken, Task<ExperimentReport>> Execute);
    private readonly object _gate = new();
    private readonly Channel<Work> _jobs = Channel.CreateBounded<Work>(1);
    private ExperimentRun? _last;

    public ExperimentRun Start(Guid owner, string kind, int total,
        Func<IServiceProvider, ExperimentRun, CancellationToken, Task<ExperimentReport>> work)
    {
        lock (_gate)
        {
            if (_last is { Progress.Finished: false })
                throw new AppException(409, "An experiment is already running. Wait for it to finish or cancel it.");
            var run = new ExperimentRun(Guid.NewGuid(), owner, kind, total);
            if (!_jobs.Writer.TryWrite(new Work(run, work)))
                throw new AppException(503, "The experiment runner is unavailable.");
            _last?.Stop.Dispose();
            _last = run;
            return run;
        }
    }

    public JobProgress? Current(Guid owner)
    {
        lock (_gate) return _last is { } run && run.Owner == owner ? run.Progress : null;
    }

    public void Cancel(Guid id, Guid owner)
    {
        lock (_gate)
        {
            if (_last is not { } run || run.Id != id || run.Owner != owner) throw new AppException(404, "Experiment not found.");
            if (!run.Progress.Finished) run.Stop.Cancel();
        }
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        while (!stoppingToken.IsCancellationRequested)
        {
            Work work;
            try { work = await _jobs.Reader.ReadAsync(stoppingToken); }
            catch (OperationCanceledException) when (stoppingToken.IsCancellationRequested) { break; }
            var run = work.Run;
            using var deadline = CancellationTokenSource.CreateLinkedTokenSource(stoppingToken, run.Stop.Token);
            deadline.CancelAfter(TimeSpan.FromSeconds(options.Value.MaxDurationSeconds));
            ExperimentReport report;
            try
            {
                await using var scope = scopes.CreateAsyncScope();
                report = await work.Execute(scope.ServiceProvider, run, deadline.Token);
            }
            catch (Exception error)
            {
                logger.LogWarning("Experiment {Id} stopped with {ErrorType}", run.Id, error.GetType().Name);
                var status = error is OperationCanceledException ? "Cancelled" : "Failed";
                report = new(run.Id, run.Owner, run.Kind, status, run.StartedAt, DateTimeOffset.UtcNow, run.Kind,
                    null, [], [], [], error is AppException appError ? appError.Message :
                    error is OperationCanceledException ? "The run was cancelled or reached its time limit." : "The run could not finish.");
            }
            try
            {
                using var persistDeadline = new CancellationTokenSource(TimeSpan.FromSeconds(10));
                await history.SaveAsync(report, persistDeadline.Token);
                run.Finish(report.Status, report.Error);
            }
            catch (Exception error) when (error is IOException or UnauthorizedAccessException or OperationCanceledException)
            {
                logger.LogWarning("Saving experiment {Id} failed with {ErrorType}", run.Id, error.GetType().Name);
                run.Finish("Failed", "The report could not be saved. Check the experiment data directory.");
            }
        }
    }
}
