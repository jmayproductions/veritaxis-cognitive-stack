"""
Timeline System Generators for Unity Cinematics
"""


class TimelineSystemGenerator:
    """Generates Unity Timeline systems"""
    
    @staticmethod
    def generate_timeline_controller():
        """Generate TimelineController - Timeline playback system"""
        return """using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Timeline;

/// <summary>
/// Timeline Controller with playback management
/// </summary>
[RequireComponent(typeof(PlayableDirector))]
public class TimelineController : MonoBehaviour
{
    [Header("References")]
    public PlayableDirector director;
    
    [Header("Settings")]
    public bool playOnStart = false;
    public bool loopTimeline = false;
    public float playbackSpeed = 1f;
    
    [Header("Events")]
    public UnityEngine.Events.UnityEvent OnTimelineStart;
    public UnityEngine.Events.UnityEvent OnTimelineComplete;
    public UnityEngine.Events.UnityEvent OnTimelinePause;
    
    private bool isPlaying = false;
    
    void Start()
    {
        if (director == null)
            director = GetComponent<PlayableDirector>();
        
        director.stopped += OnDirectorStopped;
        
        if (playOnStart)
        {
            Play();
        }
    }
    
    public void Play()
    {
        if (director.playableAsset == null)
        {
            Debug.LogWarning("No timeline asset assigned!");
            return;
        }
        
        director.playableGraph.GetRootPlayable(0).SetSpeed(playbackSpeed);
        director.Play();
        isPlaying = true;
        
        OnTimelineStart?.Invoke();
    }
    
    public void Pause()
    {
        director.Pause();
        isPlaying = false;
        OnTimelinePause?.Invoke();
    }
    
    public void Resume()
    {
        director.Resume();
        isPlaying = true;
    }
    
    public void Stop()
    {
        director.Stop();
        isPlaying = false;
    }
    
    public void Restart()
    {
        director.time = 0;
        Play();
    }
    
    public void SetTime(float time)
    {
        director.time = Mathf.Clamp(time, 0, director.duration);
    }
    
    public void Skip(float seconds)
    {
        SetTime((float)director.time + seconds);
    }
    
    public void SetPlaybackSpeed(float speed)
    {
        playbackSpeed = Mathf.Max(0.1f, speed);
        if (director.playableGraph.IsValid())
        {
            director.playableGraph.GetRootPlayable(0).SetSpeed(playbackSpeed);
        }
    }
    
    void OnDirectorStopped(PlayableDirector dir)
    {
        isPlaying = false;
        OnTimelineComplete?.Invoke();
        
        if (loopTimeline)
        {
            Restart();
        }
    }
    
    public bool IsPlaying => isPlaying;
    public float CurrentTime => (float)director.time;
    public float Duration => (float)director.duration;
    public float Progress => (float)(director.time / director.duration);
    
    void OnDestroy()
    {
        if (director != null)
            director.stopped -= OnDirectorStopped;
    }
}
"""
    
    @staticmethod
    def generate_timeline_signal_receiver():
        """Generate TimelineSignalReceiver - Signal handling system"""
        return """using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Timeline;
using System.Collections.Generic;

/// <summary>
/// Timeline Signal Receiver with event routing
/// </summary>
public class TimelineSignalReceiver : MonoBehaviour, INotificationReceiver
{
    [System.Serializable]
    public class SignalEvent
    {
        public string signalName;
        public UnityEngine.Events.UnityEvent onSignal;
    }
    
    [Header("Signal Events")]
    public List<SignalEvent> signalEvents = new List<SignalEvent>();
    
    [Header("Debug")]
    public bool logSignals = true;
    
    private Dictionary<string, UnityEngine.Events.UnityEvent> signalDictionary;
    
    void Awake()
    {
        InitializeSignalDictionary();
    }
    
    void InitializeSignalDictionary()
    {
        signalDictionary = new Dictionary<string, UnityEngine.Events.UnityEvent>();
        
        foreach (var signalEvent in signalEvents)
        {
            if (!signalDictionary.ContainsKey(signalEvent.signalName))
            {
                signalDictionary.Add(signalEvent.signalName, signalEvent.onSignal);
            }
        }
    }
    
    public void OnNotify(Playable origin, INotification notification, object context)
    {
        if (notification is SignalEmitter emitter)
        {
            ProcessSignal(emitter);
        }
    }
    
    void ProcessSignal(SignalEmitter emitter)
    {
        if (emitter.asset == null) return;
        
        string signalName = emitter.asset.name;
        
        if (logSignals)
        {
            Debug.Log($"Signal received: {signalName}");
        }
        
        if (signalDictionary.ContainsKey(signalName))
        {
            signalDictionary[signalName]?.Invoke();
        }
    }
    
    public void AddSignalListener(string signalName, UnityEngine.Events.UnityAction callback)
    {
        if (!signalDictionary.ContainsKey(signalName))
        {
            signalDictionary[signalName] = new UnityEngine.Events.UnityEvent();
        }
        
        signalDictionary[signalName].AddListener(callback);
    }
    
    public void RemoveSignalListener(string signalName, UnityEngine.Events.UnityAction callback)
    {
        if (signalDictionary.ContainsKey(signalName))
        {
            signalDictionary[signalName].RemoveListener(callback);
        }
    }
}
"""
    
    @staticmethod
    def generate_timeline_track_mixer():
        """Generate TimelineTrackMixer - Custom track mixer"""
        return """using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Timeline;

/// <summary>
/// Custom Timeline Track for gameplay events
/// </summary>
[TrackColor(0.2f, 0.6f, 1f)]
[TrackClipType(typeof(GameplayEventClip))]
[TrackBindingType(typeof(GameObject))]
public class GameplayEventTrack : TrackAsset
{
    public override Playable CreateTrackMixer(PlayableGraph graph, GameObject go, int inputCount)
    {
        return ScriptPlayable<GameplayEventMixerBehaviour>.Create(graph, inputCount);
    }
}

/// <summary>
/// Gameplay Event Clip
/// </summary>
public class GameplayEventClip : PlayableAsset
{
    public GameplayEventBehaviour template = new GameplayEventBehaviour();
    
    public override Playable CreatePlayable(PlayableGraph graph, GameObject owner)
    {
        var playable = ScriptPlayable<GameplayEventBehaviour>.Create(graph, template);
        return playable;
    }
}

/// <summary>
/// Gameplay Event Behaviour
/// </summary>
[System.Serializable]
public class GameplayEventBehaviour : PlayableBehaviour
{
    public string eventName;
    public int eventValue;
    public bool triggerOnce = true;
    
    private bool hasTriggered = false;
    
    public override void OnBehaviourPlay(Playable playable, FrameData info)
    {
        if (triggerOnce && hasTriggered)
            return;
        
        Debug.Log($"Gameplay Event: {eventName} (Value: {eventValue})");
        hasTriggered = true;
        
        // Trigger gameplay event
        GameplayEventSystem.TriggerEvent(eventName, eventValue);
    }
    
    public override void OnBehaviourPause(Playable playable, FrameData info)
    {
        if (!triggerOnce)
        {
            hasTriggered = false;
        }
    }
}

/// <summary>
/// Gameplay Event Mixer Behaviour
/// </summary>
public class GameplayEventMixerBehaviour : PlayableBehaviour
{
    public override void ProcessFrame(Playable playable, FrameData info, object playerData)
    {
        GameObject trackBinding = playerData as GameObject;
        
        if (trackBinding == null)
            return;
        
        int inputCount = playable.GetInputCount();
        
        for (int i = 0; i < inputCount; i++)
        {
            float inputWeight = playable.GetInputWeight(i);
            
            if (inputWeight > 0.5f)
            {
                ScriptPlayable<GameplayEventBehaviour> inputPlayable = 
                    (ScriptPlayable<GameplayEventBehaviour>)playable.GetInput(i);
                
                GameplayEventBehaviour input = inputPlayable.GetBehaviour();
                // Process event
            }
        }
    }
}

/// <summary>
/// Simple gameplay event system
/// </summary>
public static class GameplayEventSystem
{
    public static void TriggerEvent(string eventName, int value)
    {
        Debug.Log($"Gameplay Event Triggered: {eventName} = {value}");
        // Implement your event system here
    }
}
"""
    
    @staticmethod
    def generate_all():
        """Generate all timeline systems"""
        return {
            'TimelineController.cs': TimelineSystemGenerator.generate_timeline_controller(),
            'TimelineSignalReceiver.cs': TimelineSystemGenerator.generate_timeline_signal_receiver(),
            'TimelineTrackMixer.cs': TimelineSystemGenerator.generate_timeline_track_mixer(),
        }
