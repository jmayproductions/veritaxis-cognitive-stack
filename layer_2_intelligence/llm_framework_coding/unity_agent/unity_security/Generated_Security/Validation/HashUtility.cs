using System;
using System.Security.Cryptography;
using System.Text;
namespace Security.Validation {
    public static class HashUtility {
        public static string ComputeSHA256(string input) {
            using (var sha = SHA256.Create()) {
                byte[] hash = sha.ComputeHash(Encoding.UTF8.GetBytes(input));
                return BitConverter.ToString(hash).Replace("-", "");
            }
        }
    }
}