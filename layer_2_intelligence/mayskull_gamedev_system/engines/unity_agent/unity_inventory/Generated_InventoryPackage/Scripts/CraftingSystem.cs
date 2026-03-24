using UnityEngine;
using System;
using System.Collections.Generic;

namespace Inventory
{
    /// <summary>
    /// CraftingSystem
    /// </summary>
    public class CraftingSystem : MonoBehaviour
    {
        [Header("CraftingSystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize CraftingSystem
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
