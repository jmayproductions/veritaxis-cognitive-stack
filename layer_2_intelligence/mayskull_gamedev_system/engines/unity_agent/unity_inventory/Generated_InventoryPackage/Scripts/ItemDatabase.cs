using UnityEngine;
using System;
using System.Collections.Generic;

namespace Inventory
{
    /// <summary>
    /// ItemDatabase
    /// </summary>
    public class ItemDatabase : MonoBehaviour
    {
        [Header("ItemDatabase Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize ItemDatabase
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
