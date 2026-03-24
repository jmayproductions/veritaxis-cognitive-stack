using UnityEngine;
using System;
using System.Collections.Generic;

namespace Ai
{
    /// <summary>
    /// GoalOrientedActionPlanner
    /// </summary>
    public class GoalOrientedActionPlanner : MonoBehaviour
    {
        [Header("GoalOrientedActionPlanner Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize GoalOrientedActionPlanner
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
