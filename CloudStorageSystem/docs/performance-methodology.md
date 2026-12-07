# Performance methodology

## Workload

Start with 10 KiB, 100 KiB, 1 MiB, 5 MiB, and 10 MiB and 10 iterations. Record the storage region, client runtime and host, connection type, time window, bucket visibility, limits, and OS/disk. Use the same selected sizes, iteration count, warm-up, operations, integrity setting, and local comparison setting for sequential and concurrent runs. Change only concurrency. For stronger evidence, repeat matched runs in alternating order and report run-to-run variation.

For each size, the application generates a deterministic valid JSON fixture with exactly the requested byte count. Cloud and local trials receive identical bytes. The optional per-size warm-up is excluded from result rows. The application stages a generated object when download measurement is requested without upload measurement. It does not attempt a read after fixture setup fails, so those missing read trials are absent from the denominator. Staging failures appear in raw observations.

The UI estimates cloud upload/download workload and peak temporary cloud/local storage before submission. The server validates the same inputs and clamps the execution duration, iteration count, concurrency, transfer budget, and configured storage headroom. The worker deletes generated files by run-specific identifiers and stops if cleanup is uncertain. Record any cleanup issues before the next run.

## Timing and statistics

| Metric | Calculation |
| --- | --- |
| Operation latency | `Stopwatch` elapsed milliseconds across the awaited operation |
| Mean and median | Mean of successful latencies and the middle observation(s) of sorted successful latencies |
| P95 | Nearest rank, sorted successful observation at one-based rank `ceil(0.95 × n)` |
| Sample standard deviation | Square root of the sum of squared deviations from the mean divided by `n − 1`, shown with at least two observations |
| Range | Minimum and maximum successful latency |
| Throughput | Arithmetic mean of successful trial rates, each `file bytes / 2^20 / elapsed seconds` in MiB/s |
| Success rate | Successful attempted operations divided by all attempted operations |
| Integrity rate | Matching SHA-256 checks divided by completed comparisons, tracked separately from transport failures |

Cloud upload latency measures the Storage REST call. Cloud download includes the HTTP response body transfer and optional streaming SHA-256, with cache bypass requested. Verification, payload generation, baseline hashing, cleanup, and report persistence sit outside transfer timings. Local write includes the application-visible write and flush. Local read includes the full byte stream and optional streaming SHA-256. Local timings do not guarantee physical disk persistence. This study measures network-inclusive Storage API transfer time. Record a separate experiment if reporting end-to-end MVC latency.

## Reporting

Export CSV for raw observations and JSON for the run settings, raw observations, and cleanup status. Retain failed attempts and explicitly describe missing or cancelled trials. Tabulate cloud and local measurements per size and operation. Use sequential/concurrent charts for matched workloads. Report clock, cache, connection reuse, cloud region, client CPU, concurrency scheduling, and quota effects as limitations.

| Evidence required | Result |
| --- | --- |
| Sequential upload and download summary | [Insert observed results] |
| Concurrent matched summary and differences | [Insert observed results] |
| Cloud/local paired summary and integrity outcomes | [Insert observed results] |
| Failed, cancelled, or omitted observations | [Insert observed results] |
