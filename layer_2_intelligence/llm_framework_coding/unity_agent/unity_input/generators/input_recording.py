"""
Unity Input System Intelligence - Input Recording & Replay Generators
Module #172

Generates Unity C# code for input recording and replay:
- Input recorder
- Input playback
- Input macros
"""


class InputRecordingGenerator:
    """Generate Unity C# code for input recording and replay"""
    
    def __init__(self):
        self.namespace = "Game.Input"
    
    def generate_input_recorder(self) -> str:
        """
        Generate InputRecorder
        
        Features:
        - Record input sequences
        - Save/load recordings
        - Timestamped inputs
        - Playback speed control
        """
        
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
using System.IO;

namespace Game.Input
{
    /// <summary>
    /// Input recorder for replays and debugging
    /// </summary>
    public class InputRecorder : MonoBehaviour
    {
        [System.Serializable]
        public class RecordedInput
        {
            public string actionName;
            public float timestamp;
            public float value;
            public Vector2 vector2Value;
            public InputType inputType;
            
            public enum InputType
            {
                Button,
                Axis,
                Vector2
            }
        }
        
        [System.Serializable]
        public class Recording
        {
            public string recordingName;
            public float duration;
            public List<RecordedInput> inputs = new List<RecordedInput>();
        }
        
        [Header("Settings")]
        [SerializeField] private bool recordOnStart = false;
        [SerializeField] private int maxRecordingLength = 10000;
        
        private bool isRecording = false;
        private float recordingStartTime = 0f;
        private Recording currentRecording;
        
        // Events
        public event Action OnRecordingStarted;
        public event Action<Recording> OnRecordingStopped;
        
        private void Start()
        {
            if (recordOnStart)
            {
                StartRecording();
            }
        }
        
        /// <summary>
        /// Start recording
        /// </summary>
        public void StartRecording(string recordingName = "")
        {
            if (isRecording)
            {
                Debug.LogWarning("Already recording");
                return;
            }
            
            isRecording = true;
            recordingStartTime = Time.time;
            
            currentRecording = new Recording
            {
                recordingName = string.IsNullOrEmpty(recordingName) ? 
                    "Recording_" + DateTime.Now.ToString("yyyyMMdd_HHmmss") : recordingName
            };
            
            OnRecordingStarted?.Invoke();
            
            Debug.Log($"Started recording: {currentRecording.recordingName}");
        }
        
        /// <summary>
        /// Stop recording
        /// </summary>
        public Recording StopRecording()
        {
            if (!isRecording)
            {
                Debug.LogWarning("Not recording");
                return null;
            }
            
            isRecording = false;
            currentRecording.duration = Time.time - recordingStartTime;
            
            OnRecordingStopped?.Invoke(currentRecording);
            
            Debug.Log($"Stopped recording: {currentRecording.recordingName} " +
                     $"({currentRecording.inputs.Count} inputs, {currentRecording.duration:F2}s)");
            
            Recording recording = currentRecording;
            currentRecording = null;
            
            return recording;
        }
        
        /// <summary>
        /// Record button input
        /// </summary>
        public void RecordButton(string actionName, bool pressed)
        {
            if (!isRecording || currentRecording.inputs.Count >= maxRecordingLength)
                return;
            
            currentRecording.inputs.Add(new RecordedInput
            {
                actionName = actionName,
                timestamp = Time.time - recordingStartTime,
                value = pressed ? 1f : 0f,
                inputType = RecordedInput.InputType.Button
            });
        }
        
        /// <summary>
        /// Record axis input
        /// </summary>
        public void RecordAxis(string actionName, float value)
        {
            if (!isRecording || currentRecording.inputs.Count >= maxRecordingLength)
                return;
            
            currentRecording.inputs.Add(new RecordedInput
            {
                actionName = actionName,
                timestamp = Time.time - recordingStartTime,
                value = value,
                inputType = RecordedInput.InputType.Axis
            });
        }
        
        /// <summary>
        /// Record Vector2 input
        /// </summary>
        public void RecordVector2(string actionName, Vector2 value)
        {
            if (!isRecording || currentRecording.inputs.Count >= maxRecordingLength)
                return;
            
            currentRecording.inputs.Add(new RecordedInput
            {
                actionName = actionName,
                timestamp = Time.time - recordingStartTime,
                vector2Value = value,
                inputType = RecordedInput.InputType.Vector2
            });
        }
        
        /// <summary>
        /// Save recording to file
        /// </summary>
        public void SaveRecording(Recording recording, string filePath)
        {
            try
            {
                string json = JsonUtility.ToJson(recording, true);
                File.WriteAllText(filePath, json);
                Debug.Log($"Saved recording to: {filePath}");
            }
            catch (Exception e)
            {
                Debug.LogError($"Failed to save recording: {e.Message}");
            }
        }
        
