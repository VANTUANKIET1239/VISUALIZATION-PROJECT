# Setup guide

1. Install the .NET 10 SDK and open the solution directory.
2. Run `dotnet restore`, `dotnet build`, and `dotnet dev-certs https --trust`.
3. Add User Secrets as described in the [README](../README.md).
4. Review the existing buckets, policies, and Auth configuration. Use the [Supabase guide](supabase-configuration.md).
5. Start with `dotnet run --project CloudStorageSystem --launch-profile https`. Browse to [https://localhost:7206](https://localhost:7206).
6. Register or sign in as an ordinary user. Verify both bucket statuses. Upload a small JSON fixture to each bucket. Preview and download the file. Verify the public link in a signed-out session and test expiry of a private signed URL.
7. Sign in as an administrator. Run a small sequential and matched concurrent benchmark with local comparison. Verify reports, exports, and cleanup.
8. Configure dedicated security users, run the evaluation, and review any skipped cases.

For deployment, require HTTPS, use an app-owned persistent data directory, and align reverse proxy limits with the configured multipart limit. Persist Data Protection keys using the hosting environment. [ASP.NET Core HTTPS guidance](https://learn.microsoft.com/aspnet/core/security/enforcing-ssl?view=aspnetcore-10.0)
