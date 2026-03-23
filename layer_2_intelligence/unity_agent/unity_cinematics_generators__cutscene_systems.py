"""
Cutscene System Generators for Unity Cinematics
"""


class CutsceneSystemGenerator:
    """Generates cutscene management systems"""
    
    @staticmethod
    def generate_cutscene_manager():
        """Generate CutsceneManager - Cutscene playback system"""
        return """using UnityEngine;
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
"""
    
    @staticmethod
    def generate_dialogue_system():
        """Generate DialogueSystem - Cutscene dialogue integration"""
        return """using UnityEngine;
using UnityEngine.UI;
using System.Collections;
using System.Collections.Generic;

/// <summary>
/// Dialogue System for cutscenes
/// </summary>
public class DialogueSystem : MonoBehaviour
{
    [System.Serializable]
    public class DialogueLine
    {
        public string characterName;
        public string text;
        public float duration = 3f;
        public AudioClip voiceClip;
    }
    
    [Header("UI References")]
    public GameObject dialoguePanel;
    public Text characterNameText;
    public Text dialogueText;
    public Image characterPortrait;
    
    [Header("Settings")]
    public float textSpeed = 0.05f;
    public bool allowSkip = true;
    public KeyCode skipKey = KeyCode.Space;
    
    [Header("Audio")]
    public AudioSource audioSource;
    
    private Queue<DialogueLine> dialogueQueue = new Queue<DialogueLine>();
    private bool isDisplaying = false;
    private Coroutine displayCoroutine;
    
    void Start()
    {
        if (dialoguePanel != null)
            dialoguePanel.SetActive(false);
    }
    
    void Update()
    {
        if (isDisplaying && allowSkip && Input.GetKeyDown(skipKey))
        {
            SkipCurrentLine();
        }
    }
    
    public void StartDialogue(List<DialogueLine> lines)
    {
        dialogueQueue.Clear();
        
        foreach (var line in lines)
        {
            dialogueQueue.Enqueue(line);
        }
        
        DisplayNextLine();
    }
    
    public void DisplayNextLine()
    {
        if (dialogueQueue.Count == 0)
        {
            EndDialogue();
            return;
        }
        
        DialogueLine line = dialogueQueue.Dequeue();
        
        if (displayCoroutine != null)
            StopCoroutine(displayCoroutine);
        
        displayCoroutine = StartCoroutine(DisplayLine(line));
    }
    
    IEnumerator DisplayLine(DialogueLine line)
    {
        isDisplaying = true;
        
        if (dialoguePanel != null)
            dialoguePanel.SetActive(true);
        
        if (characterNameText != null)
            characterNameText.text = line.characterName;
        
        // Play voice clip
        if (line.voiceClip != null && audioSource != null)
        {
            audioSource.clip = line.voiceClip;
            audioSource.Play();
        }
        
        // Type out text
        if (dialogueText != null)
        {
            dialogueText.text = "";
            
            foreach (char letter in line.text)
            {
                dialogueText.text += letter;
                yield return new WaitForSeconds(textSpeed);
            }
        }
        
        // Wait for duration
        yield return new WaitForSeconds(line.duration);
        
        isDisplaying = false;
        DisplayNextLine();
    }
    
    void SkipCurrentLine()
    {
        if (displayCoroutine != null)
        {
            StopCoroutine(displayCoroutine);
            displayCoroutine = null;
        }
        
        isDisplaying = false;
        DisplayNextLine();
    }
    
    void EndDialogue()
    {
        if (dialoguePanel != null)
            dialoguePanel.SetActive(false);
        
        isDisplaying = false;
        Debug.Log("Dialogue ended");
    }
}
"""
    
    @staticmethod
    def generate_subtitle_system():
        """Generate SubtitleSystem - Cutscene subtitle display"""
        return """using UnityEngine;
using UnityEngine.UI;
using System.Collections;

/// <summary>
/// Subtitle System for cutscenes
/// </summary>
public class SubtitleSystem : MonoBehaviour
{
    public static SubtitleSystem Instance { get; private set; }
    
    [Header("UI References")]
    public GameObject subtitlePanel;
    public Text subtitleText;
    
    [Header("Settings")]
    public bool enableSubtitles = true;
    public float fadeInTime = 0.3f;
    public float fadeOutTime = 0.3f;
    
    [Header("Styling")]
    public Color subtitleColor = Color.white;
    public int fontSize = 24;
    
    private CanvasGroup canvasGroup;
    private Coroutine displayCoroutine;
    
    void Awake()
    {
        if (Instance == null)
            Instance = this;
        else
            Destroy(gameObject);
    }
    
    void Start()
    {
        if (subtitlePanel != null)
        {
            canvasGroup = subtitlePanel.GetComponent<CanvasGroup>();
            if (canvasGroup == null)
                canvasGroup = subtitlePanel.AddComponent<CanvasGroup>();
            
            subtitlePanel.SetActive(false);
        }
        
        if (subtitleText != null)
        {
            subtitleText.color = subtitleColor;
            subtitleText.fontSize = fontSize;
        }
    }
    
    public void ShowSubtitle(string text, float duration)
    {
        if (!enableSubtitles)
            return;
        
        if (displayCoroutine != null)
            StopCoroutine(displayCoroutine);
        
        displayCoroutine = StartCoroutine(DisplaySubtitle(text, duration));
    }
    
    IEnumerator DisplaySubtitle(string text, float duration)
    {
        if (subtitlePanel != null)
            subtitlePanel.SetActive(true);
        
        if (subtitleText != null)
            subtitleText.text = text;
        
        // Fade in
        yield return FadeCanvasGroup(0f, 1f, fadeInTime);
        
        // Display duration
        yield return new WaitForSeconds(duration);
        
        // Fade out
        yield return FadeCanvasGroup(1f, 0f, fadeOutTime);
        
        if (subtitlePanel != null)
            subtitlePanel.SetActive(false);
    }
    
    IEnumerator FadeCanvasGroup(float from, float to, float duration)
    {
        if (canvasGroup == null)
            yield break;
        
        float elapsed = 0f;
        
        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float t = Mathf.Clamp01(elapsed / duration);
            canvasGroup.alpha = Mathf.Lerp(from, to, t);
            yield return null;
        }
        
        canvasGroup.alpha = to;
    }
    
    public void HideSubtitle()
    {
        if (displayCoroutine != null)
        {
            StopCoroutine(displayCoroutine);
            displayCoroutine = null;
        }
        
        if (subtitlePanel != null)
            subtitlePanel.SetActive(false);
    }
    
    public void SetSubtitlesEnabled(bool enabled)
    {
        enableSubtitles = enabled;
        
        if (!enabled)
        {
            HideSubtitle();
        }
    }
}
"""
    
    @staticmethod
    def generate_all():
        """Generate all cutscene systems"""
        return {
            'CutsceneManager.cs': CutsceneSystemGenerator.generate_cutscene_manager(),
            'DialogueSystem.cs': CutsceneSystemGenerator.generate_dialogue_system(),
            'SubtitleSystem.cs': CutsceneSystemGenerator.generate_subtitle_system(),
        }
