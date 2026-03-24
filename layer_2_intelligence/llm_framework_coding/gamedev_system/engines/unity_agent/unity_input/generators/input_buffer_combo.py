"""
Unity Input System Intelligence - Input Buffer & Combo Generators
Module #172

Generates Unity C# code for input buffering and combo systems:
- Input buffer
- Combo system
- Input sequence detector
- Action queue
"""


class InputBufferComboGenerator:
    """Generate Unity C# code for input buffering and combo systems"""
    
    def __init__(self):
        self.namespace = "Game.Input"
    
    def generate_input_buffer(self) -> str:
        """
        Generate InputBuffer
        
        Features:
        - Frame-perfect inputs
        - Input buffering
        - Input consumption
        - Buffer window timing
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.Input
{
    /// <summary>
    /// Input buffer system for frame-perfect inputs
    /// </summary>
    public class InputBuffer : MonoBehaviour
    {
        [System.Serializable]
        public class BufferedInput
        {
            public string actionName;
            public float timestamp;
            public bool consumed;
            
            public BufferedInput(string action)
            {
                actionName = action;
                timestamp = Time.time;
                consumed = false;
            }
        }
        
        [Header("Settings")]
        [SerializeField] private float bufferWindow = 0.2f;
        [SerializeField] private int maxBufferSize = 10;
        [SerializeField] private bool autoCleanup = true;
        
        private List<BufferedInput> inputBuffer = new List<BufferedInput>();
        
        private void Update()
        {
            if (autoCleanup)
            {
                CleanupExpiredInputs();
            }
        }
        
        /// <summary>
        /// Buffer an input action
        /// </summary>
        public void BufferInput(string actionName)
        {
            // Remove oldest if at capacity
            if (inputBuffer.Count >= maxBufferSize)
            {
                inputBuffer.RemoveAt(0);
            }
            
            inputBuffer.Add(new BufferedInput(actionName));
        }
        
        /// <summary>
        /// Check if input is buffered (and consume it)
        /// </summary>
        public bool ConsumeInput(string actionName)
        {
            for (int i = inputBuffer.Count - 1; i >= 0; i--)
            {
                BufferedInput input = inputBuffer[i];
                
                if (input.actionName == actionName && !input.consumed)
                {
                    float age = Time.time - input.timestamp;
                    
                    if (age <= bufferWindow)
                    {
                        input.consumed = true;
                        return true;
                    }
                }
            }
            
            return false;
        }
        
        /// <summary>
        /// Check if input is buffered (without consuming)
        /// </summary>
        public bool HasInput(string actionName)
        {
            for (int i = inputBuffer.Count - 1; i >= 0; i--)
            {
                BufferedInput input = inputBuffer[i];
                
                if (input.actionName == actionName && !input.consumed)
                {
                    float age = Time.time - input.timestamp;
                    
                    if (age <= bufferWindow)
                    {
                        return true;
                    }
                }
            }
            
            return false;
        }
        
        /// <summary>
        /// Get time since input was buffered
        /// </summary>
        public float GetInputAge(string actionName)
        {
            for (int i = inputBuffer.Count - 1; i >= 0; i--)
            {
                BufferedInput input = inputBuffer[i];
                
                if (input.actionName == actionName && !input.consumed)
                {
                    return Time.time - input.timestamp;
                }
            }
            
            return float.MaxValue;
        }
        
        /// <summary>
        /// Clear specific input from buffer
        /// </summary>
        public void ClearInput(string actionName)
        {
            inputBuffer.RemoveAll(input => input.actionName == actionName);
        }
        
        /// <summary>
        /// Clear all buffered inputs
        /// </summary>
        public void ClearAll()
        {
            inputBuffer.Clear();
        }
        
        /// <summary>
        /// Remove expired and consumed inputs
        /// </summary>
        public void CleanupExpiredInputs()
        {
            float currentTime = Time.time;
            
            inputBuffer.RemoveAll(input => 
                input.consumed || (currentTime - input.timestamp) > bufferWindow
            );
        }
        
        /// <summary>
        /// Set buffer window duration
        /// </summary>
        public void SetBufferWindow(float duration)
        {
            bufferWindow = duration;
        }
        
        /// <summary>
        /// Get buffer count
        /// </summary>
        public int GetBufferCount()
        {
            return inputBuffer.Count;
        }
    }
}'''
    
    def generate_combo_system(self) -> str:
        """
        Generate ComboSystem
        
        Features:
        - Combo detection
        - Timing windows
        - Combo chains
        - Combo reset
        """
        
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.Input
{
    /// <summary>
    /// Fighting game style combo system
    /// </summary>
    public class ComboSystem : MonoBehaviour
    {
        [System.Serializable]
        public class Combo
        {
            public string comboName;
            public string[] inputs;
            public float maxTimeBetweenInputs = 0.5f;
            public UnityEngine.Events.UnityEvent onComboExecuted;
        }
        
        [Header("Combos")]
        [SerializeField] private Combo[] combos;
        
        [Header("Settings")]
        [SerializeField] private float inputTimeout = 1f;
        [SerializeField] private bool allowPartialMatches = true;
        
        private List<TimedInput> currentInputSequence = new List<TimedInput>();
        
        // Events
        public event Action<string> OnComboExecuted;
        public event Action<string, int> OnComboProgress;
        
        private class TimedInput
        {
            public string input;
            public float timestamp;
            
            public TimedInput(string input)
            {
                this.input = input;
                this.timestamp = Time.time;
            }
        }
        
        private void Update()
        {
            CleanupOldInputs();
        }
        
        /// <summary>
        /// Register input for combo detection
        /// </summary>
        public void RegisterInput(string input)
        {
            currentInputSequence.Add(new TimedInput(input));
            CheckForCombos();
        }
        
        private void CheckForCombos()
        {
            foreach (var combo in combos)
            {
                if (CheckCombo(combo))
                {
                    ExecuteCombo(combo);
                    return;
                }
            }
            
            // Check for partial matches
            if (allowPartialMatches)
            {
                CheckPartialMatches();
            }
        }
        
        private bool CheckCombo(Combo combo)
        {
            if (currentInputSequence.Count < combo.inputs.Length)
                return false;
            
            int startIndex = currentInputSequence.Count - combo.inputs.Length;
            
            for (int i = 0; i < combo.inputs.Length; i++)
            {
                int sequenceIndex = startIndex + i;
                
                // Check input matches
                if (currentInputSequence[sequenceIndex].input != combo.inputs[i])
                {
                    return false;
                }
                
                // Check timing
                if (i > 0)
                {
                    float timeDelta = currentInputSequence[sequenceIndex].timestamp - 
                                     currentInputSequence[sequenceIndex - 1].timestamp;
                    
                    if (timeDelta > combo.maxTimeBetweenInputs)
                    {
                        return false;
                    }
                }
            }
            
            return true;
        }
        
        private void CheckPartialMatches()
        {
            foreach (var combo in combos)
            {
                int matchedInputs = GetPartialMatchCount(combo);
                
                if (matchedInputs > 0)
                {
                    OnComboProgress?.Invoke(combo.comboName, matchedInputs);
                }
            }
        }
        
        private int GetPartialMatchCount(Combo combo)
        {
            int maxMatch = Mathf.Min(currentInputSequence.Count, combo.inputs.Length);
            
            for (int len = maxMatch; len > 0; len--)
            {
                bool matches = true;
                int startIndex = currentInputSequence.Count - len;
                
                for (int i = 0; i < len; i++)
                {
                    if (currentInputSequence[startIndex + i].input != combo.inputs[i])
                    {
                        matches = false;
                        break;
                    }
                }
                
                if (matches)
                {
                    return len;
                }
            }
            
            return 0;
        }
        
        private void ExecuteCombo(Combo combo)
        {
            Debug.Log($"Combo executed: {combo.comboName}");
            
            OnComboExecuted?.Invoke(combo.comboName);
            combo.onComboExecuted?.Invoke();
            
            // Clear input sequence after successful combo
            currentInputSequence.Clear();
        }
        
        private void CleanupOldInputs()
        {
            float currentTime = Time.time;
            
            currentInputSequence.RemoveAll(input => 
                (currentTime - input.timestamp) > inputTimeout
            );
        }
        
        /// <summary>
        /// Reset combo sequence
        /// </summary>
        public void ResetCombo()
        {
            currentInputSequence.Clear();
        }
        
        /// <summary>
        /// Get current input sequence
        /// </summary>
        public string[] GetCurrentSequence()
        {
            string[] sequence = new string[currentInputSequence.Count];
            for (int i = 0; i < currentInputSequence.Count; i++)
            {
                sequence[i] = currentInputSequence[i].input;
            }
            return sequence;
        }
        
        /// <summary>
        /// Add combo at runtime
        /// </summary>
        public void AddCombo(Combo combo)
        {
            List<Combo> comboList = new List<Combo>(combos);
            comboList.Add(combo);
            combos = comboList.ToArray();
        }
    }
}'''
    
    def generate_input_sequence_detector(self) -> str:
        """
        Generate InputSequenceDetector
        
        Features:
        - Pattern matching
        - Wildcard support
        - Directional inputs
        - Hold detection
        """
        
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.Input
{
    /// <summary>
    /// Advanced input sequence detector with pattern matching
    /// </summary>
    public class InputSequenceDetector : MonoBehaviour
    {
        [System.Serializable]
        public class InputPattern
        {
            public string patternName;
            public string[] pattern;
            public float maxDuration = 2f;
            public bool requireExactMatch = false;
        }
        
        [Header("Patterns")]
        [SerializeField] private InputPattern[] patterns;
        
        [Header("Settings")]
        [SerializeField] private int maxSequenceLength = 20;
        
        private List<InputEvent> inputHistory = new List<InputEvent>();
        
        // Events
        public event Action<string> OnPatternDetected;
        
        private class InputEvent
        {
            public string input;
            public float timestamp;
            public bool isHold;
            
            public InputEvent(string input, bool isHold = false)
            {
                this.input = input;
                this.timestamp = Time.time;
                this.isHold = isHold;
            }
        }
        
        /// <summary>
        /// Record input
        /// </summary>
        public void RecordInput(string input, bool isHold = false)
        {
            inputHistory.Add(new InputEvent(input, isHold));
            
            // Limit history size
            if (inputHistory.Count > maxSequenceLength)
            {
                inputHistory.RemoveAt(0);
            }
            
            CheckPatterns();
        }
        
        private void CheckPatterns()
        {
            foreach (var pattern in patterns)
            {
                if (MatchesPattern(pattern))
                {
                    OnPatternDetected?.Invoke(pattern.patternName);
                    
                    // Clear history after match
                    if (pattern.requireExactMatch)
                    {
                        inputHistory.Clear();
                    }
                }
            }
        }
        
        private bool MatchesPattern(InputPattern pattern)
        {
            if (inputHistory.Count < pattern.pattern.Length)
                return false;
            
            int startIndex = inputHistory.Count - pattern.pattern.Length;
            
            // Check duration
            float duration = inputHistory[inputHistory.Count - 1].timestamp - 
                           inputHistory[startIndex].timestamp;
            
            if (duration > pattern.maxDuration)
                return false;
            
            // Match pattern
            for (int i = 0; i < pattern.pattern.Length; i++)
            {
                string patternInput = pattern.pattern[i];
                InputEvent historyEvent = inputHistory[startIndex + i];
                
                if (!MatchesInputRule(patternInput, historyEvent))
                {
                    return false;
                }
            }
            
            return true;
        }
        
        private bool MatchesInputRule(string rule, InputEvent input)
        {
            // Wildcard
            if (rule == "*")
                return true;
            
            // Hold modifier
            if (rule.StartsWith("hold:"))
            {
                string baseInput = rule.Substring(5);
                return input.input == baseInput && input.isHold;
            }
            
            // Direction patterns
            if (rule.Contains("direction:"))
            {
                return MatchesDirection(rule, input.input);
            }
            
            // Exact match
            return input.input == rule;
        }
        
        private bool MatchesDirection(string rule, string input)
        {
            // Examples: "direction:forward", "direction:back"
            string[] parts = rule.Split(':');
            if (parts.Length != 2)
                return false;
            
            string direction = parts[1];
            
            switch (direction)
            {
                case "forward":
                    return input == "Right" || input == "D";
                    
                case "back":
                    return input == "Left" || input == "A";
                    
                case "up":
                    return input == "Up" || input == "W";
                    
                case "down":
                    return input == "Down" || input == "S";
                    
                default:
                    return false;
            }
        }
        
        /// <summary>
        /// Clear input history
        /// </summary>
        public void ClearHistory()
        {
            inputHistory.Clear();
        }
        
        /// <summary>
        /// Get input history as string array
        /// </summary>
        public string[] GetHistory()
        {
            string[] history = new string[inputHistory.Count];
            for (int i = 0; i < inputHistory.Count; i++)
            {
                history[i] = inputHistory[i].input;
            }
            return history;
        }
    }
}'''
    
    def generate_action_queue(self) -> str:
        """
        Generate ActionQueue
        
        Features:
        - Queued actions
        - Priority system
        - Action canceling
        - Queue limits
        """
        
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.Input
{
    /// <summary>
    /// Action queue system for input management
    /// </summary>
    public class ActionQueue : MonoBehaviour
    {
        [System.Serializable]
        public class QueuedAction
        {
            public string actionName;
            public int priority;
            public float timestamp;
            public bool canCancel;
            public Action callback;
            
            public QueuedAction(string name, int priority, bool canCancel, Action callback)
            {
                this.actionName = name;
                this.priority = priority;
                this.timestamp = Time.time;
                this.canCancel = canCancel;
                this.callback = callback;
            }
        }
        
        [Header("Settings")]
        [SerializeField] private int maxQueueSize = 5;
        [SerializeField] private bool priorityQueue = true;
        [SerializeField] private float queueTimeout = 2f;
        
        private List<QueuedAction> actionQueue = new List<QueuedAction>();
        private QueuedAction currentAction;
        private bool isProcessing = false;
        
        // Events
        public event Action<string> OnActionStarted;
        public event Action<string> OnActionCompleted;
        public event Action<string> OnActionCanceled;
        
        private void Update()
        {
            ProcessQueue();
            CleanupExpiredActions();
        }
        
        /// <summary>
        /// Queue an action
        /// </summary>
        public void QueueAction(string actionName, Action callback, int priority = 0, bool canCancel = true)
        {
            if (actionQueue.Count >= maxQueueSize)
            {
                // Remove lowest priority action if queue is full
                if (priorityQueue)
                {
                    RemoveLowestPriority();
                }
                else
                {
                    return;
                }
            }
            
            QueuedAction action = new QueuedAction(actionName, priority, canCancel, callback);
            actionQueue.Add(action);
            
            // Sort by priority if enabled
            if (priorityQueue)
            {
                actionQueue.Sort((a, b) => b.priority.CompareTo(a.priority));
            }
        }
        
        private void ProcessQueue()
        {
            if (isProcessing || actionQueue.Count == 0)
                return;
            
            // Get next action
            currentAction = actionQueue[0];
            actionQueue.RemoveAt(0);
            
            // Execute action
            isProcessing = true;
            OnActionStarted?.Invoke(currentAction.actionName);
            
            try
            {
                currentAction.callback?.Invoke();
            }
            catch (Exception e)
            {
                Debug.LogError($"Action execution failed: {e.Message}");
            }
            
            // Note: Call CompleteCurrentAction() when action finishes
        }
        
        /// <summary>
        /// Complete current action
        /// </summary>
        public void CompleteCurrentAction()
        {
            if (currentAction != null)
            {
                OnActionCompleted?.Invoke(currentAction.actionName);
                currentAction = null;
            }
            
            isProcessing = false;
        }
        
        /// <summary>
        /// Cancel current action
        /// </summary>
        public void CancelCurrentAction()
        {
            if (currentAction != null && currentAction.canCancel)
            {
                OnActionCanceled?.Invoke(currentAction.actionName);
                currentAction = null;
                isProcessing = false;
            }
        }
        
        /// <summary>
        /// Clear all queued actions
        /// </summary>
        public void ClearQueue()
        {
            actionQueue.Clear();
        }
        
        /// <summary>
        /// Remove specific action from queue
        /// </summary>
        public void RemoveAction(string actionName)
        {
            actionQueue.RemoveAll(action => action.actionName == actionName);
        }
        
        private void RemoveLowestPriority()
        {
            if (actionQueue.Count == 0)
                return;
            
            int lowestIndex = 0;
            int lowestPriority = actionQueue[0].priority;
            
            for (int i = 1; i < actionQueue.Count; i++)
            {
                if (actionQueue[i].priority < lowestPriority)
                {
                    lowestPriority = actionQueue[i].priority;
                    lowestIndex = i;
                }
            }
            
            actionQueue.RemoveAt(lowestIndex);
        }
        
        private void CleanupExpiredActions()
        {
            float currentTime = Time.time;
            
            actionQueue.RemoveAll(action => 
                (currentTime - action.timestamp) > queueTimeout
            );
        }
        
        /// <summary>
        /// Get queue size
        /// </summary>
        public int GetQueueSize()
        {
            return actionQueue.Count;
        }
        
        /// <summary>
        /// Check if processing action
        /// </summary>
        public bool IsProcessing()
        {
            return isProcessing;
        }
        
        /// <summary>
        /// Get current action name
        /// </summary>
        public string GetCurrentActionName()
        {
            return currentAction?.actionName;
        }
    }
}'''
    
    def generate_all_input_buffer_combo_systems(self) -> dict:
        """Generate all input buffer and combo systems"""
        
        return {
            "InputBuffer.cs": self.generate_input_buffer(),
            "ComboSystem.cs": self.generate_combo_system(),
            "InputSequenceDetector.cs": self.generate_input_sequence_detector(),
            "ActionQueue.cs": self.generate_action_queue()
        }


if __name__ == "__main__":
    generator = InputBufferComboGenerator()
    
    print("Unity Input System Intelligence - Input Buffer & Combos")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. InputBuffer - Frame-perfect input buffering")
    print("  2. ComboSystem - Fighting game combos")
    print("  3. InputSequenceDetector - Pattern matching")
    print("  4. ActionQueue - Queued action system")
    print("\n" + "=" * 60)
