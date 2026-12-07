using System.Text;
using System.Text.Json;
using CloudStorageSystem;
using Xunit;

namespace CloudStorageSystem.Tests;

public sealed class UnitTests
{
    [Theory]
    [InlineData("fixture.exe", "application/octet-stream", "stuff", 5, 415)]
    [InlineData("fixture.json", "text/html", "{}", 2, 415)]
    [InlineData("fixture.json", "application/json", "{broken}", 8, 415)]
    [InlineData("fixture.png", "image/png", "{\"bad\":true}", 12, 415)]
    [InlineData("fixture.pdf", "application/pdf", "html", 4, 415)]
    [InlineData("fixture.jpg", "image/jpeg", "jpg", 3, 415)]
    [InlineData("fixture.json", "application/json", "", 0, 400)]
    [InlineData("fixture.json", "application/json", "{}", 10485761, 413)]
    public async Task UploadValidationRejectsInvalidInput(string name, string mime, string bytes, long length, int expected)
    {
        await using var stream = new MemoryStream(Encoding.UTF8.GetBytes(bytes));
        var error = await Assert.ThrowsAsync<AppException>(() => FileRules.ValidateAsync(stream, name, mime, length,
            new StorageOptions(), CancellationToken.None));
        Assert.Equal(expected, error.Status);
    }

    [Theory]
    [InlineData("file.png", "image/png", "89504E470D0A1A0A00", "images")]
    [InlineData("file.JPG", "image/jpeg", "FFD8FF01", "images")]
    [InlineData("file.pdf", "application/pdf", "255044462D31", "documents")]
    [InlineData("file.json", "application/octet-stream", "7B7D", "data")]
    public async Task UploadValidationAcceptsSupportedContentAndRewinds(string filename, string mime, string hex, string category)
    {
        var bytes = Convert.FromHexString(hex);
        await using var stream = new MemoryStream(bytes);
        var file = await FileRules.ValidateAsync(stream, filename, mime, bytes.Length, new StorageOptions(), CancellationToken.None);
        Assert.Equal(category, file.Format.Category);
        Assert.Equal(0, stream.Position);
    }

    [Fact]
    public void KeysAreUniqueSafeScopedAndRetainTheFilename()
    {
        var user = Guid.NewGuid();
        const string name = "Đại học files.json";
        var file = new ValidatedFile(FileRules.DisplayName("..\\..\\folder/" + name), FileRules.Formats[".json"], 10);
        var key = FileRules.NewKey(user, file);
        Assert.NotEqual(key, FileRules.NewKey(user, file));
        Assert.StartsWith($"{user:D}/data/", key);
        Assert.Equal(name, FileRules.NameFromKey(key));
        FileRules.DemandOwnedKey(user, key);
        Assert.Equal(403, Assert.Throws<AppException>(() => FileRules.DemandOwnedKey(Guid.NewGuid(), key)).Status);
        var run = Guid.NewGuid();
        var temporary = FileRules.NewKey(user, file, run);
        Assert.Throws<AppException>(() => FileRules.DemandOwnedKey(user, temporary));
        FileRules.DemandOwnedKey(user, temporary, run);
    }

    [Theory]
    [InlineData("../private.json")]
    [InlineData("%2e%2e/private.json")]
    [InlineData("nested\\private.json")]
    [InlineData("/private.json")]
    public void KeyValidationDeniesNavigation(string suffix)
    {
        var id = Guid.NewGuid();
        var error = Assert.Throws<AppException>(() => FileRules.DemandOwnedKey(id, $"{id:D}/data/{suffix}"));
        Assert.Equal(400, error.Status);
    }

    [Fact]
    public async Task Sha256MatchesKnownDigestAndStreamDigest()
    {
        var input = "abc"u8.ToArray();
        const string expected = "BA7816BF8F01CFEA414140DE5DAE2223B00361A396177A9CB410FF61F20015AD";
        Assert.Equal(expected, Convert.ToHexString(Integrity.Hash(input)));
        await using var stream = new MemoryStream(input);
        Assert.Equal(expected, Convert.ToHexString(await Integrity.HashAsync(stream, CancellationToken.None)));
    }

    [Fact]
    public void MetricsUseSuccessfulLatenciesNearestRankAndSeparateIntegrity()
    {
        var rows = new[]
        {
            new Measurement("Cloud", "Download", 1024, 1, 100, true, null, true, null),
            new Measurement("Cloud", "Download", 1024, 2, 200, true, null, false, null),
            new Measurement("Cloud", "Download", 1024, 3, 300, true, null, true, null),
            new Measurement("Cloud", "Download", 1024, 4, 900, false, 503, null, null),
            new Measurement("Cloud", "Stage", 1024, 1, 900, true, null, null, null)
        };
        var metric = Assert.Single(BenchmarkMath.Aggregate(rows));
        Assert.Equal(200, metric.Mean);
        Assert.Equal(200, metric.Median);
        Assert.Equal(300, metric.P95);
        Assert.Equal(100, metric.StandardDeviation);
        Assert.Equal(100, metric.Minimum);
        Assert.Equal(300, metric.Maximum);
        Assert.Equal(6.1111, metric.Throughput!.Value, 4);
        Assert.Equal(75, metric.SuccessRate);
        Assert.Equal(66.67, metric.IntegrityRate!.Value, 2);
        Assert.Null(BenchmarkMath.Summarize("Cloud", "Download", 1024, [rows[0]]).StandardDeviation);
    }

    [Fact]
    public void BenchmarkFixtureHasExactlyTheRequestedSizeAndParses()
    {
        var payload = BenchmarkService.Fixture(10240);
        Assert.Equal(10240, payload.Length);
        using var parsed = JsonDocument.Parse(payload);
        Assert.Equal(10229, parsed.RootElement.GetProperty("data").GetString()!.Length);
        Assert.Equal(payload, BenchmarkService.Fixture(10240));
    }

    [Fact]
    public void BrowserSessionsSeparateTokensAndRestrictRecoveryRoles()
    {
        var sessions = new BrowserSessions();
        var first = NewSession("access-A");
        var second = NewSession("access-B");
        var a = sessions.Create(first, BrowserSessions.Interactive);
        var b = sessions.Create(second, BrowserSessions.Recovery);
        Assert.NotEqual(a.Id, b.Id);
        Assert.Equal("access-A", sessions.Get(a.Id)?.Session.AccessToken);
        Assert.Equal("access-B", sessions.Get(b.Id)?.Session.AccessToken);
        Assert.False(BrowserSessions.Principal(b.Id, second.User.Id, BrowserSessions.Recovery, true).IsInRole("Administrator"));
        sessions.Remove(a.Id);
        Assert.Null(sessions.Get(a.Id));
        Assert.NotNull(sessions.Get(b.Id));
    }

    private static AuthSession NewSession(string token) => new(token, "refresh-" + token, DateTimeOffset.UtcNow.AddHours(1),
        new UserAccount(Guid.NewGuid(), null, false, null, default, default));
}
