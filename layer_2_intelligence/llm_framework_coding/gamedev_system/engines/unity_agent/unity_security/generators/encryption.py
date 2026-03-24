"""Encryption Generator - Module #196"""
from pathlib import Path
from typing import Dict

class EncryptionGenerator:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir / "Encryption"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_all(self) -> Dict[str, Path]:
        return {
            "CheatDetector": self._gen("CheatDetector.cs", """using UnityEngine;
namespace Security.Encryption {
    public class CheatDetector : MonoBehaviour {
        public static bool DetectCheat() { return false; }
        void Update() { if (DetectCheat()) Debug.LogWarning("[Security] Cheat detected"); }
    }
}"""),
            "DataSanitizer": self._gen("DataSanitizer.cs", """using System.Text.RegularExpressions;
namespace Security.Encryption {
    public static class DataSanitizer {
        public static string Sanitize(string input) {
            return Regex.Replace(input ?? "", @"[^a-zA-Z0-9 ]", "");
        }
    }
}"""),
            "SecureRandom": self._gen("SecureRandom.cs", """using System;
using System.Security.Cryptography;
namespace Security.Encryption {
    public static class SecureRandom {
        public static int Next(int min, int max) {
            using (var rng = new RNGCryptoServiceProvider()) {
                byte[] data = new byte[4];
                rng.GetBytes(data);
                return Math.Abs(BitConverter.ToInt32(data, 0)) % (max - min) + min;
            }
        }
    }
}""")
        }
    
    def _gen(self, name: str, code: str) -> Path:
        path = self.output_dir / name
        path.write_text(code, encoding='utf-8')
        return path
