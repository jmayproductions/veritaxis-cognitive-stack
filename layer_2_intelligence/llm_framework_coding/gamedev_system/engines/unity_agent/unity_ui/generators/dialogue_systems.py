"""
Unity UI Intelligence - Dialogue & Notification Systems
Module #170

Generates Unity C# code for dialogue and notifications:
- Dialogue system
- Notification manager
- Toast notifications
- Tutorial popups
"""


class DialogueSystemsGenerator:
    """Generate Unity C# code for dialogue and notification systems"""
    
    def __init__(self):
        self.namespace = "Game.UI"
    
    def generate_dialogue_system(self) -> str:
        """
        Generate DialogueSystem
        
        Features:
        - Character portraits
        - Typewriter effect
        - Choice branches
        - Audio integration
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Events;
using System.Collections;
using System.Collections.Generic;

namespace Game.UI
{
    /// <summary>
    /// Dialogue system with choices
    /// </summary>
    public class DialogueSystem : MonoBehaviour
    {
        [System.Serializable]
        public class DialogueLine
        {
            public string characterName;
            public Sprite characterPortrait;
            [TextArea(3, 10)]
            public string text;
            public AudioClip voiceClip;
            public float displayDuration = 0f; // 0 = wait for input
        }
        
        [System.Serializable]
        public class DialogueChoice
        {
            public string choiceText;
            public UnityEvent onSelected;
        }
        
        [Header("UI Elements")]
        [SerializeField] private GameObject dialoguePanel;
        [SerializeField] private Text characterNameText;
        [SerializeField] private Image characterPortrait;
        [SerializeField] private Text dialogueText;
        [SerializeField] private GameObject continueButton;
        [SerializeField] private Transform choicesContainer;
        [SerializeField] private GameObject choiceButtonPrefab;
        
        [Header("Typewriter")]
        [SerializeField] private bool useTypewriter = true;
        [SerializeField] private float typewriterSpeed = 0.05f;
        [SerializeField] private AudioClip typewriterSound;
        
        [Header("Audio")]
        [SerializeField] private AudioSource audioSource;
        
        private Queue<DialogueLine> currentDialogue = new Queue<DialogueLine>();
        private List<DialogueChoice> currentChoices = new List<DialogueChoice>();
        private bool isTyping = false;
        private bool dialogueActive = false;
        private Coroutine typewriterCoroutine;
        
        private void Awake()
        {
            if (audioSource == null)
            {
                audioSource = gameObject.AddComponent<AudioSource>();
            }
            
            HideDialogue();
        }
        
        /// <summary>
        /// Start dialogue sequence
        /// </summary>
        public void StartDialogue(DialogueLine[] lines, DialogueChoice[] choices = null)
        {
            currentDialogue.Clear();
            foreach (var line in lines)
            {
                currentDialogue.Enqueue(line);
            }
            
            currentChoices.Clear();
            if (choices != null)
            {
                currentChoices.AddRange(choices);
            }
            
            dialogueActive = true;
            dialoguePanel.SetActive(true);
            
            DisplayNextLine();
        }
        
        /// <summary>
        /// Display next dialogue line
        /// </summary>
        public void DisplayNextLine()
        {
            // Skip typewriter if currently typing
            if (isTyping)
            {
                SkipTypewriter();
                return;
            }
            
            if (currentDialogue.Count == 0)
            {
                EndDialogue();
                return;
            }
            
            DialogueLine line = currentDialogue.Dequeue();
            
            // Update character info
            if (characterNameText != null)
            {
                characterNameText.text = line.characterName;
            }
            
            if (characterPortrait != null && line.characterPortrait != null)
            {
                characterPortrait.sprite = line.characterPortrait;
                characterPortrait.enabled = true;
            }
            else if (characterPortrait != null)
            {
                characterPortrait.enabled = false;
            }
            
            // Play voice
            if (line.voiceClip != null && audioSource != null)
            {
                audioSource.PlayOneShot(line.voiceClip);
            }
            
            // Display text
            if (useTypewriter)
            {
                if (typewriterCoroutine != null)
                {
                    StopCoroutine(typewriterCoroutine);
                }
                typewriterCoroutine = StartCoroutine(TypewriterEffect(line));
            }
            else
            {
                dialogueText.text = line.text;
                
                if (line.displayDuration > 0f)
                {
                    StartCoroutine(AutoAdvance(line.displayDuration));
                }
            }
        }
        
        private IEnumerator TypewriterEffect(DialogueLine line)
        {
            isTyping = true;
            dialogueText.text = "";
            
            if (continueButton != null)
            {
                continueButton.SetActive(false);
            }
            
            foreach (char c in line.text)
            {
                dialogueText.text += c;
                
                // Play typewriter sound
                if (typewriterSound != null && audioSource != null && !char.IsWhiteSpace(c))
                {
                    audioSource.PlayOneShot(typewriterSound, 0.3f);
                }
                
                yield return new WaitForSeconds(typewriterSpeed);
            }
            
            isTyping = false;
            
            if (continueButton != null)
            {
                continueButton.SetActive(true);
            }
            
            if (line.displayDuration > 0f)
            {
                StartCoroutine(AutoAdvance(line.displayDuration));
            }
        }
        
        private void SkipTypewriter()
        {
            if (typewriterCoroutine != null)
            {
                StopCoroutine(typewriterCoroutine);
            }
            
            isTyping = false;
            
            // Show full text
            if (currentDialogue.Count > 0 || dialogueText.text.Length < 100)
            {
                // Complete current line
                DialogueLine[] remaining = currentDialogue.ToArray();
                if (remaining.Length > 0)
                {
                    dialogueText.text = remaining[0].text;
                }
            }
            
            if (continueButton != null)
            {
                continueButton.SetActive(true);
            }
        }
        
        private IEnumerator AutoAdvance(float delay)
        {
            yield return new WaitForSeconds(delay);
            DisplayNextLine();
        }
        
        private void EndDialogue()
        {
            if (currentChoices.Count > 0)
            {
                ShowChoices();
            }
            else
            {
                HideDialogue();
            }
        }
        
        private void ShowChoices()
        {
            // Hide continue button
            if (continueButton != null)
            {
                continueButton.SetActive(false);
            }
            
            // Clear existing choices
            foreach (Transform child in choicesContainer)
            {
                Destroy(child.gameObject);
            }
            
            // Create choice buttons
            foreach (var choice in currentChoices)
            {
                GameObject choiceObj = Instantiate(choiceButtonPrefab, choicesContainer);
                Button button = choiceObj.GetComponent<Button>();
                Text buttonText = choiceObj.GetComponentInChildren<Text>();
                
                if (buttonText != null)
                {
                    buttonText.text = choice.choiceText;
                }
                
                if (button != null)
                {
                    button.onClick.AddListener(() => OnChoiceSelected(choice));
                }
            }
        }
        
        private void OnChoiceSelected(DialogueChoice choice)
        {
            choice.onSelected?.Invoke();
            HideDialogue();
        }
        
        /// <summary>
        /// Hide dialogue panel
        /// </summary>
        public void HideDialogue()
        {
            dialogueActive = false;
            dialoguePanel.SetActive(false);
            currentDialogue.Clear();
            currentChoices.Clear();
        }
        
        /// <summary>
        /// Check if dialogue is active
        /// </summary>
        public bool IsDialogueActive()
        {
            return dialogueActive;
        }
    }
}'''
    
    def generate_notification_manager(self) -> str:
        """
        Generate NotificationManager
        
        Features:
        - Toast notifications
        - Notification queue
        - Priority system
        - Auto-dismiss
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections;
using System.Collections.Generic;

