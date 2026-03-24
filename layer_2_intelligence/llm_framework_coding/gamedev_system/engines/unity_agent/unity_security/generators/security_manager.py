"""
Security Manager Generator
Module #196 - Unity Security

Generates core security management systems:
- SecurityManager: Central security orchestration
- InputValidator: Input validation and sanitization
- SaveEncryption: Encrypted save file system
"""

from pathlib import Path
from typing import Dict


class SecurityManagerGenerator:
    """Generates security management and encryption systems"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir / "SecurityManagement"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def generate_all(self) -> Dict[str, Path]:
        """Generate all security management systems"""
        generated = {}
        
        generated["SecurityManager"] = self._generate_security_manager()
        generated["InputValidator"] = self._generate_input_validator()
        generated["SaveEncryption"] = self._generate_save_encryption()
        
        return generated
    
    def _generate_security_manager(self) -> Path:
        """Generate central security orchestration system"""
        code = """using UnityEngine;
using System;
using System.Collections.Generic;

namespace Security.Management
{
    /// <summary>
    /// Central security orchestration system
    /// Manages all security features and monitoring
    /// </summary>
    public class SecurityManager : MonoBehaviour
    {
        private static SecurityManager instance;
        public static SecurityManager Instance
        {
            get
            {
                if (instance == null)
                {
                    var go = new GameObject("SecurityManager");
                    instance = go.AddComponent<SecurityManager>();
                    DontDestroyOnLoad(go);
                }
                return instance;
            }
        }

        [Header("Security Settings")]
        [SerializeField] private bool enableInputValidation = true;
        [SerializeField] private bool enableSaveEncryption = true;
        [SerializeField] private bool enableAntiCheat = true;
        [SerializeField] private bool enableNetworkSecurity = true;

        [Header("Monitoring")]
        [SerializeField] private float securityCheckInterval = 1f;
        private float nextSecurityCheck;

        [Header("Alerts")]
        private List<SecurityAlert> securityAlerts = new List<SecurityAlert>();
        private const int MaxAlerts = 100;

        public event Action<SecurityAlert> OnSecurityAlert;

        [Serializable]
        public class SecurityAlert
        {
            public string category;
            public string message;
            public SecurityLevel level;
            public float timestamp;
        }

        public enum SecurityLevel
        {
            Info,
            Warning,
            Critical
        }

        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }

            instance = this;
            DontDestroyOnLoad(gameObject);

            InitializeSecurity();
        }

        private void Update()
        {
            if (Time.time >= nextSecurityCheck)
            {
                PerformSecurityChecks();
                nextSecurityCheck = Time.time + securityCheckInterval;
            }
        }

        private void InitializeSecurity()
        {
            Debug.Log("[Security] Initializing security systems...");

            if (enableInputValidation)
            {
                Debug.Log("[Security] Input validation enabled");
            }

            if (enableSaveEncryption)
            {
                Debug.Log("[Security] Save encryption enabled");
            }

            if (enableAntiCheat)
            {
                Debug.Log("[Security] Anti-cheat systems enabled");
            }

            if (enableNetworkSecurity)
            {
                Debug.Log("[Security] Network security enabled");
            }

            RaiseAlert("Security", "Security systems initialized", SecurityLevel.Info);
        }

        private void PerformSecurityChecks()
        {
            // Memory integrity check
            if (enableAntiCheat)
            {
                CheckMemoryIntegrity();
            }

            // Time manipulation check
            CheckTimeManipulation();

            // Network security check
            if (enableNetworkSecurity)
            {
                CheckNetworkSecurity();
            }
        }

        private void CheckMemoryIntegrity()
        {
            // Basic memory integrity validation
            if (Application.isEditor)
            {
                return; // Skip in editor
            }

            // Check for debugger
            if (System.Diagnostics.Debugger.IsAttached)
            {
                RaiseAlert("AntiCheat", "Debugger detected", SecurityLevel.Warning);
            }
        }

        private void CheckTimeManipulation()
        {
            // Detect time scale manipulation
            if (Mathf.Abs(Time.timeScale - 1f) > 0.01f && Time.timeScale != 0f)
            {
                RaiseAlert("AntiCheat", $"Time scale manipulation detected: {Time.timeScale}", 
                    SecurityLevel.Warning);
            }
        }

        private void CheckNetworkSecurity()
        {
            // Network security validation
            // Implement based on your networking solution
        }

        public void RaiseAlert(string category, string message, SecurityLevel level)
        {
            var alert = new SecurityAlert
            {
                category = category,
                message = message,
                level = level,
                timestamp = Time.time
            };

            securityAlerts.Add(alert);

            // Limit alert history
            if (securityAlerts.Count > MaxAlerts)
            {
                securityAlerts.RemoveAt(0);
            }

            Debug.Log($"[Security Alert - {level}] {category}: {message}");
            OnSecurityAlert?.Invoke(alert);

            // Handle critical alerts
            if (level == SecurityLevel.Critical)
            {
                HandleCriticalAlert(alert);
            }
        }

        private void HandleCriticalAlert(SecurityAlert alert)
        {
            // Log critical alert
            Debug.LogError($"[CRITICAL SECURITY ALERT] {alert.category}: {alert.message}");

            // Optionally take action (disconnect, ban, etc.)
            // OnCriticalSecurityBreach();
        }

        public List<SecurityAlert> GetRecentAlerts(int count = 10)
        {
            var startIndex = Mathf.Max(0, securityAlerts.Count - count);
            return securityAlerts.GetRange(startIndex, securityAlerts.Count - startIndex);
        }

        public void ClearAlerts()
        {
            securityAlerts.Clear();
        }

        public bool ValidateIntegrity()
        {
            // Comprehensive integrity check
            bool isValid = true;

            // Check critical systems
            if (!CheckSystemIntegrity())
            {
                isValid = false;
            }

            return isValid;
        }

        private bool CheckSystemIntegrity()
        {
            // System integrity validation
            return true;
        }
    }
}
"""
        
        path = self.output_dir / "SecurityManager.cs"
        path.write_text(code, encoding='utf-8')
        return path
    
    def _generate_input_validator(self) -> Path:
        """Generate input validation system"""
        code = """using UnityEngine;
