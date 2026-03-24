using UnityEngine;
using System;
using System.Collections.Generic;

namespace MultiplayerIntelligence
{
    /// <summary>
    /// LobbySystem
    /// </summary>
    public class LobbySystem : MonoBehaviour
    {
        [Header("LobbySystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize LobbySystem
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
