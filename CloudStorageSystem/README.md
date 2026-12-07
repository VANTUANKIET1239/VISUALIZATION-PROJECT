# CloudLab Object Storage

CloudLab is a university Cloud Computing project. A single ASP.NET Core MVC application uses Supabase Auth and Storage to demonstrate object lifecycle management, object-level access control, and reproducible performance and security experiments. Its English documentation and exports support the academic report.

## Start locally

Install the .NET 10 SDK. Run from this solution directory.

~~~sh
dotnet restore
dotnet build
dotnet dev-certs https --trust
dotnet run --project CloudStorageSystem --launch-profile https
dotnet test
~~~

Open the dashboard at [https://localhost:7206](https://localhost:7206) and API documentation at [Swagger](https://localhost:7206/swagger). The guest dashboard, account screens, and Swagger can start with blank Supabase settings. Account and object operations require a configured project.

## Configure Supabase

Reuse your existing bucket IDs. Store the project URL and publishable key in User Secrets or a production secret store.

~~~sh
dotnet user-secrets set "Supabase:Url" "https://YOUR-PROJECT.supabase.co" --project CloudStorageSystem
dotnet user-secrets set "Supabase:PublishableKey" "YOUR_PUBLISHABLE_KEY" --project CloudStorageSystem
dotnet user-secrets set "Supabase:PublicBucket" "public-files" --project CloudStorageSystem
dotnet user-secrets set "Supabase:PrivateBucket" "private-files" --project CloudStorageSystem
~~~

The equivalent environment variables use double underscores, for example `Supabase__PublishableKey`. The sample is in `CloudStorageSystem/appsettings.example.json`. The default `Jwks` mode validates ES256/RS256 tokens. Set `Supabase__JwtVerification=AuthServer` for legacy shared-secret signing. The application needs only a publishable key.

Review existing policies and manually apply the [RLS script](scripts/supabase-rls.sql) with the correct IDs. Set up Auth email templates, trusted administrator metadata, and optional ordinary security test accounts using the [Supabase configuration guide](docs/supabase-configuration.md). Sign in and check both dashboard bucket statuses.

## Project structure and features

| Path | Contents |
| --- | --- |
| `CloudStorageSystem/Controllers`, `Views`, `wwwroot` | Razor dashboard, account pages, object manager, experiments, and Bearer REST API |
| `CloudStorageSystem/Services`, `Models`, `Options`, `Helpers`, `Middleware` | Supabase REST adapters, token verification, file validation, experiments, history, and error handling |
| `CloudStorageSystem.Tests` | xUnit unit and mocked HTTP integration tests plus an opt-in live test |
| `scripts/supabase-rls.sql` | Ownership and bucket verification policy script |
| `docs` | Technical guides and academic report material |

MVC and the API reuse storage business logic. The browser uses a protected cookie backed by server session memory. API clients present separately verified Bearer JWTs. Supabase evaluates the current user's token against RLS. Users can upload, list, filter, preview, download, share, and delete permitted objects. Private share URLs use an expiring application grant over a Supabase-signed download. Administrators can run benchmarks and control checks. Reports are saved in `App_Data/history` by default. [Architecture diagrams](docs/architecture.md)

## Dependencies

| Dependency | Version |
| --- | --- |
| .NET and ASP.NET Core | 10 LTS |
| Swashbuckle.AspNetCore | 10.2.1 |
| System.IdentityModel.Tokens.Jwt | 8.14.0 |
| Bootstrap and Chart.js | 5.3.8 and 4.5.1, pinned with subresource integrity |
| xUnit and Visual Studio runner | 2.9.2 and 2.8.2 |
| Microsoft.NET.Test.Sdk | 17.12.0 |

## Run experiments and tests

Sign in as an administrator and open Performance Testing. Check the estimated workload, select measurements and optional SHA-256/local comparison, then run. Repeat with the same workload in the other execution mode to produce the mode comparison chart. Open a saved report for CSV and JSON export. Use Security Testing to run checks and export CSV. Configure two dedicated ordinary accounts for cross-user checks. [Performance methodology](docs/performance-methodology.md) · [Security evaluation](docs/security-evaluation.md)

Normal tests use in-memory substitutes for Supabase. Configure the explicit opt-in before running `dotnet test --filter Category=Live`. The live test creates and deletes a generated private fixture. [Test prerequisites](docs/test-cases.md)

## Deploy

Publish with `dotnet publish CloudStorageSystem -c Release -o ./publish` and deploy to an ASP.NET Core 10 host. Terminate TLS at Kestrel or configure the hosting platform's trusted forwarded headers and HTTPS binding. Set `AllowedHosts` to the deployed hostname and align reverse proxy body and timeout limits with the application. Inject Supabase and test settings from a secret store. Set the Supabase Auth Site URL and templates to the deployed HTTPS origin. Provide an app-owned persistent `Benchmark__DataDirectory` outside the web root and persist ASP.NET Core Data Protection keys using your hosting facilities. Keep one app process for sessions and experiment execution.

## Troubleshooting and limitations

- Blank setup values show a configuration message. Bucket failures can indicate visibility, RLS, credentials, or connectivity issues. A connected bucket can have zero visible objects when its existing files were uploaded through the Supabase Dashboard.
- Login failures may indicate unconfirmed email, project mismatch, or missing Auth settings. Check the [authentication guide](docs/authentication-and-authorization.md).
- JSON is parsed. Images and PDFs are checked by signature. Content inspection does not establish that a PDF is safe to open. JSON preview is capped at 512 KiB. Supabase standard uploads are used and resumable uploads are a future extension.
- Listings are bounded and mark partial results. In-progress jobs and browser sessions are process-local. Reports survive restarts. After forced termination, inspect the affected run-specific fixture prefix for cleanup.
- The temporary storage budget is an operator estimate. Check the project's actual remaining storage before running experiments. Academic results require real runs.

[Setup](docs/setup-guide.md) · [API examples](docs/api-documentation.md) · [Storage comparison](docs/object-storage-vs-file-system.md) · [Screenshot checklist](docs/screenshot-checklist.md) · [Academic outline](docs/academic-report-outline.md)
