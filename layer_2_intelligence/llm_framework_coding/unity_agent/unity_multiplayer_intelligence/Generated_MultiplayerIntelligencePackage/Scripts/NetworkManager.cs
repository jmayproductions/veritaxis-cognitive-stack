using UnityEngine;
using System;
using System.Collections.Generic;

namespace MultiplayerIntelligence
{
    /// <summary>
    /// NetworkManager
    /// </summary>
    public class NetworkManager : MonoBehaviour
    {
        [Header("NetworkManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize NetworkManager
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
