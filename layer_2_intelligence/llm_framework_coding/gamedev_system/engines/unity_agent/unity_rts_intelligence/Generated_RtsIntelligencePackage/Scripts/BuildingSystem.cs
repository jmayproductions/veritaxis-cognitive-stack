using UnityEngine;
using System;
using System.Collections.Generic;

namespace RtsIntelligence
{
    /// <summary>
    /// BuildingSystem
    /// </summary>
    public class BuildingSystem : MonoBehaviour
    {
        [Header("BuildingSystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize BuildingSystem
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
