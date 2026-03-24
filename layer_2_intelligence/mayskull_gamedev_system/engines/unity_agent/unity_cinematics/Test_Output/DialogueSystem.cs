using UnityEngine;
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