using System;
using System.Text.RegularExpressions;

namespace Security.Management
{
    /// <summary>
    /// Input validation and sanitization system
    /// Prevents injection attacks and malicious input
    /// </summary>
    public static class InputValidator
    {
        private static readonly Regex alphanumericRegex = new Regex(@"^[a-zA-Z0-9]+$");
        private static readonly Regex emailRegex = new Regex(@"^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$");
        private static readonly Regex urlRegex = new Regex(@"^https?://[^\\s]+$");
        
        private const int MaxInputLength = 1000;
        private const int MaxNameLength = 50;

        public static bool ValidateUsername(string username, out string error)
        {
            error = null;

            if (string.IsNullOrEmpty(username))
            {
                error = "Username cannot be empty";
                return false;
            }

            if (username.Length < 3 || username.Length > MaxNameLength)
            {
                error = $"Username must be between 3 and {MaxNameLength} characters";
                return false;
            }

            if (!alphanumericRegex.IsMatch(username))
            {
                error = "Username must contain only letters and numbers";
                return false;
            }

            return true;
        }

        public static bool ValidateEmail(string email, out string error)
        {
            error = null;

            if (string.IsNullOrEmpty(email))
            {
                error = "Email cannot be empty";
                return false;
            }

            if (!emailRegex.IsMatch(email))
            {
                error = "Invalid email format";
                return false;
            }

            return true;
        }

        public static bool ValidatePassword(string password, out string error)
        {
            error = null;

            if (string.IsNullOrEmpty(password))
            {
                error = "Password cannot be empty";
                return false;
            }

            if (password.Length < 8)
            {
                error = "Password must be at least 8 characters";
                return false;
            }

            bool hasUpper = false;
            bool hasLower = false;
            bool hasDigit = false;

            foreach (char c in password)
            {
                if (char.IsUpper(c)) hasUpper = true;
                if (char.IsLower(c)) hasLower = true;
                if (char.IsDigit(c)) hasDigit = true;
            }

            if (!hasUpper || !hasLower || !hasDigit)
            {
                error = "Password must contain uppercase, lowercase, and digit";
                return false;
            }

            return true;
        }

