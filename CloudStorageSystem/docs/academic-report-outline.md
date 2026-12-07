# Design and Implementation of a Cloud-Based Object Storage System

**Subtitle** · An Experimental Evaluation of Performance and Security

## Abstract and keywords

Summarize the design problem, architecture, measurement approach, observed results, and study limits after execution. Suggested keywords include object storage, Supabase, row-level security, signed URL, ASP.NET Core, and performance evaluation.

## Introduction

Define the university project scope, motivation, and contributions. State the research questions.

1. How can a cloud-based Object Storage management system be designed and implemented using ASP.NET Core MVC and Supabase Storage?
2. How do object size and request concurrency affect upload and download performance?
3. How effectively do authentication, ownership policies, public/private buckets, and signed URLs control object accessibility?
4. What are the practical differences between cloud Object Storage and traditional Local File Systems?

## Theoretical background and related work

Explain object-key addressing, object metadata, buckets, JWT identity, RLS, and time-limited capabilities. Discuss cloud storage and distributed systems literature. DeCandia et al. provide context on distributed key-value storage design. Draw conclusions about Supabase behavior from its documentation and observations of this app.

## Research methodology

Map each question to its experiment. List independent variables (file size and concurrency), outcomes (latency, throughput, success, integrity and authorization), controls, instrumentation, and inclusion rules. Define P95, units, warm-up, hashing, and pass-rate denominator. Use the [performance methodology](performance-methodology.md) and [security case matrix](security-evaluation.md).

## System architecture and implementation

Use the architecture, upload/download sequences, authentication and signed-URL flows. Explain the MVC/browser and Bearer interfaces, RLS ownership rules, validation, job execution, and history persistence. Cite screenshots of actual application behavior.

## Experimental environment

Record the Supabase region and plan, workload, UTC observation window, client CPU and OS, .NET SDK/runtime, network, storage medium, configured limits, and code revision. Keep credentials and signed URLs outside the submission.

## Performance evaluation

Insert matched sequential and concurrent run IDs. Report mean, median, P95, standard deviation, range, MiB/s, success rate, and hash outcomes by size and operation. Insert charts and identify cancelled, staged, or failed operations.

## Security evaluation

Insert the actual check export and summarize case-level notes, HTTP outcomes, elapsed times, counts, and skip reasons. Explain the role of both owner tests and independent deny cases.

## Comparison with traditional file systems

Insert observed read/write measurements under the same workload. Compare organization, security, network dependency, scalability, cost considerations, and use cases using the [comparison notes](object-storage-vs-file-system.md).

## Results and discussion

Answer each research question from actual runs. Discuss measurement variability, what each control case demonstrates, and how these factors affect interpretation.

| Research question | Evidence, result, interpretation |
| --- | --- |
| RQ1 | [Insert verified implementation and screenshots] |
| RQ2 | [Insert real measurements and comparison] |
| RQ3 | [Insert real case outcomes] |
| RQ4 | [Insert real paired measurements and design tradeoffs] |

## Limitations, conclusion, and future work

Discuss host caching, network and region, one provider and client environment, workload and observation count, and features outside the study, such as durability. Only draw conclusions supported by the measurements. Potential follow-up includes resumable uploads, broader workloads, repeated runs across regions, and distributed job/session persistence.

## References

- DeCandia, G., Hastorun, D., Jampani, M., et al. (2007). *Dynamo: Amazon's Highly Available Key-value Store*. Proceedings of SOSP ’07, 205–220. [ACM DOI](https://doi.org/10.1145/1294261.1294281)
- Supabase. *Storage*, *Storage Access Control*, *Auth*, and *C# API Reference*. [Storage](https://supabase.com/docs/guides/storage) · [Access control](https://supabase.com/docs/guides/storage/security/access-control) · [Auth](https://supabase.com/docs/guides/auth) · [C# reference](https://supabase.com/docs/reference/csharp/v1)
- Microsoft. *Enforce HTTPS in ASP.NET Core*. [Microsoft Learn](https://learn.microsoft.com/aspnet/core/security/enforcing-ssl?view=aspnetcore-10.0)
