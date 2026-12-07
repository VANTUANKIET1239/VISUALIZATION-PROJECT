using CloudStorageSystem;
using Microsoft.Extensions.Logging.Abstractions;
using Microsoft.Extensions.Options;
using Xunit;

namespace CloudStorageSystem.Tests;

public sealed class LiveFactAttribute : FactAttribute
{
    public LiveFactAttribute()
    {
        if (Environment.GetEnvironmentVariable("CLOUDLAB_LIVE_TESTS") != "1")
            Skip = "Set CLOUDLAB_LIVE_TESTS=1 and configure a dedicated test account to opt in.";
    }
}

public sealed class LiveStorageTests
{
    [LiveFact, Trait("Category", "Live")]
    public async Task ExistingBucketsAcceptAnOwnedFixtureAndPreserveItsHash()
    {
        var settings = new SupabaseOptions
        {
            Url = Required("Supabase__Url"), PublishableKey = Required("Supabase__PublishableKey"),
            PublicBucket = Environment.GetEnvironmentVariable("Supabase__PublicBucket") ?? "public-files",
            PrivateBucket = Environment.GetEnvironmentVariable("Supabase__PrivateBucket") ?? "private-files"
        };
        Assert.True(settings.IsValid(), "Configure an HTTPS origin, a publishable key, and distinct existing bucket IDs.");
        using var factory = new LiveFactory();
        var transport = new SupabaseClient(factory, Options.Create(settings), NullLogger<SupabaseClient>.Instance);
        var storage = new SupabaseStorageService(transport, Options.Create(new StorageOptions()), NullLogger<SupabaseStorageService>.Instance);
        var auth = new SupabaseAuthService(transport);
        using var deadline = new CancellationTokenSource(TimeSpan.FromSeconds(60));
        var ct = deadline.Token;
        var session = await auth.LoginAsync(Required("SecurityTests__OwnerEmail"), Required("SecurityTests__OwnerPassword"), ct);
        Assert.False(session.User.IsAdministrator, "Use a dedicated ordinary test account.");
        var identity = StorageIdentity.From(session);
        var bucket = settings.GetBucket(settings.PrivateBucket);
        var bytes = BenchmarkService.Fixture(1024);
        var run = Guid.NewGuid();
        var key = FileRules.NewKey(identity.UserId, new("live-fixture.json", FileRules.Formats[".json"], bytes.Length), run);
        var uploaded = false;
        try
        {
            foreach (var item in settings.Buckets)
                Assert.True((await storage.InspectAsync(item.Name, identity, ct)).Status.Connected, $"Check access to {item.Name}.");
            await storage.UploadPreparedAsync(bucket, identity, key, "application/json", bytes.Length, new MemoryStream(bytes), ct);
            uploaded = true;
            await using var data = await storage.OpenPreparedAsync(bucket, identity, key, ct);
            Assert.Equal(Integrity.Hash(bytes), await Integrity.HashAsync(data, ct));
            var signed = await storage.SignPreparedAsync(bucket, identity, key, 60, ct);
            Assert.Equal("https", signed.Url.Scheme);
            using var response = await transport.SendAsync(HttpMethod.Get, signed.Url.PathAndQuery, null, ct,
                operation: "live test signed fixture read", includeApiKey: false);
            Assert.True(response.IsSuccessStatusCode);
        }
        finally
        {
            using var cleanup = new CancellationTokenSource(TimeSpan.FromSeconds(15));
            try
            {
                if (uploaded)
                    Assert.Contains(key, await storage.DeletePreparedAsync(bucket, identity, [key], cleanup.Token));
            }
            finally { await auth.LogoutAsync(session.AccessToken, cleanup.Token); }
        }
    }

    private static string Required(string name) => Environment.GetEnvironmentVariable(name) is { Length: > 0 } value
        ? value : throw new InvalidOperationException($"Missing live test setting {name}.");

    private sealed class LiveFactory : IHttpClientFactory, IDisposable
    {
        private readonly SocketsHttpHandler _handler = new() { AllowAutoRedirect = false, UseCookies = false };
        public HttpClient CreateClient(string name) => new(_handler, false) { Timeout = TimeSpan.FromSeconds(15) };
        public void Dispose() => _handler.Dispose();
    }
}
