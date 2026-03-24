using UnityEngine;
using System;
using System.Collections.Generic;

namespace Social
{
    /// <summary>
    /// AchievementTracker
    /// </summary>
    public class AchievementTracker : MonoBehaviour
    {
        [Header("AchievementTracker Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize AchievementTracker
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
