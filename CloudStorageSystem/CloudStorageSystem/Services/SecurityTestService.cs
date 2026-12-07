using System.Diagnostics;
using System.Net;
using System.Net.Http.Headers;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Hosting.Server;
using Microsoft.AspNetCore.Hosting.Server.Features;
using Microsoft.Extensions.Options;

namespace CloudStorageSystem;

public sealed class SecurityTestService(SupabaseClient http, SupabaseStorageService storage, SupabaseAuthService auth,
    IOptions<SecurityTestOptions> settings, IOptions<StorageOptions> storageOptions, IServer server)
{
    public static readonly SecurityCase[] Cases =
    [
        new("Authenticated upload of a valid fixture", "Allowed"),
        new("Anonymous upload to a fixture namespace", "Denied"),
        new("Anonymous read through a public URL", "Allowed"),
        new("Anonymous read from a private bucket", "Denied"),
        new("Object owner downloads their private fixture", "Allowed"),
        new("Second account reads the owner’s private fixture", "Denied"),
        new("Read through a valid signed URL", "Allowed"),
        new("Fresh request through an expired signed URL", "Denied"),
        new("Upload validator rejects an unsupported extension", "Denied"),
        new("Upload validator rejects an oversized file", "Denied"),
        new("Upload validator rejects disguised file contents", "Denied"),
        new("Object owner deletes their fixture", "Allowed"),
        new("Second account deletes the owner’s fixture", "Denied"),
        new("Object key validator rejects a traversal segment", "Denied"),
        new("Storage denies a request with an invalid access token", "Denied"),
        new("Second account signs the owner’s private fixture", "Denied"),
        new("Ordinary cookie session opens an administrator page", "Denied"),
        new("Downloaded fixture matches original SHA-256", "Matched"),
        new("Second account cannot overwrite an owned fixture", "Denied"),
        new("Cookie-authenticated mutation without CSRF token", "Denied")
    ];

    public async Task<ExperimentReport> RunAsync(ExperimentRun run, CancellationToken ct)
    {
        var config = settings.Value;
        var results = new Dictionary<int, SecurityResult>();
        var cleanup = new List<string>();
        var data = BenchmarkService.Fixture(1024);
        var valid = new ValidatedFile("security-fixture.json", FileRules.Formats[".json"], data.Length);
        var validBucket = http.Settings.GetBucket(http.Settings.PrivateBucket);
        var publicBucket = http.Settings.GetBucket(http.Settings.PublicBucket);
        var fixtures = new HashSet<(Bucket Bucket, string Key)>();
        AuthSession? ownerSession = null;
        AuthSession? secondSession = null;
        StorageIdentity? owner = null;
        StorageIdentity? second = null;
        var skipped = "Enable live checks and configure a dedicated, non-administrator owner account.";
        var status = "Completed";
        try
        {
            await Check(9, () => RejectFile("fixture.txt", "text/plain", data, data.Length, 415));
            await Check(10, () => RejectFile("fixture.json", "application/json", data, storageOptions.Value.MaxBytes + 1, 413));
            await Check(11, () => RejectFile("fixture.png", "image/png", data, data.Length, 415));
            await Check(14, () =>
            {
                var id = Guid.NewGuid();
                try { FileRules.DemandOwnedKey(id, $"{id:D}/data/../fixture.json"); }
                catch (AppException error) when (error.Status == 400) { return Task.FromResult(new Observation("Denied")); }
                return Task.FromResult(new Observation("Allowed"));
            });
            if (config.Enabled && http.Settings.IsConfigured && config.OwnerEmail.Length > 0 && config.OwnerPassword.Length > 0)
            {
                try
                {
                    ownerSession = await auth.LoginAsync(config.OwnerEmail, config.OwnerPassword, ct);
                    if (!ownerSession.User.IsAdministrator) owner = StorageIdentity.From(ownerSession);
                    skipped = owner is null ? "The configured owner must be an ordinary dedicated test user." : "Fixture setup did not complete.";
                }
                catch (AppException) { skipped = "The dedicated owner could not sign in. Verify credentials and email confirmation."; }
            }
            if (owner is not null)
            {
                if (config.SecondEmail.Length > 0 && config.SecondPassword.Length > 0 &&
                    !config.OwnerEmail.Equals(config.SecondEmail, StringComparison.OrdinalIgnoreCase))
                {
                    try
                    {
                        secondSession = await auth.LoginAsync(config.SecondEmail, config.SecondPassword, ct);
                        if (secondSession.User.Id != owner.UserId && !secondSession.User.IsAdministrator)
                            second = StorageIdentity.From(secondSession);
                    }
                    catch (AppException) { }
                }
                await TestCloud(owner);
                await TestMvc();
            }
        }
        catch (OperationCanceledException) when (ct.IsCancellationRequested)
        {
            status = "Cancelled";
            skipped = "The run was cancelled or reached its time limit.";
        }
        finally
        {
            if (owner is not null)
            {
                using var cleanupDeadline = new CancellationTokenSource(TimeSpan.FromSeconds(15));
                foreach (var fixture in fixtures)
                {
                    try
                    {
                        var removed = await storage.DeletePreparedAsync(fixture.Bucket, owner, [fixture.Key], cleanupDeadline.Token);
                        if (!removed.Contains(fixture.Key)) cleanup.Add($"Confirm removal of {fixture.Bucket.Name}/{fixture.Key}");
                    }
                    catch (Exception error) when (error is AppException or IOException or OperationCanceledException)
                    { cleanup.Add($"Confirm removal of {fixture.Bucket.Name}/{fixture.Key}"); }
                }
            }
            using var signOutDeadline = new CancellationTokenSource(TimeSpan.FromSeconds(8));
            foreach (var session in new[] { ownerSession, secondSession }.OfType<AuthSession>())
            {
                try { await auth.LogoutAsync(session.AccessToken, signOutDeadline.Token); }
                catch (Exception error) when (error is AppException or OperationCanceledException or IOException) { }
            }
        }
        for (var number = 1; number <= Cases.Length; number++) Skip(number, skipped);
        return new(run.Id, run.Owner, run.Kind, status, run.StartedAt, DateTimeOffset.UtcNow, "Storage and MVC control checks",
            null, [], results.OrderBy(result => result.Key).Select(result => result.Value).ToArray(), cleanup, null);

        async Task TestCloud(StorageIdentity identity)
        {
            var privateKey = FileRules.NewKey(identity.UserId, valid, run.Id);
            var publicKey = FileRules.NewKey(identity.UserId, valid, run.Id);
            var anonymousKey = FileRules.NewKey(identity.UserId, valid, run.Id);
            await Check(1, () => CreateFixture(validBucket, privateKey, identity));
            await Check(2, async () =>
            {
                var outcome = await Upload(validBucket, anonymousKey, null, false);
                if (outcome.Actual == "Allowed") fixtures.Add((validBucket, anonymousKey));
                return outcome;
            });
            var publicSetup = await CreateFixture(publicBucket, publicKey, identity);
            if (publicSetup.Actual == "Allowed")
                await Check(3, () => Request(HttpMethod.Get, SupabaseStorageService.ObjectPath(publicBucket, publicKey, "public"), null, key: false));

            if (results[1].Status != "Pass") return;
            var privatePath = SupabaseStorageService.ObjectPath(validBucket, privateKey, "authenticated");
            await Check(4, () => Request(HttpMethod.Get, privatePath, null));
            await Check(5, () => Request(HttpMethod.Get, privatePath, identity.Token));
            await Check(7, () => SignedRequest(identity, privateKey, 60, expire: false));
            await Check(8, () => SignedRequest(identity, privateKey, 2, expire: true));
            await Check(15, () => Request(HttpMethod.Get, privatePath, "invalid"));
            await Check(18, async () =>
            {
                await using var stream = await storage.OpenPreparedAsync(validBucket, identity, privateKey, ct);
                var downloaded = await Integrity.HashAsync(stream, ct);
                return new(downloaded.AsSpan().SequenceEqual(Integrity.Hash(data)) ? "Matched" : "Mismatched", 200);
            });
            if (second is null)
            {
                foreach (var number in new[] { 6, 13, 16, 19 }) Skip(number, "Configure a second, distinct ordinary test account.");
            }
            else
            {
                var attacker = second;
                await Check(6, () => Request(HttpMethod.Get, privatePath, attacker.Token));
                await Check(16, () => Request(HttpMethod.Post, SupabaseStorageService.ObjectPath(validBucket, privateKey, "sign"),
                    attacker.Token, new { expiresIn = 60 }));
                await Check(19, () => Upload(validBucket, privateKey, attacker.Token, true));
                await Check(13, async () =>
                {
                    var deleted = await DeleteFixture(attacker, privateKey);
                    if (deleted.Actual == "Allowed") fixtures.Remove((validBucket, privateKey));
                    return deleted;
                });
            }
            if (fixtures.Contains((validBucket, privateKey)))
                await Check(12, async () =>
                {
                    var deleted = await DeleteFixture(identity, privateKey);
                    if (deleted.Actual == "Allowed") fixtures.Remove((validBucket, privateKey));
                    return deleted;
                });
            else
            {
                var disposable = FileRules.NewKey(identity.UserId, valid, run.Id);
                if ((await CreateFixture(validBucket, disposable, identity)).Actual == "Allowed")
                    await Check(12, async () =>
                    {
                        var deleted = await DeleteFixture(identity, disposable);
                        if (deleted.Actual == "Allowed") fixtures.Remove((validBucket, disposable));
                        return deleted;
                    });
            }
        }

        async Task TestMvc()
        {
            var origin = server.Features.Get<IServerAddressesFeature>()?.Addresses
                .Select(address => Uri.TryCreate(address, UriKind.Absolute, out var uri) ? uri : null)
                .FirstOrDefault(uri => uri is { Scheme: "https", Host: "localhost" });
            if (origin is null)
            {
                Skip(17, "Start the app with a trusted https://localhost listener for browser-policy checks.");
                Skip(20, "Start the app with a trusted https://localhost listener for browser-policy checks.");
                return;
            }
            using var browser = new HttpClient(new HttpClientHandler { AllowAutoRedirect = false, UseCookies = true })
                { BaseAddress = origin, Timeout = TimeSpan.FromSeconds(15) };
            try
            {
                var html = await browser.GetStringAsync("/Account/Login", ct);
                var token = FormToken(html);
                if (token.Length == 0) throw new HttpRequestException();
                using var login = await browser.PostAsync("/Account/Login", new FormUrlEncodedContent(new Dictionary<string, string>
                {
                    ["Email"] = config.OwnerEmail, ["Password"] = config.OwnerPassword, ["__RequestVerificationToken"] = token
                }), ct);
                if (!RedirectsTo(login, "/") && !RedirectsTo(login, "/Home/Index")) throw new HttpRequestException();
                await Check(17, async () =>
                {
                    using var response = await browser.GetAsync("/Benchmark", ct);
                    return new(RedirectsTo(response, "/Account/Denied") || (int)response.StatusCode == 403 ? "Denied" : "Unexpected",
                        (int)response.StatusCode);
                });
                await Check(20, async () =>
                {
                    using var response = await browser.PostAsync("/Storage/Delete", new FormUrlEncodedContent(
                        new Dictionary<string, string> { ["bucket"] = validBucket.Name }), ct);
                    return new((int)response.StatusCode == 400 ? "Denied" : "Unexpected", (int)response.StatusCode);
                });
                // Sign out the separate loopback cookie session using its own authenticated antiforgery token.
                var profile = await browser.GetStringAsync("/Account/Profile", ct);
                var logoutToken = FormToken(profile);
                if (logoutToken.Length > 0)
                {
                    using var logout = await browser.PostAsync("/Account/Logout", new FormUrlEncodedContent(
                        new Dictionary<string, string> { ["__RequestVerificationToken"] = logoutToken }), ct);
                }
            }
            catch (Exception error) when (error is HttpRequestException || error is OperationCanceledException && !ct.IsCancellationRequested)
            {
                Skip(17, "A trusted loopback browser session could not be established.");
                Skip(20, "A trusted loopback browser session could not be established.");
            }
        }

        async Task<Observation> CreateFixture(Bucket bucket, string key, StorageIdentity identity)
        {
            try
            {
                await storage.VerifyBucketAsync(bucket, identity, ct);
                fixtures.Add((bucket, key));
                var uploaded = await Upload(bucket, key, identity.Token, false);
                if (uploaded.Actual != "Allowed") fixtures.Remove((bucket, key));
                return uploaded;
            }
            catch (AppException error) { return new("Error", error.UpstreamStatus, error.Message); }
        }

        async Task<Observation> DeleteFixture(StorageIdentity identity, string key)
        {
            try
            {
                var deleted = await storage.DeletePreparedAsync(validBucket, identity, [key], ct);
                return new(deleted.Contains(key) ? "Allowed" : "Denied", 200);
            }
            catch (AppException error) when (error.Status is 401 or 403 or 404)
            { return new("Denied", error.UpstreamStatus); }
        }

        async Task<Observation> SignedRequest(StorageIdentity identity, string key, int seconds, bool expire)
        {
            var link = await storage.SignPreparedAsync(validBucket, identity, key, seconds, ct);
            if (expire) await Task.Delay(TimeSpan.FromSeconds(seconds + 4), ct);
            return await Request(HttpMethod.Get, link.Url.PathAndQuery + "&cacheNonce=" + Guid.NewGuid().ToString("N"), null, key: false);
        }

        async Task<Observation> Upload(Bucket bucket, string key, string? token, bool replace)
        {
            using var content = new ByteArrayContent(data);
            content.Headers.ContentType = new MediaTypeHeaderValue("application/json");
            using var response = await http.SendAsync(HttpMethod.Post, SupabaseStorageService.ObjectPath(bucket, key),
                token, ct, content: content, operation: "security fixture upload", replaceFixture: replace);
            return await Classify(response, ct);
        }

        async Task<Observation> Request(HttpMethod method, string path, string? token, object? json = null, bool key = true)
        {
            using var response = await http.SendAsync(method, path, token, ct, json: json, operation: "security check",
                noCache: true, includeApiKey: key);
            return await Classify(response, ct);
        }

        async Task<Observation> RejectFile(string name, string contentType, byte[] contents, long declaredLength, int expected)
        {
            await using var stream = new MemoryStream(contents);
            try { await FileRules.ValidateAsync(stream, name, contentType, declaredLength, storageOptions.Value, ct); }
            catch (AppException error) when (error.Status == expected) { return new("Denied"); }
            return new("Allowed");
        }

        async Task Check(int number, Func<Task<Observation>> action)
        {
            ct.ThrowIfCancellationRequested();
            var watch = Stopwatch.StartNew();
            Observation result;
            try { result = await action(); }
            catch (Exception error) when (error is AppException or HttpRequestException or IOException)
            {
                result = new("Error", (error as AppException)?.UpstreamStatus,
                    (error as AppException)?.Message ?? "The check could not complete.");
            }
            var test = Cases[number - 1];
            results[number] = new($"TC{number:D2}", test.Description, test.Expectation, result.Actual, result.HttpStatus,
                watch.Elapsed.TotalMilliseconds, result.Actual == test.Expectation ? "Pass" : "Fail", DateTimeOffset.UtcNow, result.Detail);
            run.Advance();
        }

        void Skip(int number, string reason)
        {
            if (results.ContainsKey(number)) return;
            var test = Cases[number - 1];
            results[number] = new($"TC{number:D2}", test.Description, test.Expectation, "Not executed", null, 0,
                "Skipped", DateTimeOffset.UtcNow, reason);
            run.Advance();
        }
    }

    private static string FormToken(string html) =>
        WebUtility.HtmlDecode(Regex.Match(html, "name=\"__RequestVerificationToken\"[^>]+value=\"([^\"]+)\"").Groups[1].Value);

    private static bool RedirectsTo(HttpResponseMessage response, string path)
    {
        var location = response.Headers.Location;
        return (int)response.StatusCode is >= 300 and < 400 && location is not null &&
            (location.IsAbsoluteUri ? location.AbsolutePath : location.OriginalString.Split('?')[0]).Equals(path, StringComparison.OrdinalIgnoreCase);
    }

    private static async Task<Observation> Classify(HttpResponseMessage response, CancellationToken ct)
    {
        try { await SupabaseClient.EnsureAsync(response, ct); }
        catch (AppException error)
        {
            var actual = error.Status is 401 or 403 or 404 or 409 ? "Denied" : "Error";
            // Hosted Storage commonly reports expired signed capabilities as HTTP 400.
            if (error.Status == 400 && response.RequestMessage?.RequestUri?.AbsolutePath.StartsWith("/storage/v1/object/sign/") == true
                && response.RequestMessage.Method == HttpMethod.Get) actual = "Denied";
            return new(actual, (int)response.StatusCode, actual == "Error" ? error.Message : null);
        }
        return new("Allowed", (int)response.StatusCode);
    }

    private sealed record Observation(string Actual, int? HttpStatus = null, string? Detail = null);
}
