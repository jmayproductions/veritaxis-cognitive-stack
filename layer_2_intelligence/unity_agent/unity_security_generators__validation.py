"""Validation Generator - Module #196"""
from pathlib import Path
from typing import Dict

class ValidationGenerator:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir / "Validation"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_all(self) -> Dict[str, Path]:
        return {
            "HashUtility": self._gen("HashUtility.cs", """using System;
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
}"""),
            "CryptoManager": self._gen("CryptoManager.cs", """using System;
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
}"""),
            "NetworkSecurity": self._gen("NetworkSecurity.cs", """using UnityEngine;
namespace Security.Validation {
    public class NetworkSecurity : MonoBehaviour {
        public static bool ValidatePacket(byte[] data) { return data != null && data.Length > 0; }
        public static byte[] EncryptPacket(byte[] data) { return data; }
        public static byte[] DecryptPacket(byte[] data) { return data; }
    }
}""")
        }
    
    def _gen(self, name: str, code: str) -> Path:
        path = self.output_dir / name
        path.write_text(code, encoding='utf-8')
        return path
