using UnityEngine;
using System;
using System.Collections.Generic;

namespace Inventory
{
    /// <summary>
    /// StorageContainer
    /// </summary>
    public class StorageContainer : MonoBehaviour
    {
        [Header("StorageContainer Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize StorageContainer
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
