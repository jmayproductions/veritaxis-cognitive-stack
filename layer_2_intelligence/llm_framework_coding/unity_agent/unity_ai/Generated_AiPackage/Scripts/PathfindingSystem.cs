using UnityEngine;
using System;
using System.Collections.Generic;

namespace Ai
{
    /// <summary>
    /// PathfindingSystem
    /// </summary>
    public class PathfindingSystem : MonoBehaviour
    {
        [Header("PathfindingSystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize PathfindingSystem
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
