using UnityEngine;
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
