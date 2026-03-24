using UnityEngine;
using UnityEngine.Playables;
using System.Collections.Generic;

/// <summary>
/// Sequence Director for orchestrating multiple timelines
/// </summary>
public class SequenceDirector : MonoBehaviour
{
    [System.Serializable]
    public class TimelineSequence
    {
        public string name;
        public PlayableDirector director;
        public bool waitForCompletion = true;
        public float delay = 0f;
    }
    
    [Header("Sequences")]
    public List<TimelineSequence> sequences = new List<TimelineSequence>();
    
    [Header("Settings")]
    public bool playOnStart = false;
    public bool loopSequence = false;
    
    [Header("Events")]
    public UnityEngine.Events.UnityEvent OnSequenceStart;
    public UnityEngine.Events.UnityEvent OnSequenceComplete;
    
    private int currentSequenceIndex = 0;
    private bool isPlaying = false;
    private float delayTimer = 0f;
    
    void Start()
    {
        if (playOnStart)
        {
            PlaySequence();
        }
    }
    
    void Update()
    {
        if (delayTimer > 0f)
        {
            delayTimer -= Time.deltaTime;
            
            if (delayTimer <= 0f)
            {
                PlayCurrentSequence();
            }
        }
    }
    
    public void PlaySequence()
    {
        if (sequences.Count == 0)
        {
            Debug.LogWarning("No sequences configured!");
            return;
        }
        
        currentSequenceIndex = 0;
        isPlaying = true;
        
        OnSequenceStart?.Invoke();
        
        PlaySequenceAtIndex(0);
    }
    
    void PlaySequenceAtIndex(int index)
    {
        if (index >= sequences.Count)
        {
            CompleteSequence();
            return;
        }
        
        TimelineSequence sequence = sequences[index];
        
        if (sequence.delay > 0f)
        {
            delayTimer = sequence.delay;
            return;
        }
        
        PlayCurrentSequence();
    }
    
    void PlayCurrentSequence()
    {
        TimelineSequence sequence = sequences[currentSequenceIndex];
        
        if (sequence.director == null)
        {
            Debug.LogWarning($"Timeline missing for sequence: {sequence.name}");
            PlayNext();
            return;
        }
        
        if (sequence.waitForCompletion)
        {
            sequence.director.stopped += OnSequenceComplete_Internal;
        }
        
        sequence.director.Play();
        
        Debug.Log($"Playing sequence: {sequence.name}");
        
        if (!sequence.waitForCompletion)
        {
            PlayNext();
        }
    }
    
    void OnSequenceComplete_Internal(PlayableDirector director)
    {
        director.stopped -= OnSequenceComplete_Internal;
        PlayNext();
    }
    
    void PlayNext()
    {
        currentSequenceIndex++;
        
        if (currentSequenceIndex < sequences.Count)
        {
            PlaySequenceAtIndex(currentSequenceIndex);
        }
        else
        {
            CompleteSequence();
        }
    }
    
    void CompleteSequence()
    {
        isPlaying = false;
        
        OnSequenceComplete?.Invoke();
        
        Debug.Log("Sequence complete");
        
        if (loopSequence)
        {
            PlaySequence();
        }
    }
    
    public void Stop()
    {
        if (currentSequenceIndex < sequences.Count)
        {
            sequences[currentSequenceIndex].director.Stop();
        }
        
        isPlaying = false;
    }
    
    public void Skip()
    {
        if (currentSequenceIndex < sequences.Count)
        {
            sequences[currentSequenceIndex].director.time = sequences[currentSequenceIndex].director.duration;
        }
    }
    
    public bool IsPlaying => isPlaying;
}
