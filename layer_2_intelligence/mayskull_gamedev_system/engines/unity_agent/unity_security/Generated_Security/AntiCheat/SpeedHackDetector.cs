using UnityEngine;
namespace Security.AntiCheat {
    public class SpeedHackDetector : MonoBehaviour {
        private float lastTime;
        void Update() {
            float deltaTime = Time.realtimeSinceStartup - lastTime;
            if (deltaTime > Time.deltaTime * 2f) {
                Debug.LogWarning("[AntiCheat] Speed hack detected");
            }
            lastTime = Time.realtimeSinceStartup;
        }
    }
}