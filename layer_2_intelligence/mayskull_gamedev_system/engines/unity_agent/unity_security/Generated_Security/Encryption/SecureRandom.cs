using System;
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
}