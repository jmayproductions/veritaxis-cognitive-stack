using UnityEngine;
using System;
using System.Collections.Generic;

namespace RtsIntelligence
{
    /// <summary>
    /// FormationController
    /// </summary>
    public class FormationController : MonoBehaviour
    {
        [Header("FormationController Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize FormationController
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
