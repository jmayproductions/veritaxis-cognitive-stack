"""
Unity Dialogue System Intelligence - Dialogue UI Generator
Module #175

Generates dialogue UI systems including display controller, typewriter effect, and choice UI.
"""


class DialogueUIGenerator:
    """Generator for dialogue UI systems"""
    
    def generate_dialogue_display(self) -> str:
        """Generate DialogueDisplay controller"""
        return '''using UnityEngine;
using UnityEngine.UI;
using TMPro;
using System.Collections;
using System.Collections.Generic;

namespace Game.DialogueSystem
{
    /// <summary>
    /// Main dialogue display controller
    /// </summary>
    public class DialogueDisplay : MonoBehaviour
    {
        [Header("UI References")]
        [SerializeField] private GameObject dialoguePanel;
        [SerializeField] private TextMeshProUGUI speakerNameText;
        [SerializeField] private TextMeshProUGUI dialogueText;
        [SerializeField] private Image speakerPortraitLeft;
        [SerializeField] private Image speakerPortraitRight;
        [SerializeField] private Image speakerPortraitCenter;
        
        [Header("Choice UI")]
        [SerializeField] private GameObject choicePanel;
        [SerializeField] private GameObject choiceButtonPrefab;
        [SerializeField] private Transform choiceButtonContainer;
        
        [Header("Continue Button")]
        [SerializeField] private GameObject continueButton;
        [SerializeField] private KeyCode continueKey = KeyCode.Space;
        
        [Header("Typewriter Effect")]
        [SerializeField] private bool useTypewriterEffect = true;
        [SerializeField] private float defaultCharacterDelay = 0.05f;
        [SerializeField] private bool canSkipTypewriter = true;
        
        [Header("Audio")]
        [SerializeField] private AudioSource voiceAudioSource;
        [SerializeField] private AudioSource sfxAudioSource;
        [SerializeField] private AudioClip typewriterSound;
        
        [Header("Animation")]
        [SerializeField] private Animator dialoguePanelAnimator;
        [SerializeField] private string showAnimationTrigger = "Show";
        [SerializeField] private string hideAnimationTrigger = "Hide";
        
        private DialogueNode currentNode;
        private Coroutine typewriterCoroutine;
        private bool isTyping = false;
        private List<GameObject> activeChoiceButtons = new List<GameObject>();
        
        private void Start()
        {
            // Subscribe to conversation events
            ConversationManager.Instance.OnConversationStarted += OnConversationStarted;
            ConversationManager.Instance.OnConversationEnded += OnConversationEnded;
            ConversationManager.Instance.OnNodeEntered += OnNodeEntered;
            
            // Hide UI initially
            HideDialogueUI();
        }
        
        private void OnDestroy()
        {
            if (ConversationManager.Instance != null)
            {
                ConversationManager.Instance.OnConversationStarted -= OnConversationStarted;
                ConversationManager.Instance.OnConversationEnded -= OnConversationEnded;
                ConversationManager.Instance.OnNodeEntered -= OnNodeEntered;
            }
        }
        
        private void Update()
        {
            if (!dialoguePanel.activeSelf) return;
            
            // Handle continue input
            if (Input.GetKeyDown(continueKey))
            {
                OnContinueClicked();
            }
            
            // Handle typewriter skip
            if (isTyping && canSkipTypewriter && Input.anyKeyDown)
            {
                SkipTypewriter();
            }
        }
        
        private void OnConversationStarted(DialogueData dialogue)
        {
            ShowDialogueUI();
        }
        
        private void OnConversationEnded(DialogueData dialogue)
        {
            HideDialogueUI();
        }
        
        private void OnNodeEntered(DialogueNode node)
        {
            currentNode = node;
            DisplayNode(node);
        }
        
        /// <summary>
        /// Display a dialogue node
        /// </summary>
        private void DisplayNode(DialogueNode node)
        {
            // Clear previous content
            ClearChoices();
            
            // Update speaker name
            if (speakerNameText != null)
            {
                speakerNameText.text = node.speakerName;
            }
            
            // Update speaker portrait
            UpdateSpeakerPortrait(node);
            
            // Display dialogue text
            if (useTypewriterEffect)
            {
                StartTypewriter(node.dialogueText, node.characterDelay);
            }
            else
            {
                dialogueText.text = node.dialogueText;
            }
            
            // Play voice clip
            if (node.voiceClip != null && voiceAudioSource != null)
            {
                voiceAudioSource.clip = node.voiceClip;
                voiceAudioSource.Play();
            }
            
            // Handle node types
            switch (node.nodeType)
            {
                case DialogueNodeType.Question:
                    ShowChoices(node.choices);
                    continueButton?.SetActive(false);
                    break;
                
                case DialogueNodeType.End:
                    continueButton?.SetActive(false);
                    break;
                
                default:
                    continueButton?.SetActive(true);
                    break;
            }
            
            // Auto-progress for timed nodes
            if (node.displayDuration > 0)
            {
                StartCoroutine(AutoProgressAfterDelay(node.displayDuration));
            }
        }
        
        /// <summary>
        /// Update speaker portrait based on position
        /// </summary>
        private void UpdateSpeakerPortrait(DialogueNode node)
        {
            // Hide all portraits
            if (speakerPortraitLeft != null) speakerPortraitLeft.gameObject.SetActive(false);
            if (speakerPortraitCenter != null) speakerPortraitCenter.gameObject.SetActive(false);
            if (speakerPortraitRight != null) speakerPortraitRight.gameObject.SetActive(false);
            
            if (node.speakerPortrait == null) return;
            
            // Show appropriate portrait
            Image targetPortrait = null;
            switch (node.speakerPosition)
            {
                case SpeakerPosition.Left:
                    targetPortrait = speakerPortraitLeft;
                    break;
                case SpeakerPosition.Center:
                    targetPortrait = speakerPortraitCenter;
                    break;
                case SpeakerPosition.Right:
                    targetPortrait = speakerPortraitRight;
                    break;
            }
            
            if (targetPortrait != null)
            {
                targetPortrait.sprite = node.speakerPortrait;
                targetPortrait.gameObject.SetActive(true);
            }
        }
        
        /// <summary>
        /// Start typewriter effect
        /// </summary>
        private void StartTypewriter(string text, float charDelay = 0f)
        {
            if (typewriterCoroutine != null)
            {
                StopCoroutine(typewriterCoroutine);
            }
            
            float delay = charDelay > 0 ? charDelay : defaultCharacterDelay;
            typewriterCoroutine = StartCoroutine(TypewriterEffect(text, delay));
        }
        
        /// <summary>
        /// Typewriter effect coroutine
        /// </summary>
        private IEnumerator TypewriterEffect(string text, float charDelay)
        {
            isTyping = true;
            dialogueText.text = "";
            
            foreach (char c in text)
            {
                dialogueText.text += c;
                
                // Play typewriter sound
                if (typewriterSound != null && sfxAudioSource != null)
                {
                    sfxAudioSource.PlayOneShot(typewriterSound);
                }
                
                yield return new WaitForSeconds(charDelay);
            }
            
            isTyping = false;
            typewriterCoroutine = null;
        }
        
        /// <summary>
        /// Skip typewriter effect
        /// </summary>
        private void SkipTypewriter()
        {
            if (typewriterCoroutine != null)
            {
                StopCoroutine(typewriterCoroutine);
                typewriterCoroutine = null;
            }
            
            if (currentNode != null)
            {
                dialogueText.text = currentNode.dialogueText;
            }
            
            isTyping = false;
        }
        
        /// <summary>
        /// Show dialogue choices
        /// </summary>
        private void ShowChoices(List<DialogueChoice> choices)
        {
            ClearChoices();
            
            if (choicePanel != null)
            {
                choicePanel.SetActive(true);
            }
            
            foreach (var choice in choices)
            {
                bool isAvailable = choice.IsAvailable();
                
                // Skip if disabled and conditions not met
                if (!isAvailable && choice.isDisabledIfConditionsNotMet)
                {
                    continue;
                }
                
                GameObject choiceButton = Instantiate(choiceButtonPrefab, choiceButtonContainer);
                activeChoiceButtons.Add(choiceButton);
                
                // Setup button
                Button button = choiceButton.GetComponent<Button>();
                TextMeshProUGUI buttonText = choiceButton.GetComponentInChildren<TextMeshProUGUI>();
                
                if (buttonText != null)
                {
                    buttonText.text = choice.choiceText;
                    if (!isAvailable)
                    {
                        buttonText.color = Color.gray;
                    }
                    else if (choice.choiceColor != Color.white)
                    {
                        buttonText.color = choice.choiceColor;
                    }
                }
                
                // Setup icon
                if (choice.choiceIcon != null)
                {
                    Image iconImage = choiceButton.transform.Find("Icon")?.GetComponent<Image>();
                    if (iconImage != null)
                    {
                        iconImage.sprite = choice.choiceIcon;
                        iconImage.gameObject.SetActive(true);
                    }
                }
                
                // Setup button click
                if (button != null)
                {
                    button.interactable = isAvailable;
                    string choiceId = choice.choiceId;
                    button.onClick.AddListener(() => OnChoiceSelected(choiceId));
                }
            }
        }
        
        /// <summary>
        /// Clear dialogue choices
        /// </summary>
        private void ClearChoices()
        {
            foreach (var button in activeChoiceButtons)
            {
                Destroy(button);
            }
            activeChoiceButtons.Clear();
            
            if (choicePanel != null)
            {
                choicePanel.SetActive(false);
            }
        }
        
        /// <summary>
        /// Handle choice selection
        /// </summary>
        private void OnChoiceSelected(string choiceId)
        {
            ConversationManager.Instance.SelectChoice(choiceId);
        }
        
        /// <summary>
        /// Handle continue button click
        /// </summary>
        public void OnContinueClicked()
        {
            // Skip typewriter if typing
            if (isTyping)
            {
                SkipTypewriter();
                return;
            }
            
            // Progress dialogue
            ConversationManager.Instance.ProgressDialogue();
        }
        
        /// <summary>
        /// Auto-progress after delay
        /// </summary>
        private IEnumerator AutoProgressAfterDelay(float delay)
        {
            yield return new WaitForSeconds(delay);
            
            if (!isTyping && currentNode != null)
            {
                ConversationManager.Instance.ProgressDialogue();
            }
        }
        
        /// <summary>
        /// Show dialogue UI
        /// </summary>
        private void ShowDialogueUI()
        {
            dialoguePanel.SetActive(true);
            
            if (dialoguePanelAnimator != null)
            {
                dialoguePanelAnimator.SetTrigger(showAnimationTrigger);
            }
        }
        
        /// <summary>
        /// Hide dialogue UI
        /// </summary>
        private void HideDialogueUI()
        {
            if (dialoguePanelAnimator != null)
            {
                dialoguePanelAnimator.SetTrigger(hideAnimationTrigger);
            }
            else
            {
                dialoguePanel.SetActive(false);
            }
            
            ClearChoices();
        }
    }
}
'''
    
    def generate_dialogue_npc(self) -> str:
        """Generate DialogueNPC for triggering conversations"""
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.DialogueSystem
{
    /// <summary>
    /// NPC that can trigger dialogues
    /// </summary>
    public class DialogueNPC : MonoBehaviour
    {
        [Header("NPC Info")]
        [SerializeField] private string npcId;
        [SerializeField] private string npcName;
        
        [Header("Dialogues")]
        [SerializeField] private List<DialogueData> availableDialogues = new List<DialogueData>();
        [SerializeField] private bool prioritizeHigherPriorityDialogues = true;
        
        [Header("Interaction")]
        [SerializeField] private KeyCode interactKey = KeyCode.E;
        [SerializeField] private float interactionRange = 3f;
        [SerializeField] private LayerMask playerLayer;
        
        [Header("UI")]
        [SerializeField] private GameObject interactionPrompt;
        [SerializeField] private Transform interactionPromptPosition;
        
        private Transform playerTransform;
        private bool playerInRange = false;
        
        private void Start()
        {
            // Find player
            GameObject player = GameObject.FindGameObjectWithTag("Player");
            if (player != null)
            {
                playerTransform = player.transform;
            }
            
            // Hide interaction prompt
            if (interactionPrompt != null)
            {
                interactionPrompt.SetActive(false);
            }
        }
        
        private void Update()
        {
            // Check distance to player
            CheckPlayerDistance();
            
            // Handle interaction input
            if (playerInRange && Input.GetKeyDown(interactKey))
            {
                Interact();
            }
        }
        
        /// <summary>
        /// Check distance to player
        /// </summary>
        private void CheckPlayerDistance()
        {
            if (playerTransform == null) return;
            
            float distance = Vector3.Distance(transform.position, playerTransform.position);
            bool inRange = distance <= interactionRange;
            
            if (inRange != playerInRange)
            {
                playerInRange = inRange;
                UpdateInteractionPrompt();
            }
        }
        
        /// <summary>
        /// Update interaction prompt visibility
        /// </summary>
        private void UpdateInteractionPrompt()
        {
            if (interactionPrompt != null)
            {
                interactionPrompt.SetActive(playerInRange && !ConversationManager.Instance.IsInConversation());
                
                // Position prompt above NPC
                if (interactionPromptPosition != null)
                {
                    interactionPrompt.transform.position = interactionPromptPosition.position;
                }
            }
        }
        
        /// <summary>
        /// Interact with NPC
        /// </summary>
        public void Interact()
        {
            if (ConversationManager.Instance.IsInConversation())
            {
                Debug.Log("Already in conversation");
                return;
            }
            
            DialogueData dialogue = GetNextDialogue();
            
            if (dialogue != null)
            {
                ConversationManager.Instance.StartConversation(dialogue);
            }
            else
            {
                Debug.Log($"{npcName} has nothing to say");
            }
        }
        
        /// <summary>
        /// Get next available dialogue
        /// </summary>
        private DialogueData GetNextDialogue()
        {
            if (availableDialogues.Count == 0)
            {
                return null;
            }
            
            // Sort by priority if enabled
            List<DialogueData> sortedDialogues = new List<DialogueData>(availableDialogues);
            if (prioritizeHigherPriorityDialogues)
            {
                sortedDialogues.Sort((a, b) => b.priority.CompareTo(a.priority));
            }
            
            // Find first valid dialogue
            foreach (var dialogue in sortedDialogues)
            {
                // Check if can be repeated
                if (!dialogue.canBeRepeated && ConversationManager.Instance.HasPlayedConversation(dialogue.conversationId))
                {
                    continue;
                }
                
                // TODO: Check dialogue conditions
                
                return dialogue;
            }
            
            return null;
        }
        
        /// <summary>
        /// Add dialogue to NPC
        /// </summary>
        public void AddDialogue(DialogueData dialogue)
        {
            if (!availableDialogues.Contains(dialogue))
            {
                availableDialogues.Add(dialogue);
            }
        }
        
        /// <summary>
        /// Remove dialogue from NPC
        /// </summary>
        public void RemoveDialogue(DialogueData dialogue)
        {
            availableDialogues.Remove(dialogue);
        }
        
        /// <summary>
        /// Get available dialogues
        /// </summary>
        public List<DialogueData> GetAvailableDialogues()
        {
            return new List<DialogueData>(availableDialogues);
        }
        
        private void OnDrawGizmosSelected()
        {
            // Draw interaction range
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(transform.position, interactionRange);
        }
    }
}
'''
    
    def generate_subtitle_controller(self) -> str:
        """Generate SubtitleController for displaying subtitles"""
        return '''using UnityEngine;
