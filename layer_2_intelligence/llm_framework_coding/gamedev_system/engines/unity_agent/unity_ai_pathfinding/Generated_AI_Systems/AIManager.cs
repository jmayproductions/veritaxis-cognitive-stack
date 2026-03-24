using UnityEngine;
using System.Collections.Generic;

namespace Game.AI
{
    /// <summary>
    /// Central manager for AI systems
    /// </summary>
    public class AIManager : MonoBehaviour
    {
        private static AIManager instance;
        public static AIManager Instance
        {
            get
            {
                if (instance == null)
                {
                    instance = FindObjectOfType<AIManager>();
                    if (instance == null)
                    {
                        GameObject go = new GameObject("AIManager");
                        instance = go.AddComponent<AIManager>();
                    }
                }
                return instance;
            }
        }
        
        [Header("Global Settings")]
        [SerializeField] private bool enableAI = true;
        [SerializeField] private float globalTimeScale = 1f;
        
        private List<MonoBehaviour> registeredAIs = new List<MonoBehaviour>();
        
        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            instance = this;
            DontDestroyOnLoad(gameObject);
        }
        
        /// <summary>
        /// Register AI component
        /// </summary>
        public void RegisterAI(MonoBehaviour ai)
        {
            if (!registeredAIs.Contains(ai))
            {
                registeredAIs.Add(ai);
            }
        }
        
        /// <summary>
        /// Unregister AI component
        /// </summary>
        public void UnregisterAI(MonoBehaviour ai)
        {
            registeredAIs.Remove(ai);
        }
        
        /// <summary>
        /// Enable/disable all AI
        /// </summary>
        public void SetAIEnabled(bool enabled)
        {
            enableAI = enabled;
            
            foreach (var ai in registeredAIs)
            {
                if (ai != null)
                {
                    ai.enabled = enabled;
                }
            }
        }
        
        /// <summary>
        /// Set global time scale for AI
        /// </summary>
        public void SetTimeScale(float scale)
        {
            globalTimeScale = Mathf.Clamp(scale, 0f, 10f);
        }
        
        /// <summary>
        /// Get AI count
        /// </summary>
        public int GetAICount()
        {
            registeredAIs.RemoveAll(ai => ai == null);
            return registeredAIs.Count;
        }
        
        /// <summary>
        /// Clear all registered AIs
        /// </summary>
        public void ClearAIs()
        {
            registeredAIs.Clear();
        }
    }
}