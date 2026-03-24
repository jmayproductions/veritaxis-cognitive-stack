using UnityEngine;
using System;
using System.Collections.Generic;

namespace Save
{
    /// <summary>
    /// SaveSlotManager
    /// </summary>
    public class SaveSlotManager : MonoBehaviour
    {
        [Header("SaveSlotManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize SaveSlotManager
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
