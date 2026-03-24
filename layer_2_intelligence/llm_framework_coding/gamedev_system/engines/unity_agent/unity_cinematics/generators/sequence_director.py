"""
Sequence Director Generators for Unity Cinematics
"""


class SequenceDirectorGenerator:
    """Generates cinematic sequence direction systems"""
    
    @staticmethod
    def generate_sequence_director():
        """Generate SequenceDirector - Multi-timeline orchestration"""
        return """using UnityEngine;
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
"""
    
    @staticmethod
    def generate_camera_sequencer():
        """Generate CameraSequencer - Camera shot sequencing"""
        return """using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Camera Sequencer for cinematic camera shots
/// </summary>
public class CameraSequencer : MonoBehaviour
{
    [System.Serializable]
    public class CameraShot
    {
        public string name;
        public Transform cameraTransform;
        public float duration = 3f;
        public AnimationCurve transitionCurve = AnimationCurve.EaseInOut(0, 0, 1, 1);
        public bool lookAtTarget = false;
        public Transform lookTarget;
    }
    
    [Header("Camera")]
    public Camera mainCamera;
    
    [Header("Shots")]
    public List<CameraShot> shots = new List<CameraShot>();
    
    [Header("Settings")]
    public bool autoPlay = false;
    public float transitionTime = 1f;
    
    private int currentShotIndex = 0;
    private bool isPlaying = false;
    private float shotTimer = 0f;
    private Vector3 startPosition;
    private Quaternion startRotation;
    private Vector3 targetPosition;
    private Quaternion targetRotation;
    private float transitionProgress = 0f;
    
    void Start()
    {
        if (mainCamera == null)
            mainCamera = Camera.main;
        
        if (autoPlay)
        {
            PlaySequence();
        }
    }
    
    void Update()
    {
        if (!isPlaying)
            return;
        
        // Transition to shot
        if (transitionProgress < 1f)
        {
            transitionProgress += Time.deltaTime / transitionTime;
            transitionProgress = Mathf.Clamp01(transitionProgress);
            
            CameraShot shot = shots[currentShotIndex];
            float curveValue = shot.transitionCurve.Evaluate(transitionProgress);
            
            mainCamera.transform.position = Vector3.Lerp(startPosition, targetPosition, curveValue);
            mainCamera.transform.rotation = Quaternion.Slerp(startRotation, targetRotation, curveValue);
        }
        else
        {
            // Hold shot
            shotTimer += Time.deltaTime;
            
            CameraShot shot = shots[currentShotIndex];
            
            if (shot.lookAtTarget && shot.lookTarget != null)
            {
                mainCamera.transform.LookAt(shot.lookTarget);
            }
            
            if (shotTimer >= shot.duration)
            {
                NextShot();
            }
        }
    }
    
    public void PlaySequence()
    {
        if (shots.Count == 0)
        {
            Debug.LogWarning("No camera shots configured!");
            return;
        }
        
        currentShotIndex = 0;
        isPlaying = true;
        
        StartShot(0);
    }
    
    void StartShot(int index)
    {
        if (index >= shots.Count)
        {
            CompleteSequence();
            return;
        }
        
        CameraShot shot = shots[index];
        
        startPosition = mainCamera.transform.position;
        startRotation = mainCamera.transform.rotation;
        targetPosition = shot.cameraTransform.position;
        targetRotation = shot.cameraTransform.rotation;
        
        transitionProgress = 0f;
        shotTimer = 0f;
        
        Debug.Log($"Starting camera shot: {shot.name}");
    }
    
    void NextShot()
    {
        currentShotIndex++;
        
        if (currentShotIndex < shots.Count)
        {
            StartShot(currentShotIndex);
        }
        else
        {
            CompleteSequence();
        }
    }
    
    void CompleteSequence()
    {
        isPlaying = false;
        Debug.Log("Camera sequence complete");
    }
    
    public void Stop()
    {
        isPlaying = false;
    }
    
    public void JumpToShot(int index)
    {
        if (index >= 0 && index < shots.Count)
        {
            currentShotIndex = index;
            StartShot(index);
        }
    }
}
"""
    
    @staticmethod
    def generate_cinematic_letterbox():
        """Generate CinematicLetterbox - Letterbox bars effect"""
        return """using UnityEngine;
using UnityEngine.UI;
using System.Collections;

/// <summary>
/// Cinematic Letterbox Effect
/// </summary>
public class CinematicLetterbox : MonoBehaviour
{
    public static CinematicLetterbox Instance { get; private set; }
    
    [Header("References")]
    public RectTransform topBar;
    public RectTransform bottomBar;
    
    [Header("Settings")]
    public float barSize = 100f;
    public float animationTime = 1f;
    public AnimationCurve animationCurve = AnimationCurve.EaseInOut(0, 0, 1, 1);
    
    [Header("Color")]
    public Color barColor = Color.black;
    
    private bool isShowing = false;
    private Coroutine animationCoroutine;
    
    void Awake()
    {
        if (Instance == null)
            Instance = this;
        else
            Destroy(gameObject);
    }
    
    void Start()
    {
        SetupBars();
        Hide(true); // Hide instantly at start
    }
    
    void SetupBars()
    {
        if (topBar != null)
        {
            Image topImage = topBar.GetComponent<Image>();
            if (topImage != null)
                topImage.color = barColor;
        }
        
        if (bottomBar != null)
        {
            Image bottomImage = bottomBar.GetComponent<Image>();
            if (bottomImage != null)
                bottomImage.color = barColor;
        }
    }
    
    public void Show()
    {
        if (animationCoroutine != null)
            StopCoroutine(animationCoroutine);
        
        animationCoroutine = StartCoroutine(AnimateBars(true));
    }
    
    public void Hide(bool instant = false)
    {
        if (instant)
        {
            SetBarsSize(0f);
            isShowing = false;
        }
        else
        {
            if (animationCoroutine != null)
                StopCoroutine(animationCoroutine);
            
            animationCoroutine = StartCoroutine(AnimateBars(false));
        }
    }
    
    IEnumerator AnimateBars(bool show)
    {
        float elapsed = 0f;
        float startSize = show ? 0f : barSize;
        float targetSize = show ? barSize : 0f;
        
        while (elapsed < animationTime)
        {
            elapsed += Time.deltaTime;
            float t = Mathf.Clamp01(elapsed / animationTime);
            float curveValue = animationCurve.Evaluate(t);
            
            float currentSize = Mathf.Lerp(startSize, targetSize, curveValue);
            SetBarsSize(currentSize);
            
            yield return null;
        }
        
        SetBarsSize(targetSize);
        isShowing = show;
    }
    
    void SetBarsSize(float size)
    {
        if (topBar != null)
        {
            topBar.sizeDelta = new Vector2(topBar.sizeDelta.x, size);
        }
        
        if (bottomBar != null)
        {
            bottomBar.sizeDelta = new Vector2(bottomBar.sizeDelta.x, size);
        }
    }
    
    public void Toggle()
    {
        if (isShowing)
            Hide();
        else
            Show();
    }
    
    public bool IsShowing => isShowing;
}
"""
    
    @staticmethod
    def generate_all():
        """Generate all sequence director systems"""
        return {
            'SequenceDirector.cs': SequenceDirectorGenerator.generate_sequence_director(),
            'CameraSequencer.cs': SequenceDirectorGenerator.generate_camera_sequencer(),
            'CinematicLetterbox.cs': SequenceDirectorGenerator.generate_cinematic_letterbox(),
        }
