using UnityEngine;
using System;
using System.Collections.Generic;

namespace MultiplayerIntelligence
{
    /// <summary>
    /// VoiceChat
    /// </summary>
    public class VoiceChat : MonoBehaviour
    {
        [Header("VoiceChat Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize VoiceChat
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
