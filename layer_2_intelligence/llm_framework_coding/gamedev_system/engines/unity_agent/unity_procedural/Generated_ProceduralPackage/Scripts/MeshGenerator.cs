using UnityEngine;
using System;
using System.Collections.Generic;

namespace Procedural
{
    /// <summary>
    /// MeshGenerator
    /// </summary>
    public class MeshGenerator : MonoBehaviour
    {
        [Header("MeshGenerator Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize MeshGenerator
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
