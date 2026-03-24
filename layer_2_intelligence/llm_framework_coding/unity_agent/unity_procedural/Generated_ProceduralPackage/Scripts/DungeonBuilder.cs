using UnityEngine;
using System;
using System.Collections.Generic;

namespace Procedural
{
    /// <summary>
    /// DungeonBuilder
    /// </summary>
    public class DungeonBuilder : MonoBehaviour
    {
        [Header("DungeonBuilder Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize DungeonBuilder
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