namespace Game.UI
{
    /// <summary>
    /// Notification manager with queue
    /// </summary>
    public class NotificationManager : MonoBehaviour
    {
        public enum NotificationType
        {
            Info,
            Success,
            Warning,
            Error
        }
        
        [System.Serializable]
        public class Notification
        {
            public string title;
            public string message;
            public Sprite icon;
            public NotificationType type;
            public float duration;
            public int priority;
        }
        
        [System.Serializable]
        public class NotificationStyle
        {
            public Color backgroundColor;
            public Color textColor;
            public Sprite icon;
        }
        
        private static NotificationManager instance;
        public static NotificationManager Instance
        {
            get
            {
                if (instance == null)
                {
                    instance = FindObjectOfType<NotificationManager>();
                }
                return instance;
            }
        }
        
        [Header("UI")]
        [SerializeField] private GameObject notificationPrefab;
        [SerializeField] private Transform notificationContainer;
        [SerializeField] private int maxVisibleNotifications = 5;
        
        [Header("Styles")]
        [SerializeField] private NotificationStyle infoStyle;
        [SerializeField] private NotificationStyle successStyle;
        [SerializeField] private NotificationStyle warningStyle;
        [SerializeField] private NotificationStyle errorStyle;
        
        [Header("Settings")]
        [SerializeField] private float defaultDuration = 3f;
        [SerializeField] private float slideInDuration = 0.3f;
        [SerializeField] private float slideOutDuration = 0.2f;
        
