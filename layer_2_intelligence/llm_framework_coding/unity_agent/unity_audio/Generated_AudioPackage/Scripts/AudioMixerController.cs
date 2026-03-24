using UnityEngine;
using System;
using System.Collections.Generic;

namespace Audio
{
    /// <summary>
    /// AudioMixerController
    /// </summary>
    public class AudioMixerController : MonoBehaviour
    {
        [Header("AudioMixerController Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize AudioMixerController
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
