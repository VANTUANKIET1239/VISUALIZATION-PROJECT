using System.Buffers;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.WebUtilities;

namespace CloudStorageSystem;

public sealed record FileFormat(string Mime, string Category);
public sealed record ValidatedFile(string Filename, FileFormat Format, long Length);

public static class FileRules
{
    public static readonly IReadOnlyDictionary<string, FileFormat> Formats = new Dictionary<string, FileFormat>()
    {
        [".jpg"] = new("image/jpeg", "images"), [".jpeg"] = new("image/jpeg", "images"),
        [".png"] = new("image/png", "images"), [".pdf"] = new("application/pdf", "documents"),
        [".json"] = new("application/json", "data")
    };
    public static readonly string[] Categories = ["images", "documents", "data"];
    private static readonly Regex SafeSegment = new(@"^[A-Za-z0-9_!.*'() &$=@;:+,?-]+$", RegexOptions.CultureInvariant);
    private static readonly Regex ManagedLeaf = new(@"^[a-f0-9]{32}--.+$", RegexOptions.CultureInvariant);

    public static string DisplayName(string filename)
    {
        var name = filename.Split('/', '\\').Last().Normalize(NormalizationForm.FormC);
        var clean = new string(name.Select(character =>
            char.IsLetterOrDigit(character) || character is ' ' or '.' or '_' or '-' ? character : '_').ToArray())
            .Trim(' ', '.');
        if (clean.Length == 0) return "file";
        if (clean.Length <= 140) return clean;
        var extension = Path.GetExtension(clean);
        return clean[..130].TrimEnd() + (extension.Length <= 9 ? extension : "");
    }

    public static async Task<ValidatedFile> ValidateAsync(Stream content, string filename, string? mime,
        long length, StorageOptions options, CancellationToken cancellationToken)
    {
        if (length <= 0) throw new AppException(400, "Empty files are not supported.");
        if (length > options.MaxBytes) throw new AppException(413, $"The maximum file size is {options.MaxFileSizeMB} MiB.");
        var safe = DisplayName(filename);
        var extension = Path.GetExtension(safe).ToLowerInvariant();
        if (!options.AllowedExtensions.Contains(extension) || !Formats.TryGetValue(extension, out var format))
            throw new AppException(415, "This file extension is not accepted.");
        var mediaType = mime?.Split(';', 2)[0].Trim();
        if (!string.Equals(format.Mime, mediaType, StringComparison.OrdinalIgnoreCase) &&
            !(format.Mime == "application/json" && mediaType is "text/plain" or "application/octet-stream"))
            throw new AppException(415, "The file's content type does not match its extension.");

        if (extension == ".json")
        {
            try
            {
                using var document = await JsonDocument.ParseAsync(content, new JsonDocumentOptions { MaxDepth = 64 }, cancellationToken);
            }
            catch (JsonException) { throw new AppException(415, "The file does not contain valid UTF-8 JSON."); }
        }
        else
        {
            byte[] signature = extension switch
            {
                ".png" => [137, 80, 78, 71, 13, 10, 26, 10],
                ".pdf" => "%PDF-"u8.ToArray(),
                _ => [255, 216, 255]
            };
            var header = new byte[signature.Length];
            if (await content.ReadAtLeastAsync(header, header.Length, false, cancellationToken) != header.Length ||
                !header.AsSpan().SequenceEqual(signature) || length <= signature.Length)
                throw new AppException(415, "The file signature does not match its extension.");
        }
        content.Position = 0;
        return new(safe, format, length);
    }

    public static string NewKey(Guid user, ValidatedFile file, Guid? experiment = null)
    {
        var name = file.Filename;
        if (name.StartsWith('-') || name.Any(character => character > 127))
        {
            var extension = Path.GetExtension(name);
            var stem = Path.GetFileNameWithoutExtension(name);
            while (Encoding.UTF8.GetByteCount(stem + extension) > 100) stem = stem[..^1];
            name = "-" + WebEncoders.Base64UrlEncode(Encoding.UTF8.GetBytes(stem + extension));
        }
        return $"{user:D}/{(experiment is Guid id ? $"_experiments/{id:N}/" : "")}{file.Format.Category}/{Guid.NewGuid():N}--{name}";
    }

    public static string NameFromKey(string key)
    {
        var leaf = key.Split('/').Last();
        if (!ManagedLeaf.IsMatch(leaf)) return leaf;
        if (leaf[34] != '-') return leaf[34..];
        try { return DisplayName(Encoding.UTF8.GetString(WebEncoders.Base64UrlDecode(leaf[35..]))); }
        catch (FormatException) { return leaf; }
    }

    public static bool IsSegment(string segment) => segment.Length is > 0 and <= 180 &&
        !segment.StartsWith('.') && SafeSegment.IsMatch(segment);

    public static void DemandOwnedKey(Guid user, string key, Guid? experiment = null)
    {
        if (string.IsNullOrEmpty(key) || key.Length > 850)
            throw new AppException(400, "The object key is invalid.");
        var parts = key.Split('/');
        if (parts.Length is < 3 or > 12 || parts.Any(segment => !IsSegment(segment)))
            throw new AppException(400, "The object key is invalid.");
        if (parts[0] != user.ToString("D"))
            throw new AppException(403, "This object is outside your storage namespace.");
        var categoryIndex = experiment.HasValue ? 3 : 1;
        if (parts.Length <= categoryIndex + 1 || !Categories.Contains(parts[categoryIndex]) ||
            experiment.HasValue && (parts[1] != "_experiments" || parts[2] != experiment.Value.ToString("N")))
            throw new AppException(400, "The object key is outside the permitted categories.");
    }
}
