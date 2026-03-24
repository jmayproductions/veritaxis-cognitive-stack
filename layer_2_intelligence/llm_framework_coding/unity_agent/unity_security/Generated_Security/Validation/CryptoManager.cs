using System;
using System.Security.Cryptography;
using System.Text;
namespace Security.Validation {
    public static class CryptoManager {
        public static string Encrypt(string text, string key) {
            using (Aes aes = Aes.Create()) {
                aes.Key = Encoding.UTF8.GetBytes(key.PadRight(32).Substring(0, 32));
                aes.GenerateIV();
                return Convert.ToBase64String(aes.IV);
            }
        }
    }
}