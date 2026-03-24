using UnityEngine;
using System;
using System.Collections.Generic;

namespace Physics
{
    /// <summary>
    /// CollisionHandler
    /// </summary>
    public class CollisionHandler : MonoBehaviour
    {
        [Header("CollisionHandler Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize CollisionHandler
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
