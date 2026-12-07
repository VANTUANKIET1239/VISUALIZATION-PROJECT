# Object storage and local file systems

| Dimension | Supabase Object Storage | Host-local file system |
| --- | --- | --- |
| Access | HTTPS calls, public URLs, signed links | OS file handles and path-based access |
| Organization | Bucket and object key with optional prefix convention | Files and directory hierarchy |
| Metadata | Object owner, MIME type, timestamps, size, and custom fields | Ownership, ACL, timestamps, attributes, and file size |
| Scalability | Managed storage and transfer subject to platform capacity and quotas | Bound by host or mounted volume capacity |
| Security | Authentication, RLS, visibility, and capabilities | Host identity, permissions, ACLs, and isolation |
| Network | Needs provider connectivity and region transit | Can use a local disk without Internet |
| Cost | Plan fees, retained bytes, transfer, and quotas | Disk/host capacity, maintenance, backup, and operational effort |
| Use cases | Remote sharing, distributed application assets, backups | Temporary work, host-local data, and direct low-latency access |

Use the same content, sizes, iteration counts, timing definitions and integrity settings across targets. Compare upload with local write and download with local read. Report mean, median, P95, throughput, success rate, and SHA-256 match rate. Use the comparison screen to access recent measured runs.

OS cache and cloud network overhead can affect timings. These targets serve different purposes. This experiment does not measure durability or scalability and its results apply to the tested host, connection, region, and workload. [Supabase Storage overview](https://supabase.com/docs/guides/storage)
