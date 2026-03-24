using UnityEngine;
using System;
using System.Collections.Generic;

namespace Dialogue
{
    /// <summary>
    /// DialogueUI
    /// </summary>
    public class DialogueUI : MonoBehaviour
    {
        [Header("DialogueUI Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize DialogueUI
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
