using UnityEngine;
using System;
using System.Collections.Generic;

namespace Procedural
{
    /// <summary>
    /// TerrainGenerator
    /// </summary>
    public class TerrainGenerator : MonoBehaviour
    {
        [Header("TerrainGenerator Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize TerrainGenerator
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
