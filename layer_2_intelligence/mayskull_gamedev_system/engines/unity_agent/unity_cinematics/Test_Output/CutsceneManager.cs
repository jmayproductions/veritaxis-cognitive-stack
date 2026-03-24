using UnityEngine;
using UnityEngine.Playables;
using System.Collections.Generic;

/// <summary>
/// Cutscene Manager with queue and playback control
/// </summary>
public class CutsceneManager : MonoBehaviour
{
    public static CutsceneManager Instance { get; private set; }
    
    [System.Serializable]
    public class Cutscene
    {
        public string id;
        public PlayableDirector director;
        public bool skippable = true;
        public bool pauseGame = true;
    }
    
    [Header("Cutscenes")]
    public List<Cutscene> cutscenes = new List<Cutscene>();
    
    [Header("Settings")]
    public bool allowSkip = true;
    public KeyCode skipKey = KeyCode.Escape;
    
    [Header("Events")]
    public UnityEngine.Events.UnityEvent OnCutsceneStart;
    public UnityEngine.Events.UnityEvent OnCutsceneEnd;
    
    private Cutscene currentCutscene;
    private Queue<Cutscene> cutsceneQueue = new Queue<Cutscene>();
    private bool isPlaying = false;
    private float originalTimeScale;
    
    void Awake()
    {
        if (Instance == null)
            Instance = this;
        else
            Destroy(gameObject);
    }
    
    void Update()
    {
        if (isPlaying && allowSkip && currentCutscene != null && currentCutscene.skippable)
        {
            if (Input.GetKeyDown(skipKey))
            {
                SkipCutscene();
            }
        }
    }
    
    public void PlayCutscene(string cutsceneId)
    {
        Cutscene cutscene = cutscenes.Find(c => c.id == cutsceneId);
        
        if (cutscene == null)
        {
            Debug.LogWarning($"Cutscene not found: {cutsceneId}");
            return;
        }
        
        if (isPlaying)
        {
            cutsceneQueue.Enqueue(cutscene);
            Debug.Log($"Cutscene queued: {cutsceneId}");
        }
        else
        {
            StartCutscene(cutscene);
        }
    }
    
    void StartCutscene(Cutscene cutscene)
    {
        currentCutscene = cutscene;
        isPlaying = true;
        
        if (cutscene.pauseGame)
        {
            originalTimeScale = Time.timeScale;
            Time.timeScale = 0f;
        }
        
        cutscene.director.stopped += OnCutsceneComplete;
        cutscene.director.Play();
        
        OnCutsceneStart?.Invoke();
        
        Debug.Log($"Cutscene started: {cutscene.id}");
    }
    
    void OnCutsceneComplete(PlayableDirector director)
    {
        director.stopped -= OnCutsceneComplete;
        
        if (currentCutscene.pauseGame)
        {
            Time.timeScale = originalTimeScale;
        }
        
        OnCutsceneEnd?.Invoke();
        
        Debug.Log($"Cutscene completed: {currentCutscene.id}");
        
        currentCutscene = null;
        isPlaying = false;
        
        PlayNextInQueue();
    }
    
    public void SkipCutscene()
    {
        if (currentCutscene == null || !currentCutscene.skippable)
            return;
        
        currentCutscene.director.time = currentCutscene.director.duration;
        currentCutscene.director.Evaluate();
        
        Debug.Log($"Cutscene skipped: {currentCutscene.id}");
    }
    
    void PlayNextInQueue()
    {
        if (cutsceneQueue.Count > 0)
        {
            Cutscene next = cutsceneQueue.Dequeue();
            StartCutscene(next);
        }
    }
    
    public void StopCurrentCutscene()
    {
        if (currentCutscene != null)
        {
            currentCutscene.director.Stop();
            
            if (currentCutscene.pauseGame)
            {
                Time.timeScale = originalTimeScale;
            }
            
            currentCutscene = null;
            isPlaying = false;
        }
    }
    
    public void ClearQueue()
    {
        cutsceneQueue.Clear();
    }
    
    public bool IsPlaying => isPlaying;
}
