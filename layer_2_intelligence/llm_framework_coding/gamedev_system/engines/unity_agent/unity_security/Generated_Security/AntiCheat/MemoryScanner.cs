using UnityEngine;
namespace Security.AntiCheat {
    public class MemoryScanner : MonoBehaviour {
        [SerializeField] private float scanInterval = 2f;
        void Start() { InvokeRepeating(nameof(ScanMemory), 1f, scanInterval); }
        void ScanMemory() { /* Memory scan logic */ }
    }
}