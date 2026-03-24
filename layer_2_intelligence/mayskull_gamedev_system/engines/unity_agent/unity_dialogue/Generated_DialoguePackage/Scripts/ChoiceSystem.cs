using UnityEngine;
using System;
using System.Collections.Generic;

namespace Dialogue
{
    /// <summary>
    /// ChoiceSystem
    /// </summary>
    public class ChoiceSystem : MonoBehaviour
    {
        [Header("ChoiceSystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize ChoiceSystem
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
