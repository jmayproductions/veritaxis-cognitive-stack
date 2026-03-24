using UnityEngine;
using System;
using System.Collections.Generic;

namespace Ui
{
    /// <summary>
    /// SettingsMenu
    /// </summary>
    public class SettingsMenu : MonoBehaviour
    {
        [Header("SettingsMenu Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize SettingsMenu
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
