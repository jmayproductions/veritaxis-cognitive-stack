using UnityEngine;
using System;
using System.Collections.Generic;

namespace Audio
{
    /// <summary>
    /// VoiceManager
    /// </summary>
    public class VoiceManager : MonoBehaviour
    {
        [Header("VoiceManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize VoiceManager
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
