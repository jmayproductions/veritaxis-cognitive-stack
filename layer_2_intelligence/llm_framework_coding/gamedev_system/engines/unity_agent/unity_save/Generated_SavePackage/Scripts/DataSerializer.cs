using UnityEngine;
using System;
using System.Collections.Generic;

namespace Save
{
    /// <summary>
    /// DataSerializer
    /// </summary>
    public class DataSerializer : MonoBehaviour
    {
        [Header("DataSerializer Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize DataSerializer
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