using TMPro;
using System.Collections;

namespace Game.DialogueSystem
{
    /// <summary>
    /// Displays subtitles for dialogue and voice lines
    /// </summary>
    public class SubtitleController : MonoBehaviour
    {
        [Header("UI References")]
        [SerializeField] private GameObject subtitlePanel;
        [SerializeField] private TextMeshProUGUI subtitleText;
        [SerializeField] private TextMeshProUGUI speakerNameText;
        
        [Header("Settings")]
        [SerializeField] private bool showSubtitles = true;
        [SerializeField] private float defaultDisplayDuration = 3f;
        [SerializeField] private float fadeInDuration = 0.2f;
        [SerializeField] private float fadeOutDuration = 0.2f;
        
        [Header("Styling")]
        [SerializeField] private Color defaultTextColor = Color.white;
        [SerializeField] private Color speakerNameColor = Color.yellow;
        
        private CanvasGroup canvasGroup;
        private Coroutine currentSubtitleCoroutine;
        
        private void Awake()
        {
            canvasGroup = subtitlePanel.GetComponent<CanvasGroup>();
            if (canvasGroup == null)
            {
                canvasGroup = subtitlePanel.AddComponent<CanvasGroup>();
            }
            
            HideSubtitles();
        }
        
        /// <summary>
        /// Show a subtitle
        /// </summary>
        public void ShowSubtitle(string speaker, string text, float duration = 0f)
        {
            if (!showSubtitles) return;
            
            if (currentSubtitleCoroutine != null)
            {
                StopCoroutine(currentSubtitleCoroutine);
            }
            
            float displayTime = duration > 0 ? duration : defaultDisplayDuration;
            currentSubtitleCoroutine = StartCoroutine(DisplaySubtitleCoroutine(speaker, text, displayTime));
        }
        