        /// <summary>
        /// Load recording from file
        /// </summary>
        public Recording LoadRecording(string filePath)
        {
            try
            {
                string json = File.ReadAllText(filePath);
                Recording recording = JsonUtility.FromJson<Recording>(json);
                Debug.Log($"Loaded recording: {recording.recordingName}");
                return recording;
            }
            catch (Exception e)
            {
                Debug.LogError($"Failed to load recording: {e.Message}");
                return null;
            }
        }
        
        /// <summary>
        /// Check if currently recording
        /// </summary>
        public bool IsRecording()
        {
            return isRecording;
        }
        
        /// <summary>
        /// Get current recording duration
        /// </summary>
        public float GetRecordingDuration()
        {
            return isRecording ? Time.time - recordingStartTime : 0f;
        }
    }
}'''
    
    def generate_input_playback(self) -> str:
        """
        Generate InputPlayback
        
        Features:
        - Playback recordings
        - Speed control
        - Loop playback
        - Event callbacks
        """
        
        return '''using UnityEngine;
using System;
using System.Collections;

namespace Game.Input
{
    /// <summary>
    /// Playback recorded inputs
    /// </summary>
    public class InputPlayback : MonoBehaviour
    {
        [Header("Settings")]
        [SerializeField] private float playbackSpeed = 1f;
        [SerializeField] private bool loopPlayback = false;
        
        private InputRecorder.Recording currentRecording;
        private bool isPlaying = false;
        private int currentInputIndex = 0;
        private float playbackStartTime = 0f;
        
        // Events
        public event Action<string, float> OnButtonInput;
        public event Action<string, float> OnAxisInput;
        public event Action<string, Vector2> OnVector2Input;
        public event Action OnPlaybackStarted;
        public event Action OnPlaybackStopped;
        public event Action OnPlaybackCompleted;
        
        /// <summary>
        /// Start playback
        /// </summary>
        public void StartPlayback(InputRecorder.Recording recording)
        {
            if (recording == null || recording.inputs.Count == 0)
            {
                Debug.LogWarning("Invalid recording");
                return;
            }
            
            if (isPlaying)
            {
                StopPlayback();
            }
            
            currentRecording = recording;
            currentInputIndex = 0;
            playbackStartTime = Time.time;
            isPlaying = true;
            
            OnPlaybackStarted?.Invoke();
            
            StartCoroutine(PlaybackCoroutine());
            
            Debug.Log($"Started playback: {recording.recordingName}");
        }
        
        /// <summary>
        /// Stop playback
        /// </summary>
        public void StopPlayback()
        {
            if (!isPlaying)
                return;
            
            isPlaying = false;
            StopAllCoroutines();
            
            OnPlaybackStopped?.Invoke();
            
            Debug.Log("Stopped playback");
        }
        
        private IEnumerator PlaybackCoroutine()
        {
            while (isPlaying && currentInputIndex < currentRecording.inputs.Count)
            {
                InputRecorder.RecordedInput input = currentRecording.inputs[currentInputIndex];
                float targetTime = input.timestamp / playbackSpeed;
                float currentTime = Time.time - playbackStartTime;
                
                // Wait until input timestamp
                while (currentTime < targetTime)
                {
                    yield return null;
                    currentTime = Time.time - playbackStartTime;
                }
                
                // Trigger input
                TriggerInput(input);
                
                currentInputIndex++;
            }
            
            // Playback completed
            if (isPlaying)
            {
                OnPlaybackCompleted?.Invoke();
                
                if (loopPlayback)
                {
                    // Restart playback
                    currentInputIndex = 0;
                    playbackStartTime = Time.time;
                }
                else
                {
                    isPlaying = false;
                    OnPlaybackStopped?.Invoke();
                }
            }
        }
        
        private void TriggerInput(InputRecorder.RecordedInput input)
        {
            switch (input.inputType)
            {
                case InputRecorder.RecordedInput.InputType.Button:
                    OnButtonInput?.Invoke(input.actionName, input.value);
                    break;
                    
                case InputRecorder.RecordedInput.InputType.Axis:
                    OnAxisInput?.Invoke(input.actionName, input.value);
                    break;
                    
                case InputRecorder.RecordedInput.InputType.Vector2:
                    OnVector2Input?.Invoke(input.actionName, input.vector2Value);
                    break;
            }
        }
        
        /// <summary>
        /// Set playback speed
        /// </summary>
        public void SetPlaybackSpeed(float speed)
        {
            playbackSpeed = Mathf.Max(0.1f, speed);
        }
        
        /// <summary>
        /// Set loop playback
        /// </summary>
        public void SetLoopPlayback(bool loop)
        {
            loopPlayback = loop;
        }
        
        /// <summary>
        /// Get playback progress (0-1)
        /// </summary>
        public float GetPlaybackProgress()
        {
            if (currentRecording == null || currentRecording.inputs.Count == 0)
                return 0f;
            
            return (float)currentInputIndex / currentRecording.inputs.Count;
        }
        
