using UnityEngine;
namespace Security.Validation {
    public class NetworkSecurity : MonoBehaviour {
        public static bool ValidatePacket(byte[] data) { return data != null && data.Length > 0; }
        public static byte[] EncryptPacket(byte[] data) { return data; }
        public static byte[] DecryptPacket(byte[] data) { return data; }
    }
}