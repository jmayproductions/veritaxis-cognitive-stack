using UnityEngine;
using System;
using System.Collections.Generic;

namespace Ai
{
    /// <summary>
    /// BehaviorTreeManager
    /// </summary>
    public class BehaviorTreeManager : MonoBehaviour
    {
        [Header("BehaviorTreeManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize BehaviorTreeManager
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