        private Queue<Notification> notificationQueue = new Queue<Notification>();
        private List<GameObject> activeNotifications = new List<GameObject>();
        private bool isShowingNotification = false;
        
        private void Awake()
        {
            if (instance == null)
            {
                instance = this;
            }
            else if (instance != this)
            {
                Destroy(gameObject);
            }
        }
        
        /// <summary>
        /// Show notification
        /// </summary>
        public void ShowNotification(string title, string message, NotificationType type = NotificationType.Info, 
            float duration = -1f, Sprite customIcon = null)
        {
            if (duration < 0f)
            {
                duration = defaultDuration;
            }
            
            Notification notification = new Notification
            {
                title = title,
                message = message,
                type = type,
                duration = duration,
                icon = customIcon,
                priority = 0
            };
            
            notificationQueue.Enqueue(notification);
            
            if (!isShowingNotification)
            {
                StartCoroutine(ProcessQueue());
            }
        }
        
        /// <summary>
        /// Show info notification
        /// </summary>
        public void ShowInfo(string message, float duration = -1f)
        {
            ShowNotification("Info", message, NotificationType.Info, duration);
        }
        
        /// <summary>
        /// Show success notification
        /// </summary>
        public void ShowSuccess(string message, float duration = -1f)
        {
            ShowNotification("Success", message, NotificationType.Success, duration);
        }
        
        /// <summary>
        /// Show warning notification
        /// </summary>
        public void ShowWarning(string message, float duration = -1f)
        {
            ShowNotification("Warning", message, NotificationType.Warning, duration);
        }
        
        /// <summary>
        /// Show error notification
        /// </summary>
        public void ShowError(string message, float duration = -1f)
        {
            ShowNotification("Error", message, NotificationType.Error, duration);
        }
        
        private IEnumerator ProcessQueue()
        {
            isShowingNotification = true;
            
            while (notificationQueue.Count > 0)
            {
                // Wait if too many notifications
                while (activeNotifications.Count >= maxVisibleNotifications)
                {
                    yield return new WaitForSeconds(0.5f);
                }
                
                Notification notification = notificationQueue.Dequeue();
                StartCoroutine(DisplayNotification(notification));
                
                yield return new WaitForSeconds(0.2f);
            }
            
            isShowingNotification = false;
        }
        
        private IEnumerator DisplayNotification(Notification notification)
        {
            GameObject notifObj = Instantiate(notificationPrefab, notificationContainer);
            RectTransform rectTransform = notifObj.GetComponent<RectTransform>();
            
            // Get UI elements
            Image background = notifObj.GetComponent<Image>();
            Text titleText = notifObj.transform.Find("Title")?.GetComponent<Text>();
            Text messageText = notifObj.transform.Find("Message")?.GetComponent<Text>();
            Image iconImage = notifObj.transform.Find("Icon")?.GetComponent<Image>();
            
            // Apply style
            NotificationStyle style = GetStyle(notification.type);
            if (background != null)
            {
                background.color = style.backgroundColor;
            }
            
            if (titleText != null)
            {
                titleText.text = notification.title;
                titleText.color = style.textColor;
            }
            
            if (messageText != null)
            {
                messageText.text = notification.message;
                messageText.color = style.textColor;
            }
            
            if (iconImage != null)
            {
                iconImage.sprite = notification.icon ?? style.icon;
            }
            
            activeNotifications.Add(notifObj);
            
            // Slide in
            yield return StartCoroutine(SlideIn(rectTransform));
            
            // Wait
            yield return new WaitForSeconds(notification.duration);
            
            // Slide out
            yield return StartCoroutine(SlideOut(rectTransform));
            
            activeNotifications.Remove(notifObj);
            Destroy(notifObj);
        }
        
