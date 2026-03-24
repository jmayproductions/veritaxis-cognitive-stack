using UnityEngine;
using System;
using System.Collections.Generic;

namespace Physics
{
    /// <summary>
    /// ForceApplicator
    /// </summary>
    public class ForceApplicator : MonoBehaviour
    {
        [Header("ForceApplicator Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize ForceApplicator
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
