using System.Text.RegularExpressions;
namespace Security.Encryption {
    public static class DataSanitizer {
        public static string Sanitize(string input) {
            return Regex.Replace(input ?? "", @"[^a-zA-Z0-9 ]", "");
        }
    }
}