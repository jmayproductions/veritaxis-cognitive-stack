using UnityEngine;
using System;
using System.Collections.Generic;

namespace Save
{
    /// <summary>
    /// AutoSaveSystem
    /// </summary>
    public class AutoSaveSystem : MonoBehaviour
    {
        [Header("AutoSaveSystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize AutoSaveSystem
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