        /// <summary>
        /// Display subtitle coroutine
        /// </summary>
        private IEnumerator DisplaySubtitleCoroutine(string speaker, string text, float duration)
        {
            // Setup text
            if (speakerNameText != null && !string.IsNullOrEmpty(speaker))
            {
                speakerNameText.text = speaker;
                speakerNameText.color = speakerNameColor;
                speakerNameText.gameObject.SetActive(true);
            }
            else if (speakerNameText != null)
            {
                speakerNameText.gameObject.SetActive(false);
            }
            
            if (subtitleText != null)
            {
                subtitleText.text = text;
                subtitleText.color = defaultTextColor;
            }
            
            // Fade in
            yield return StartCoroutine(FadeSubtitles(0f, 1f, fadeInDuration));
            
            // Display
            yield return new WaitForSeconds(duration);
            
            // Fade out
            yield return StartCoroutine(FadeSubtitles(1f, 0f, fadeOutDuration));
            
            HideSubtitles();
        }
        
        /// <summary>
        /// Fade subtitles
        /// </summary>
        private IEnumerator FadeSubtitles(float fromAlpha, float toAlpha, float duration)
        {
            subtitlePanel.SetActive(true);
            
            float elapsed = 0f;
            while (elapsed < duration)
            {
                elapsed += Time.deltaTime;
                float alpha = Mathf.Lerp(fromAlpha, toAlpha, elapsed / duration);
                canvasGroup.alpha = alpha;
                yield return null;
            }
            
            canvasGroup.alpha = toAlpha;
        }
        
        /// <summary>
        /// Hide subtitles immediately
        /// </summary>
        public void HideSubtitles()
        {
            if (currentSubtitleCoroutine != null)
            {
                StopCoroutine(currentSubtitleCoroutine);
                currentSubtitleCoroutine = null;
            }
            
            subtitlePanel.SetActive(false);
            canvasGroup.alpha = 0f;
        }
        
        /// <summary>
        /// Enable or disable subtitles
        /// </summary>
        public void SetSubtitlesEnabled(bool enabled)
        {
            showSubtitles = enabled;
            
            if (!enabled)
            {
                HideSubtitles();
            }
        }
        
        /// <summary>
        /// Set default display duration
        /// </summary>
        public void SetDefaultDisplayDuration(float duration)
        {
            defaultDisplayDuration = duration;
        }
    }
}
'''
    
    def generate_all_dialogue_ui_systems(self) -> dict:
        """Generate all dialogue UI systems"""
        return {
            "DialogueDisplay.cs": self.generate_dialogue_display(),
            "DialogueNPC.cs": self.generate_dialogue_npc(),
            "SubtitleController.cs": self.generate_subtitle_controller(),
        }
