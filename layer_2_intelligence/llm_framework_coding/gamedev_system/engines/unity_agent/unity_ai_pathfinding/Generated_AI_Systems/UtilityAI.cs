using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.AI
{
    /// <summary>
    /// Utility-based AI for decision making
    /// </summary>
    public class UtilityAI
    {
        private List<UtilityAction> actions = new List<UtilityAction>();
        private AIContext context;
        
        public UtilityAI(AIContext context)
        {
            this.context = context;
        }
        
        /// <summary>
        /// Add action to consider
        /// </summary>
        public void AddAction(UtilityAction action)
        {
            actions.Add(action);
        }
        
        /// <summary>
        /// Select best action based on utility
        /// </summary>
        public UtilityAction SelectBestAction()
        {
            UtilityAction bestAction = null;
            float bestScore = float.MinValue;
            
            foreach (var action in actions)
            {
                float score = action.CalculateUtility(context);
                
                if (score > bestScore)
                {
                    bestScore = score;
                    bestAction = action;
                }
            }
            
            return bestAction;
        }
        
        /// <summary>
        /// Get all actions sorted by utility
        /// </summary>
        public List<(UtilityAction action, float score)> GetRankedActions()
        {
            var ranked = actions
                .Select(a => (action: a, score: a.CalculateUtility(context)))
                .OrderByDescending(x => x.score)
                .ToList();
            
            return ranked;
        }
    }
    
    /// <summary>
    /// Base class for utility actions
    /// </summary>
    public abstract class UtilityAction
    {
        public string Name { get; protected set; }
        protected List<UtilityConsideration> considerations = new List<UtilityConsideration>();
        
        public UtilityAction(string name)
        {
            Name = name;
        }
        
        /// <summary>
        /// Add consideration to action
        /// </summary>
        public void AddConsideration(UtilityConsideration consideration)
        {
            considerations.Add(consideration);
        }
        
        /// <summary>
        /// Calculate utility score
        /// </summary>
        public float CalculateUtility(AIContext context)
        {
            if (considerations.Count == 0)
                return 0f;
            
            float utility = 1f;
            
            foreach (var consideration in considerations)
            {
                float score = consideration.Evaluate(context);
                utility *= score;
            }
            
            // Apply compensation factor to prevent very low scores
            float compensationFactor = 1f - (1f / considerations.Count);
            float makeupValue = (1f - utility) * compensationFactor;
            utility += makeupValue * utility;
            
            return utility;
        }
        
        /// <summary>
        /// Execute the action
        /// </summary>
        public abstract void Execute(AIContext context);
    }
    
    /// <summary>
    /// Base class for utility considerations
    /// </summary>
    public abstract class UtilityConsideration
    {
        public string Name { get; protected set; }
        public ResponseCurve ResponseCurve { get; set; }
        
        public UtilityConsideration(string name)
        {
            Name = name;
            ResponseCurve = new LinearCurve();
        }
        
        /// <summary>
        /// Evaluate consideration
        /// </summary>
        public float Evaluate(AIContext context)
        {
            float value = GetValue(context);
            return ResponseCurve.Evaluate(value);
        }
        
        /// <summary>
        /// Get raw value (0-1)
        /// </summary>
        protected abstract float GetValue(AIContext context);
    }
    
    /// <summary>
    /// Response curve for mapping input to output
    /// </summary>
    public abstract class ResponseCurve
    {
        public abstract float Evaluate(float input);
    }
    
    public class LinearCurve : ResponseCurve
    {
        public override float Evaluate(float input)
        {
            return Mathf.Clamp01(input);
        }
    }
    
    public class InverseCurve : ResponseCurve
    {
        public override float Evaluate(float input)
        {
            return 1f - Mathf.Clamp01(input);
        }
    }
    
    public class QuadraticCurve : ResponseCurve
    {
        public override float Evaluate(float input)
        {
            float clamped = Mathf.Clamp01(input);
            return clamped * clamped;
        }
    }
    
    public class LogisticCurve : ResponseCurve
    {
        private float steepness;
        private float midpoint;
        
        public LogisticCurve(float steepness = 5f, float midpoint = 0.5f)
        {
            this.steepness = steepness;
            this.midpoint = midpoint;
        }
        
        public override float Evaluate(float input)
        {
            return 1f / (1f + Mathf.Exp(-steepness * (input - midpoint)));
        }
    }
    
    /// <summary>
    /// AI context for decision making
    /// </summary>
    public class AIContext
    {
        private Dictionary<string, object> data = new Dictionary<string, object>();
        
        public void SetValue<T>(string key, T value)
        {
            data[key] = value;
        }
        
        public T GetValue<T>(string key, T defaultValue = default(T))
        {
            if (data.TryGetValue(key, out object value) && value is T typedValue)
            {
                return typedValue;
            }
            return defaultValue;
        }
        
        public bool HasKey(string key)
        {
            return data.ContainsKey(key);
        }
    }
}