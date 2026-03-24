using UnityEngine;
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