        /// <summary>
        /// Check if playing
        /// </summary>
        public bool IsPlaying()
        {
            return isPlaying;
        }
    }
}'''
    
    def generate_input_macro(self) -> str:
        """
        Generate InputMacro
        
        Features:
        - Predefined input sequences
        - Macro execution
        - Macro hotkeys
        - Delay between inputs
        """
        
        return '''using UnityEngine;
using System.Collections;
using System.Collections.Generic;

namespace Game.Input
{
    /// <summary>
    /// Input macro system for automated input sequences
    /// </summary>
    public class InputMacro : MonoBehaviour
    {
        [System.Serializable]
        public class MacroInput
        {
            public string actionName;
            public float value = 1f;
            public float delayBefore = 0f;
            public float duration = 0.1f;
        }
        
        [System.Serializable]
        public class Macro
        {
            public string macroName;
            public string hotkey;
            public List<MacroInput> inputs = new List<MacroInput>();
        }
        
        [Header("Macros")]
        [SerializeField] private Macro[] macros;
        
        [Header("Settings")]
        [SerializeField] private bool enableHotkeys = true;
        
        private bool isExecuting = false;
        private Dictionary<string, Macro> macroMap = new Dictionary<string, Macro>();
        
        // Events
        public event System.Action<string> OnMacroStarted;
        public event System.Action<string> OnMacroCompleted;
        
        private void Start()
        {
            // Build macro map
            foreach (var macro in macros)
            {
                macroMap[macro.macroName] = macro;
            }
        }
        
        private void Update()
        {
            if (enableHotkeys && !isExecuting)
            {
                CheckHotkeys();
            }
        }
        
        private void CheckHotkeys()
        {
            foreach (var macro in macros)
            {
                if (!string.IsNullOrEmpty(macro.hotkey) && UnityEngine.Input.GetKeyDown(macro.hotkey))
                {
                    ExecuteMacro(macro.macroName);
                }
            }
        }
        
        /// <summary>
        /// Execute macro by name
        /// </summary>
        public void ExecuteMacro(string macroName)
        {
            if (!macroMap.TryGetValue(macroName, out Macro macro))
            {
                Debug.LogWarning($"Macro '{macroName}' not found");
                return;
            }
            
            if (isExecuting)
            {
                Debug.LogWarning("Macro already executing");
                return;
            }
            
            StartCoroutine(ExecuteMacroCoroutine(macro));
        }
        
        private IEnumerator ExecuteMacroCoroutine(Macro macro)
        {
            isExecuting = true;
            OnMacroStarted?.Invoke(macro.macroName);
            
            Debug.Log($"Executing macro: {macro.macroName}");
            
            foreach (var input in macro.inputs)
            {
                // Wait for delay
                if (input.delayBefore > 0f)
                {
                    yield return new WaitForSeconds(input.delayBefore);
                }
                
                // Execute input
                TriggerInput(input);
                
                // Wait for duration
                if (input.duration > 0f)
                {
                    yield return new WaitForSeconds(input.duration);
                }
                
                // Release input
                ReleaseInput(input);
            }
            
            isExecuting = false;
            OnMacroCompleted?.Invoke(macro.macroName);
            
            Debug.Log($"Completed macro: {macro.macroName}");
        }
        
        private void TriggerInput(MacroInput input)
        {
            // This would typically interface with InputManager
            Debug.Log($"Trigger: {input.actionName} = {input.value}");
        }
        
        private void ReleaseInput(MacroInput input)
        {
            Debug.Log($"Release: {input.actionName}");
        }
        
        /// <summary>
        /// Stop current macro
        /// </summary>
        public void StopMacro()
        {
            if (isExecuting)
            {
                StopAllCoroutines();
                isExecuting = false;
            }
        }
        
        /// <summary>
        /// Add macro at runtime
        /// </summary>
        public void AddMacro(Macro macro)
        {
            macroMap[macro.macroName] = macro;
            
            List<Macro> macroList = new List<Macro>(macros);
            macroList.Add(macro);
            macros = macroList.ToArray();
        }
        
        /// <summary>
        /// Check if executing
        /// </summary>
        public bool IsExecuting()
        {
            return isExecuting;
        }
    }
}'''
    
    def generate_all_input_recording_systems(self) -> dict:
        """Generate all input recording systems"""
        
        return {
            "InputRecorder.cs": self.generate_input_recorder(),
            "InputPlayback.cs": self.generate_input_playback(),
            "InputMacro.cs": self.generate_input_macro()
        }


if __name__ == "__main__":
    generator = InputRecordingGenerator()
    
    print("Unity Input System Intelligence - Input Recording")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. InputRecorder - Record input sequences")
    print("  2. InputPlayback - Playback recordings")
    print("  3. InputMacro - Automated input macros")
    print("\n" + "=" * 60)
