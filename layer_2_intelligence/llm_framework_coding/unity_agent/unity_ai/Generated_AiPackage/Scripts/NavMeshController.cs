using UnityEngine;
using System;
using System.Collections.Generic;

namespace Ai
{
    /// <summary>
    /// NavMeshController
    /// </summary>
    public class NavMeshController : MonoBehaviour
    {
        [Header("NavMeshController Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize NavMeshController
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
