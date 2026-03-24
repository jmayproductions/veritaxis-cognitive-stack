using UnityEngine;
using System;
using System.Collections.Generic;

namespace Dialogue
{
    /// <summary>
    /// NPCDialogue
    /// </summary>
    public class NPCDialogue : MonoBehaviour
    {
        [Header("NPCDialogue Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize NPCDialogue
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
