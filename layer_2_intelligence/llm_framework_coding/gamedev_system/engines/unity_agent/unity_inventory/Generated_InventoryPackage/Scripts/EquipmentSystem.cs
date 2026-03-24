using UnityEngine;
using System;
using System.Collections.Generic;

namespace Inventory
{
    /// <summary>
    /// EquipmentSystem
    /// </summary>
    public class EquipmentSystem : MonoBehaviour
    {
        [Header("EquipmentSystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize EquipmentSystem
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
