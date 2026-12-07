using System.Globalization;

namespace CloudStorageSystem;

public static class Display
{
    public static string Bytes(long number) => number switch
    {
        >= 1024 * 1024 => $"{number / 1048576d:N2} MiB",
        >= 1024 => $"{number / 1024d:N1} KiB",
        _ => $"{number:N0} B"
    };

    public static string Number(double? value) => value is double number ? number.ToString("0.00", CultureInfo.InvariantCulture) : "—";
    public static string Time(DateTimeOffset value) => value.ToUniversalTime().ToString("dd MMM yyyy, HH:mm 'UTC'", CultureInfo.InvariantCulture);
}