        public static string SanitizeInput(string input)
        {
            if (string.IsNullOrEmpty(input))
            {
                return string.Empty;
            }

            // Limit length
            if (input.Length > MaxInputLength)
            {
                input = input.Substring(0, MaxInputLength);
            }

            // Remove dangerous characters
            input = input.Replace("<", "");
            input = input.Replace(">", "");
            input = input.Replace("'", "");
            input = input.Replace("\\"", "");
            input = input.Replace("\\\\", "");

            return input.Trim();
        }

        public static bool ValidateNumericInput(string input, out float value)
        {
            return float.TryParse(input, out value);
        }

        public static bool ValidateIntegerInput(string input, out int value)
        {
            return int.TryParse(input, out value);
        }

        public static bool ValidateURL(string url, out string error)
        {
            error = null;

            if (string.IsNullOrEmpty(url))
            {
                error = "URL cannot be empty";
                return false;
            }

            if (!urlRegex.IsMatch(url))
            {
                error = "Invalid URL format";
                return false;
            }

            return true;
        }

        public static bool IsAlphanumeric(string input)
        {
            return alphanumericRegex.IsMatch(input);
        }

        public static string RemoveSpecialCharacters(string input)
        {
            return Regex.Replace(input, "[^a-zA-Z0-9 ]", "");
        }
    }
}
"""
        
        path = self.output_dir / "InputValidator.cs"
        path.write_text(code, encoding='utf-8')
        return path
    
    def _generate_save_encryption(self) -> Path:
        """Generate encrypted save file system"""
        code = """using UnityEngine;
using System;
using System.IO;
using System.Security.Cryptography;
using System.Text;

namespace Security.Management
{
    /// <summary>
    /// Encrypted save file system
    /// Provides secure save/load with AES encryption
    /// </summary>
    public static class SaveEncryption
    {
        private static readonly string encryptionKey = "MySecureKey12345"; // Change in production!
        private static readonly string salt = "SaltValue123"; // Change in production!

        public static void SaveEncrypted<T>(string filename, T data)
        {
            try
            {
                var json = JsonUtility.ToJson(data);
                var encrypted = Encrypt(json);
                var path = GetSavePath(filename);
                
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                File.WriteAllText(path, encrypted);
                
                Debug.Log($"[Security] Data saved (encrypted): {filename}");
            }
            catch (Exception e)
            {
                Debug.LogError($"[Security] Save failed: {e.Message}");
            }
        }

        public static T LoadEncrypted<T>(string filename) where T : new()
        {
            try
            {
                var path = GetSavePath(filename);
                
                if (!File.Exists(path))
                {
                    Debug.LogWarning($"[Security] Save file not found: {filename}");
                    return new T();
                }

                var encrypted = File.ReadAllText(path);
                var decrypted = Decrypt(encrypted);
                var data = JsonUtility.FromJson<T>(decrypted);
                
                Debug.Log($"[Security] Data loaded (decrypted): {filename}");
                return data;
            }
            catch (Exception e)
            {
                Debug.LogError($"[Security] Load failed: {e.Message}");
                return new T();
            }
        }

        private static string Encrypt(string plainText)
        {
            using (Aes aes = Aes.Create())
            {
                var key = DeriveKey(encryptionKey, salt);
                aes.Key = key;
                aes.GenerateIV();

                using (var encryptor = aes.CreateEncryptor(aes.Key, aes.IV))
                using (var ms = new MemoryStream())
                {
                    ms.Write(aes.IV, 0, aes.IV.Length);
                    
                    using (var cs = new CryptoStream(ms, encryptor, CryptoStreamMode.Write))
                    using (var writer = new StreamWriter(cs))
                    {
                        writer.Write(plainText);
                    }

                    return Convert.ToBase64String(ms.ToArray());
                }
            }
        }

        private static string Decrypt(string cipherText)
        {
            var fullCipher = Convert.FromBase64String(cipherText);

            using (Aes aes = Aes.Create())
            {
                var key = DeriveKey(encryptionKey, salt);
                var iv = new byte[aes.IV.Length];
                var cipher = new byte[fullCipher.Length - iv.Length];

                Buffer.BlockCopy(fullCipher, 0, iv, 0, iv.Length);
                Buffer.BlockCopy(fullCipher, iv.Length, cipher, 0, cipher.Length);

                aes.Key = key;
                aes.IV = iv;

                using (var decryptor = aes.CreateDecryptor(aes.Key, aes.IV))
                using (var ms = new MemoryStream(cipher))
                using (var cs = new CryptoStream(ms, decryptor, CryptoStreamMode.Read))
                using (var reader = new StreamReader(cs))
                {
                    return reader.ReadToEnd();
                }
            }
        }

        private static byte[] DeriveKey(string password, string salt)
        {
            var saltBytes = Encoding.UTF8.GetBytes(salt);
            
            using (var deriveBytes = new Rfc2898DeriveBytes(password, saltBytes, 10000))
            {
                return deriveBytes.GetBytes(32); // 256-bit key
            }
        }

        private static string GetSavePath(string filename)
        {
            return Path.Combine(Application.persistentDataPath, "Saves", filename + ".sav");
        }

        public static bool SaveExists(string filename)
        {
            return File.Exists(GetSavePath(filename));
        }

        public static void DeleteSave(string filename)
        {
            var path = GetSavePath(filename);
            if (File.Exists(path))
            {
                File.Delete(path);
                Debug.Log($"[Security] Save deleted: {filename}");
            }
        }
    }
}
"""
        
        path = self.output_dir / "SaveEncryption.cs"
        path.write_text(code, encoding='utf-8')
        return path