        private IEnumerator SlideIn(RectTransform rectTransform)
        {
            Vector2 startPos = rectTransform.anchoredPosition;
            startPos.x = Screen.width;
            rectTransform.anchoredPosition = startPos;
            
            Vector2 targetPos = startPos;
            targetPos.x = 0f;
            
            float elapsed = 0f;
            
            while (elapsed < slideInDuration)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / slideInDuration;
                rectTransform.anchoredPosition = Vector2.Lerp(startPos, targetPos, t);
                yield return null;
            }
            
            rectTransform.anchoredPosition = targetPos;
        }
        
        private IEnumerator SlideOut(RectTransform rectTransform)
        {
            Vector2 startPos = rectTransform.anchoredPosition;
            Vector2 targetPos = startPos;
            targetPos.x = Screen.width;
            
            float elapsed = 0f;
            
            while (elapsed < slideOutDuration)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / slideOutDuration;
                rectTransform.anchoredPosition = Vector2.Lerp(startPos, targetPos, t);
                yield return null;
            }
        }
        
        private NotificationStyle GetStyle(NotificationType type)
        {
            switch (type)
            {
                case NotificationType.Success:
                    return successStyle;
                case NotificationType.Warning:
                    return warningStyle;
                case NotificationType.Error:
                    return errorStyle;
                default:
                    return infoStyle;
            }
        }
        
        /// <summary>
        /// Clear all notifications
        /// </summary>
        public void ClearAll()
        {
            foreach (var notif in activeNotifications)
            {
                Destroy(notif);
            }
            activeNotifications.Clear();
            notificationQueue.Clear();
        }
    }
}'''
    
    def generate_tutorial_popup(self) -> str:
        """
        Generate TutorialPopup
        
        Features:
        - Step-by-step tutorials
        - Highlight UI elements
        - Arrow indicators
        - Progress tracking
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections;
using System.Collections.Generic;

namespace Game.UI
{
    /// <summary>
    /// Tutorial popup system
    /// </summary>
    public class TutorialPopup : MonoBehaviour
    {
        [System.Serializable]
        public class TutorialStep
        {
            public string title;
            [TextArea(3, 10)]
            public string description;
            public RectTransform highlightTarget;
            public Vector2 popupOffset = Vector2.zero;
            public bool waitForInput = true;
            public float autoContinueDelay = 0f;
        }
        
        [Header("UI Elements")]
        [SerializeField] private GameObject tutorialPanel;
        [SerializeField] private Text titleText;
        [SerializeField] private Text descriptionText;
        [SerializeField] private Button nextButton;
        [SerializeField] private Button skipButton;
        [SerializeField] private Text progressText;
        
        [Header("Highlight")]
        [SerializeField] private Image highlightOverlay;
        [SerializeField] private RectTransform highlightFrame;
        [SerializeField] private float highlightPadding = 10f;
        [SerializeField] private Color overlayColor = new Color(0, 0, 0, 0.8f);
        
        [Header("Arrow")]
        [SerializeField] private GameObject arrow;
        [SerializeField] private float arrowDistance = 50f;
        
        private List<TutorialStep> currentTutorial = new List<TutorialStep>();
        private int currentStepIndex = 0;
        private bool tutorialActive = false;
        
        private void Awake()
        {
            if (nextButton != null)
            {
                nextButton.onClick.AddListener(NextStep);
            }
            
            if (skipButton != null)
            {
                skipButton.onClick.AddListener(EndTutorial);
            }
            
            tutorialPanel.SetActive(false);
        }
        
        /// <summary>
        /// Start tutorial
        /// </summary>
        public void StartTutorial(TutorialStep[] steps)
        {
            currentTutorial.Clear();
            currentTutorial.AddRange(steps);
            currentStepIndex = 0;
            tutorialActive = true;
            
            tutorialPanel.SetActive(true);
            ShowStep(currentStepIndex);
        }
        
        private void ShowStep(int index)
        {
            if (index >= currentTutorial.Count)
            {
                EndTutorial();
                return;
            }
            
            TutorialStep step = currentTutorial[index];
            
            // Update text
            if (titleText != null)
            {
                titleText.text = step.title;
            }
            
            if (descriptionText != null)
            {
                descriptionText.text = step.description;
            }
            
            if (progressText != null)
            {
                progressText.text = $"{index + 1}/{currentTutorial.Count}";
            }
            
            // Update button
            if (nextButton != null)
            {
                Text buttonText = nextButton.GetComponentInChildren<Text>();
                if (buttonText != null)
                {
                    buttonText.text = (index == currentTutorial.Count - 1) ? "Finish" : "Next";
                }
            }
            
            // Highlight target
            if (step.highlightTarget != null)
            {
                HighlightElement(step.highlightTarget);
                PositionPopup(step.highlightTarget, step.popupOffset);
                PositionArrow(step.highlightTarget);
            }
            else
            {
                ClearHighlight();
                CenterPopup();
                if (arrow != null)
                {
                    arrow.SetActive(false);
                }
            }
            
            // Auto-continue
            if (step.autoContinueDelay > 0f)
            {
                StartCoroutine(AutoContinue(step.autoContinueDelay));
            }
        }
        
        private void HighlightElement(RectTransform target)
        {
            if (highlightOverlay != null)
            {
                highlightOverlay.gameObject.SetActive(true);
                highlightOverlay.color = overlayColor;
            }
            
            if (highlightFrame != null)
            {
                highlightFrame.gameObject.SetActive(true);
                
                // Match target size and position
                highlightFrame.position = target.position;
                highlightFrame.sizeDelta = target.sizeDelta + Vector2.one * highlightPadding * 2f;
                
                // Bring to front
                highlightFrame.SetAsLastSibling();
            }
        }
        
        private void ClearHighlight()
        {
            if (highlightOverlay != null)
            {
                highlightOverlay.gameObject.SetActive(false);
            }
            
            if (highlightFrame != null)
            {
                highlightFrame.gameObject.SetActive(false);
            }
        }
        
        private void PositionPopup(RectTransform target, Vector2 offset)
        {
            RectTransform popupRect = tutorialPanel.GetComponent<RectTransform>();
            
            Vector2 targetPos = target.position;
            targetPos += offset;
            
            popupRect.position = targetPos;
        }
        
        private void CenterPopup()
        {
            RectTransform popupRect = tutorialPanel.GetComponent<RectTransform>();
            popupRect.anchoredPosition = Vector2.zero;
        }
        
        private void PositionArrow(RectTransform target)
        {
            if (arrow == null)
                return;
            
            arrow.SetActive(true);
            
            RectTransform arrowRect = arrow.GetComponent<RectTransform>();
            RectTransform popupRect = tutorialPanel.GetComponent<RectTransform>();
            
            Vector2 direction = (Vector2)target.position - (Vector2)popupRect.position;
            direction.Normalize();
            
            arrowRect.position = (Vector2)popupRect.position + direction * arrowDistance;
            
            float angle = Mathf.Atan2(direction.y, direction.x) * Mathf.Rad2Deg;
            arrowRect.rotation = Quaternion.Euler(0f, 0f, angle);
        }
        
        /// <summary>
        /// Next step
        /// </summary>
        public void NextStep()
        {
            currentStepIndex++;
            ShowStep(currentStepIndex);
        }
        
        /// <summary>
        /// Previous step
        /// </summary>
        public void PreviousStep()
        {
            if (currentStepIndex > 0)
            {
                currentStepIndex--;
                ShowStep(currentStepIndex);
            }
        }
        
        private IEnumerator AutoContinue(float delay)
        {
            yield return new WaitForSeconds(delay);
            NextStep();
        }
        
        /// <summary>
        /// End tutorial
        /// </summary>
        public void EndTutorial()
        {
            tutorialActive = false;
            tutorialPanel.SetActive(false);
            ClearHighlight();
            currentTutorial.Clear();
        }
        
        /// <summary>
        /// Check if tutorial is active
        /// </summary>
        public bool IsTutorialActive()
        {
            return tutorialActive;
        }
    }
}'''
    
    def generate_all_dialogue_systems(self) -> dict:
        """Generate all dialogue and notification systems"""
        
        return {
            "DialogueSystem.cs": self.generate_dialogue_system(),
            "NotificationManager.cs": self.generate_notification_manager(),
            "TutorialPopup.cs": self.generate_tutorial_popup()
        }


if __name__ == "__main__":
    generator = DialogueSystemsGenerator()
    
    print("Unity UI Intelligence - Dialogue & Notification Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. DialogueSystem - Dialogue with typewriter effect")
    print("  2. NotificationManager - Toast notifications")
    print("  3. TutorialPopup - Tutorial popup system")
    print("\n" + "=" * 60)
