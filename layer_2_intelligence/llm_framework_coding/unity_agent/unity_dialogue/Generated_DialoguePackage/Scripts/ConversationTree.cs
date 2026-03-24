using UnityEngine;
using System;
using System.Collections.Generic;

namespace Dialogue
{
    /// <summary>
    /// ConversationTree
    /// </summary>
    public class ConversationTree : MonoBehaviour
    {
        [Header("ConversationTree Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize ConversationTree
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
