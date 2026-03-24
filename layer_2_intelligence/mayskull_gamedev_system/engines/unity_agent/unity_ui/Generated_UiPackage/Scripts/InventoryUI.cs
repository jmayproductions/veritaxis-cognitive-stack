using UnityEngine;
using System;
using System.Collections.Generic;

namespace Ui
{
    /// <summary>
    /// InventoryUI
    /// </summary>
    public class InventoryUI : MonoBehaviour
    {
        [Header("InventoryUI Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize InventoryUI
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
