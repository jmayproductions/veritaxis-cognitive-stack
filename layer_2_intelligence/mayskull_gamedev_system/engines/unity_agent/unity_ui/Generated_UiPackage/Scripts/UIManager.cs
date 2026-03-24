using UnityEngine;
using System;
using System.Collections.Generic;

namespace Ui
{
    /// <summary>
    /// UIManager
    /// </summary>
    public class UIManager : MonoBehaviour
    {
        [Header("UIManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize UIManager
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
