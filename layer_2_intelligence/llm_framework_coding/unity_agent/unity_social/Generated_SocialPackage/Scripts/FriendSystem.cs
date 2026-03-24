using UnityEngine;
using System;
using System.Collections.Generic;

namespace Social
{
    /// <summary>
    /// FriendSystem
    /// </summary>
    public class FriendSystem : MonoBehaviour
    {
        [Header("FriendSystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize FriendSystem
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
