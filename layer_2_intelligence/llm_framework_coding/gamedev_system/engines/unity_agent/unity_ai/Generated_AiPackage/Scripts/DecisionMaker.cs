using UnityEngine;
using System;
using System.Collections.Generic;

namespace Ai
{
    /// <summary>
    /// DecisionMaker
    /// </summary>
    public class DecisionMaker : MonoBehaviour
    {
        [Header("DecisionMaker Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize DecisionMaker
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
