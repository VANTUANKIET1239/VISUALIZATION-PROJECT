using System.Net;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Security.Cryptography;
using System.Security.Cryptography.X509Certificates;
using System.Text.Json;
using System.Text.RegularExpressions;
using CloudStorageSystem;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.DataProtection;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Hosting.Server;
using Microsoft.AspNetCore.Hosting.Server.Features;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging;
using Xunit;

namespace CloudStorageSystem.Tests;

public sealed class HttpIntegrationTests : IAsyncLifetime
{
    private readonly MockCloud _cloud = new();
    private readonly DirectoryInfo _data = Directory.CreateTempSubdirectory("cloudlab-integration-");
    private readonly X509Certificate2 _certificate = CreateCertificate();
    private WebApplication _app = null!;
    private Uri _origin = null!;

    public async Task InitializeAsync()
    {
        var root = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "../../../../CloudStorageSystem"));
        _app = Program.BuildApplication(new WebApplicationOptions
        {
            ApplicationName = typeof(Program).Assembly.GetName().Name,
            ContentRootPath = root, EnvironmentName = "Development"
        }, builder =>
        {
            builder.Logging.ClearProviders();
            builder.Configuration.AddInMemoryCollection(new Dictionary<string, string?>
            {
                ["Supabase:Url"] = MockCloud.Origin,
                ["Supabase:PublishableKey"] = MockCloud.Key,
                ["Supabase:JwtVerification"] = "Jwks",
                ["Benchmark:DataDirectory"] = _data.FullName
            });
            builder.Services.AddSingleton<IHttpClientFactory>(_cloud);
            builder.Services.AddDataProtection().UseEphemeralDataProtectionProvider();
            builder.WebHost.ConfigureKestrel(options => options.Listen(IPAddress.Loopback, 0, listen => listen.UseHttps(_certificate)));
        });
        await _app.StartAsync();
        var addresses = _app.Services.GetRequiredService<IServer>().Features.Get<IServerAddressesFeature>()!;
        _origin = new Uri(Assert.Single(addresses.Addresses));
    }

    [Fact]
    public async Task GuestDashboardAndSwaggerLoadAndApiChallengesWithoutRedirect()
    {
        using var client = Client();
        Assert.Contains("Storage overview", await client.GetStringAsync("/"));
        Assert.Contains("CloudLab Storage API", await client.GetStringAsync("/swagger/v1/swagger.json"));
        using var denied = await client.GetAsync("/api/storage/buckets");
        Assert.Equal(HttpStatusCode.Unauthorized, denied.StatusCode);
        Assert.Equal("application/problem+json", denied.Content.Headers.ContentType?.MediaType);
        Assert.Equal("Bearer", Assert.Single(denied.Headers.WwwAuthenticate).Scheme);
        using var protectedRoute = await client.GetAsync("/Storage");
        Assert.Equal(HttpStatusCode.Redirect, protectedRoute.StatusCode);
        Assert.Contains("/Account/Login", protectedRoute.Headers.Location!.ToString());
    }

    [Fact]
    public async Task EmailConfirmationCanBeResentAndLinksAreVerifiedOnlyOnSubmit()
    {
        using var client = Client();
        var login = await client.GetStringAsync("/Account/Login");
        Assert.Contains("Resend confirmation email", login);
        var resendForm = await client.GetStringAsync("/Account/ResendConfirmation");
        using var resent = await client.PostAsync("/Account/ResendConfirmation", new FormUrlEncodedContent(
            new Dictionary<string, string>
            {
                ["email"] = "user@example.test", ["__RequestVerificationToken"] = TokenFrom(resendForm)
            }));
        Assert.Equal(HttpStatusCode.Redirect, resent.StatusCode);
        Assert.Equal("user@example.test", _cloud.ConfirmationEmail);

        const string expiredHash = "fixture_confirmation_expired";
        var expiredForm = await client.GetStringAsync("/Account/Verify?type=email&token_hash=" + expiredHash);
        Assert.Contains("Confirm your email", expiredForm);
        Assert.DoesNotContain(expiredHash, expiredForm);
        Assert.Equal(0, _cloud.VerificationAttempts);
        using var expired = await SubmitConfirmation(expiredForm, expiredHash);
        Assert.Equal(HttpStatusCode.BadRequest, expired.StatusCode);
        Assert.Contains("Resend confirmation email", await expired.Content.ReadAsStringAsync());
        Assert.Equal(1, _cloud.VerificationAttempts);

        const string validHash = "fixture_confirmation_valid";
        var form = await client.GetStringAsync("/Account/Verify?type=email&token_hash=" + validHash);
        using var verified = await SubmitConfirmation(form, validHash);
        Assert.Equal(HttpStatusCode.Redirect, verified.StatusCode);
        Assert.Contains("Ordinary Fixture", await client.GetStringAsync("/Account/Profile"));

        Task<HttpResponseMessage> SubmitConfirmation(string html, string hash) =>
            client.PostAsync("/Account/Verify", new FormUrlEncodedContent(new Dictionary<string, string>
            {
                ["type"] = "email", ["token_hash"] = hash, ["__RequestVerificationToken"] = TokenFrom(html)
            }));
    }

    [Fact]
    public async Task CookieIsolationAndRefreshAndAuthorizationHoldAcrossConcurrentRequests()
    {
        using var ordinary = Client();
        using var admin = Client();
        using var login = await Login(ordinary, "refresh@example.test");
        using var adminLogin = await Login(admin, "admin@example.test");
        Assert.Contains(login.Headers.GetValues("Set-Cookie"), cookie => cookie.Contains("__Host-cloudlab=") &&
            cookie.Contains("secure", StringComparison.OrdinalIgnoreCase) && cookie.Contains("httponly", StringComparison.OrdinalIgnoreCase));
        Assert.DoesNotContain(login.Headers.GetValues("Set-Cookie"), cookie => cookie.Contains("mock-refresh"));
        var profiles = await Task.WhenAll(ordinary.GetStringAsync("/Account/Profile"), ordinary.GetStringAsync("/Account/Profile"),
            admin.GetStringAsync("/Account/Profile"));
        Assert.Equal(1, _cloud.Refreshes);
        Assert.Contains("Ordinary Fixture", profiles[0]);
        Assert.Contains("Ordinary Fixture", profiles[1]);
        Assert.Contains("Admin Fixture", profiles[2]);
        using var denyAdmin = await ordinary.GetAsync("/Benchmark");
        Assert.Equal(HttpStatusCode.Redirect, denyAdmin.StatusCode);
        Assert.Contains("/Account/Denied", denyAdmin.Headers.Location!.ToString());
        Assert.Contains("Estimated workload", await admin.GetStringAsync("/Benchmark"));
        using var deniedWrite = await ordinary.PostAsync("/Storage/Delete", new FormUrlEncodedContent(
            new Dictionary<string, string> { ["bucket"] = "private-files" }));
        Assert.Equal(HttpStatusCode.BadRequest, deniedWrite.StatusCode);
        using var deniedApi = await ordinary.GetAsync("/api/storage/buckets");
        Assert.Equal(HttpStatusCode.Unauthorized, deniedApi.StatusCode);
        using var logout = await ordinary.PostAsync("/Account/Logout", new FormUrlEncodedContent(
            new Dictionary<string, string> { ["__RequestVerificationToken"] = TokenFrom(profiles[0]) }));
        Assert.Equal(HttpStatusCode.Redirect, logout.StatusCode);
        using var expired = await ordinary.GetAsync("/Account/Profile");
        Assert.Contains("/Account/Login", expired.Headers.Location!.ToString());
        Assert.Contains("Admin Fixture", await admin.GetStringAsync("/Account/Profile"));
    }

    [Theory]
    [InlineData("issuer")]
    [InlineData("audience")]
    [InlineData("expired")]
    [InlineData("signature")]
    public async Task ApiRejectsJwtWithInvalidTrustBoundary(string failure)
    {
        using var client = Client();
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer",
            _cloud.Token(MockCloud.Ordinary, failure == "issuer" ? "https://other.invalid/auth/v1" : null,
                failure == "audience" ? "other" : "authenticated", failure == "expired", failure == "signature"));
        using var result = await client.GetAsync("/api/storage/buckets");
        Assert.Equal(HttpStatusCode.Unauthorized, result.StatusCode);
    }

    [Fact]
    public async Task ApiValidatesUploadsListsSignsStreamsAndDeletesWithOwnerToken()
    {
        using var client = Client();
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", _cloud.Token(MockCloud.Ordinary));
        using var bucketResponse = await client.GetAsync("/api/storage/buckets");
        Assert.Equal(HttpStatusCode.OK, bucketResponse.StatusCode);
        var statuses = await bucketResponse.Content.ReadFromJsonAsync<BucketStatus[]>();
        Assert.All(statuses!, status => Assert.True(status.Connected));
        using var invalid = await Upload(client, "image.png", "image/png", "{}");
        Assert.Equal(HttpStatusCode.UnsupportedMediaType, invalid.StatusCode);
        using var uploaded = await Upload(client, "Research notes.json", "application/json", "{\"example\":true}");
        Assert.Equal(HttpStatusCode.Created, uploaded.StatusCode);
        var info = (await uploaded.Content.ReadFromJsonAsync<ObjectInfo>())!;
        Assert.Equal("Research notes.json", info.Filename);
        Assert.Null(info.PublicUrl);
        var location = uploaded.Headers.Location!;
        var metadata = await client.GetFromJsonAsync<ObjectInfo>(location);
        Assert.Equal(info.Key, metadata?.Key);
        var page = await client.GetFromJsonAsync<ObjectPage>("/api/storage/private-files/objects?search=notes&type=data&sort=name");
        Assert.Equal(info.Key, Assert.Single(page!.Items).Key);
        using var download = await client.GetAsync("/api/storage/private-files/download?key=" + Uri.EscapeDataString(info.Key));
        Assert.Equal(HttpStatusCode.OK, download.StatusCode);
        Assert.Equal("application/json", download.Content.Headers.ContentType?.MediaType);
        Assert.Contains("Research", download.Content.Headers.ContentDisposition?.FileNameStar);
        Assert.Equal("{\"example\":true}", await download.Content.ReadAsStringAsync());
        using var sign = await client.PostAsJsonAsync("/api/storage/private-files/signed-url", new { info.Key, seconds = 60 });
        Assert.Equal(HttpStatusCode.OK, sign.StatusCode);
        var share = (await sign.Content.ReadFromJsonAsync<SignedObject>())!;
        Assert.DoesNotContain("signed.token", share.Url.Query);
        using var visitor = Client();
        using var sharedDownload = await visitor.GetAsync(share.Url);
        Assert.Equal(HttpStatusCode.OK, sharedDownload.StatusCode);
        Assert.True(sharedDownload.Headers.CacheControl?.NoStore);
        Assert.Equal("{\"example\":true}", await sharedDownload.Content.ReadAsStringAsync());
        using var tampered = await visitor.GetAsync("/share?ticket=changed");
        Assert.Equal(HttpStatusCode.NotFound, tampered.StatusCode);
        var context = new DefaultHttpContext { RequestServices = _app.Services };
        context.Request.Host = new HostString(_origin.Host, _origin.Port);
        var expired = _app.Services.GetRequiredService<SignedLinks>().Create(context,
            new(new Uri($"{MockCloud.Origin}/storage/v1/object/sign/private-files/test.json?token=test.signed.token"),
                DateTimeOffset.UtcNow.AddSeconds(-1)), info.Key);
        using var expiredResponse = await visitor.GetAsync(expired.Url);
        Assert.Equal(HttpStatusCode.NotFound, expiredResponse.StatusCode);
        using var other = Client();
        other.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", _cloud.Token(MockCloud.Admin));
        using var forbidden = await other.GetAsync(location);
        Assert.Equal(HttpStatusCode.Forbidden, forbidden.StatusCode);
        using var delete = new HttpRequestMessage(HttpMethod.Delete, "/api/storage/private-files/objects")
            { Content = JsonContent.Create(new { keys = new[] { info.Key } }) };
        using var deleteResponse = await client.SendAsync(delete);
        Assert.True(Assert.Single((await deleteResponse.Content.ReadFromJsonAsync<DeletionResult[]>())!).Deleted);
        using var missing = await client.GetAsync(location);
        Assert.Equal(HttpStatusCode.NotFound, missing.StatusCode);
    }

    [Fact]
    public async Task UploadExplainsUnavailableBucketMetadataAndDeniedObjectWritesSeparately()
    {
        using var client = Client();
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", _cloud.Token(MockCloud.Ordinary));
        _cloud.BucketMetadataUnavailable = true;
        using var metadataFailure = await Upload(client, "fixture.pdf", "application/pdf", "%PDF-1.7 fixture");
        Assert.Equal(HttpStatusCode.NotFound, metadataFailure.StatusCode);
        Assert.Contains("SELECT policy on storage.buckets", await metadataFailure.Content.ReadAsStringAsync());
        Assert.Empty(_cloud.TokensUsedForData);

        _cloud.BucketMetadataUnavailable = false;
        _cloud.UploadDenied = true;
        using var uploadFailure = await Upload(client, "fixture.pdf", "application/pdf", "%PDF-1.7 fixture");
        Assert.Equal(HttpStatusCode.Forbidden, uploadFailure.StatusCode);
        Assert.Contains("INSERT policy on storage.objects", await uploadFailure.Content.ReadAsStringAsync());
        Assert.Empty(_cloud.Objects);
    }

    [Fact]
    public async Task ConfiguredPrivateUploadFailsClosedIfBucketIsPublic()
    {
        _cloud.WrongVisibility = true;
        using var client = Client();
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", _cloud.Token(MockCloud.Ordinary));
        using var response = await Upload(client, "fixture.json", "application/json", "{}");
        Assert.Equal(HttpStatusCode.Conflict, response.StatusCode);
        Assert.Empty(_cloud.Objects);
    }

    [Fact]
    public async Task AdministratorBenchmarkPersistsResultsAndOnlyCleansGeneratedFiles()
    {
        const string fixture = "existing.json";
        _cloud.Objects.TryAdd(("private-files", $"{MockCloud.Admin:D}/data/{fixture}"), "{}"u8.ToArray());
        using var admin = Client();
        using var login = await Login(admin, "admin@example.test");
        var form = await admin.GetStringAsync("/Benchmark");
        using var submitted = await admin.PostAsync("/Benchmark", new FormUrlEncodedContent(new Dictionary<string, string>
        {
            ["__RequestVerificationToken"] = TokenFrom(form), ["Bucket"] = "private-files", ["Iterations"] = "2",
            ["SizesKiB"] = "10", ["Concurrent"] = "true", ["Concurrency"] = "2", ["Upload"] = "true",
            ["Download"] = "true", ["Local"] = "true", ["Integrity"] = "true"
        }));
        Assert.Equal(HttpStatusCode.Redirect, submitted.StatusCode);
        var route = submitted.Headers.Location!.AbsolutePathOrOriginal();
        JobProgress? progress = null;
        for (var attempt = 0; attempt < 50 && progress is not { Finished: true }; attempt++)
        {
            progress = await admin.GetFromJsonAsync<JobProgress>(route + "/progress");
            if (progress is not { Finished: true }) await Task.Delay(100);
        }
        Assert.Equal("Completed", progress?.Status);
        Assert.Equal(2, progress?.Completed);
        var report = await admin.GetFromJsonAsync<ExperimentReport>(route + "/export?format=json");
        Assert.Equal(8, report?.Measurements.Count);
        Assert.All(report!.Measurements, item => Assert.True(item.Success));
        Assert.All(report.Measurements.Where(item => item.Operation is "Download" or "Read"), row => Assert.True(row.Integrity));
        Assert.Equal(2, _cloud.Deleted.Count);
        Assert.All(_cloud.Deleted, key => Assert.Contains("/_experiments/", key));
        Assert.EndsWith(fixture, Assert.Single(_cloud.Objects).Key.Key);
        Assert.Empty(Directory.EnumerateFiles(Path.Combine(_data.FullName, "local")));
        Assert.Contains("Mean throughput by file size", await admin.GetStringAsync(route));
        Assert.Contains("run_id,bucket,execution", await admin.GetStringAsync(route + "/export?format=csv"));
    }

    [Fact]
    public async Task SecurityModuleRecordsExecutedValidatorsAndSkipsUnavailableCloudCases()
    {
        using var admin = Client();
        using var login = await Login(admin, "admin@example.test");
        var form = await admin.GetStringAsync("/Security");
        using var submitted = await admin.PostAsync("/Security", new FormUrlEncodedContent(new Dictionary<string, string>
            { ["__RequestVerificationToken"] = TokenFrom(form) }));
        Assert.Equal(HttpStatusCode.Redirect, submitted.StatusCode);
        var route = submitted.Headers.Location!.AbsolutePathOrOriginal();
        JobProgress? progress = null;
        for (var attempt = 0; attempt < 50 && progress is not { Finished: true }; attempt++)
        {
            progress = await admin.GetFromJsonAsync<JobProgress>(route + "/progress");
            if (progress is not { Finished: true }) await Task.Delay(100);
        }
        Assert.Equal("Completed", progress?.Status);
        var report = await _app.Services.GetRequiredService<ExperimentHistory>().GetAsync(progress!.Id, CancellationToken.None);
        Assert.Equal(20, report?.Checks.Count);
        Assert.Equal(4, report!.Checks.Count(result => result.Status == "Pass"));
        Assert.Equal(16, report.Checks.Count(result => result.Status == "Skipped"));
        Assert.Empty(_cloud.Objects);
        Assert.Contains("Executed pass rate", await admin.GetStringAsync(route));
    }

    [Fact]
    public async Task SupabaseErrorsExposeOnlySanitizedDetails()
    {
        using var response = new HttpResponseMessage(HttpStatusCode.BadRequest)
        {
            Content = new StringContent("{\"statusCode\":\"403\",\"message\":\"a provider-only detail\"}",
                System.Text.Encoding.UTF8, "application/json")
        };
        var error = await Assert.ThrowsAsync<AppException>(() => SupabaseClient.EnsureAsync(response, CancellationToken.None));
        Assert.Equal(403, error.Status);
        Assert.DoesNotContain("provider-only", error.Message);
    }

    private HttpClient Client()
    {
        var handler = new SocketsHttpHandler { AllowAutoRedirect = false, UseProxy = false };
        var trust = new X509ChainPolicy
        {
            TrustMode = X509ChainTrustMode.CustomRootTrust,
            RevocationMode = X509RevocationMode.NoCheck
        };
        trust.CustomTrustStore.Add(_certificate);
        handler.SslOptions.CertificateChainPolicy = trust;
        return new HttpClient(handler) { BaseAddress = _origin, Timeout = TimeSpan.FromSeconds(15) };
    }

    private static async Task<HttpResponseMessage> Login(HttpClient browser, string email)
    {
        var form = await browser.GetStringAsync("/Account/Login");
        var response = await browser.PostAsync("/Account/Login", new FormUrlEncodedContent(new Dictionary<string, string>
        {
            ["__RequestVerificationToken"] = TokenFrom(form), ["Email"] = email, ["Password"] = "fixture-password"
        }));
        Assert.Equal(HttpStatusCode.Redirect, response.StatusCode);
        return response;
    }

    private static string TokenFrom(string html)
    {
        var match = Regex.Match(html, "name=\"__RequestVerificationToken\"[^>]+value=\"([^\"]+)\"");
        Assert.True(match.Success);
        return WebUtility.HtmlDecode(match.Groups[1].Value);
    }

    private static async Task<HttpResponseMessage> Upload(HttpClient client, string name, string mime, string body)
    {
        using var files = new MultipartFormDataContent();
        files.Add(new StringContent(body, System.Text.Encoding.UTF8, mime), "file", name);
        return await client.PostAsync("/api/storage/private-files/upload", files);
    }

    private static X509Certificate2 CreateCertificate()
    {
        using var rsa = RSA.Create(2048);
        var request = new CertificateRequest("CN=CloudLab Integration Test", rsa, HashAlgorithmName.SHA256, RSASignaturePadding.Pkcs1);
        var names = new SubjectAlternativeNameBuilder();
        names.AddIpAddress(IPAddress.Loopback);
        request.CertificateExtensions.Add(names.Build());
        request.CertificateExtensions.Add(new X509BasicConstraintsExtension(false, false, 0, true));
        request.CertificateExtensions.Add(new X509KeyUsageExtension(X509KeyUsageFlags.DigitalSignature | X509KeyUsageFlags.KeyEncipherment, true));
        request.CertificateExtensions.Add(new X509EnhancedKeyUsageExtension(new OidCollection { new("1.3.6.1.5.5.7.3.1") }, true));
        using var generated = request.CreateSelfSigned(DateTimeOffset.UtcNow.AddMinutes(-5), DateTimeOffset.UtcNow.AddDays(1));
        return X509CertificateLoader.LoadPkcs12(generated.Export(X509ContentType.Pfx), null, X509KeyStorageFlags.UserKeySet);
    }

    public async Task DisposeAsync()
    {
        if (_app is not null) await _app.DisposeAsync();
        _certificate.Dispose();
        _cloud.Dispose();
        _data.Delete(true);
    }
}

internal static class TestUri
{
    internal static string AbsolutePathOrOriginal(this Uri uri) => uri.IsAbsoluteUri ? uri.AbsolutePath : uri.OriginalString;
}
