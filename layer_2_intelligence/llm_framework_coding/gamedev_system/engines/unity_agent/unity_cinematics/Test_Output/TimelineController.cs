using UnityEngine;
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
