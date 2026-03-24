using UnityEngine;
using System;
using System.Collections.Generic;

namespace Audio
{
    /// <summary>
    /// SoundPoolManager
    /// </summary>
    public class SoundPoolManager : MonoBehaviour
    {
        [Header("SoundPoolManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize SoundPoolManager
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
