using UnityEngine;
using System;
using System.Collections.Generic;

namespace Social
{
    /// <summary>
    /// PartyManager
    /// </summary>
    public class PartyManager : MonoBehaviour
    {
        [Header("PartyManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize PartyManager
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
