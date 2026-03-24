using UnityEngine;
namespace Security.Encryption {
    public class CheatDetector : MonoBehaviour {
        public static bool DetectCheat() { return false; }
        void Update() { if (DetectCheat()) Debug.LogWarning("[Security] Cheat detected"); }
    }
}