using UnityEngine;
using System;
using System.Collections.Generic;

namespace Quest
{
    /// <summary>
    /// QuestGiver
    /// </summary>
    public class QuestGiver : MonoBehaviour
    {
        [Header("QuestGiver Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize QuestGiver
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
