using UnityEngine;
using System;
using System.Collections.Generic;

namespace Physics
{
    /// <summary>
    /// RigidbodyController
    /// </summary>
    public class RigidbodyController : MonoBehaviour
    {
        [Header("RigidbodyController Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize RigidbodyController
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
