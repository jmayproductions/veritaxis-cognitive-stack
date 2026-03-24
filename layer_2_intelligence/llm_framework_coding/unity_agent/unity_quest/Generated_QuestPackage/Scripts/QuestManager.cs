using UnityEngine;
using System;
using System.Collections.Generic;

namespace Quest
{
    /// <summary>
    /// QuestManager
    /// </summary>
    public class QuestManager : MonoBehaviour
    {
        [Header("QuestManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize QuestManager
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
