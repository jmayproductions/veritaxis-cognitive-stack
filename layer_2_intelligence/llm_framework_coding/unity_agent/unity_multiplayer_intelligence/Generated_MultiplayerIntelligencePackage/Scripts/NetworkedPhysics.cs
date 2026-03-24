using UnityEngine;
using System;
using System.Collections.Generic;

namespace MultiplayerIntelligence
{
    /// <summary>
    /// NetworkedPhysics
    /// </summary>
    public class NetworkedPhysics : MonoBehaviour
    {
        [Header("NetworkedPhysics Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize NetworkedPhysics
        }
        
        private void Update()
        {
            if (!isEnabled) return;
            // Update logic
        }
        
        public void Enable()
        {
            isEnabled = true;
        }
        
        public void Disable()
        {
            isEnabled = false;
        }
    }
}
