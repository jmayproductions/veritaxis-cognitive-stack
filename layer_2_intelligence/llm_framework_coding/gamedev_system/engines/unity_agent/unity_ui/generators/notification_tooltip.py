"""
Unity UI System - Notification & Tooltip Generator
Module #179

Generates notification and tooltip display systems.
"""


class NotificationTooltipGenerator:
    """Generator for notification and tooltip systems"""
    
    def generate_notification_system(self) -> str:
        """
        Generate Notification System
        
        Toast-style notifications and alerts
        """
        return '''using UnityEngine;
using UnityEngine.UI;
using TMPro;
using System.Collections;
using System.Collections.Generic;

/// <summary>
/// Notification System - Toast-style notifications and alerts
/// Part of Module #179: Unity UI System
/// </summary>
public class NotificationSystem : MonoBehaviour
{
    [Header("Notification Settings")]
    [SerializeField] private Transform notificationContainer;
    [SerializeField] private GameObject notificationPrefab;
    [SerializeField] private int maxNotifications = 5;
    [SerializeField] private float defaultDuration = 3f;
    
    [Header("Positioning")]
    [SerializeField] private NotificationPosition position = NotificationPosition.TopRight;
    [SerializeField] private float spacing = 10f;
    
    [Header("Animation")]
    [SerializeField] private float slideInDuration = 0.3f;
    [SerializeField] private float fadeOutDuration = 0.5f;
    [SerializeField] private AnimationCurve slideInCurve = AnimationCurve.EaseInOut(0, 0, 1, 1);
    
    [Header("Audio")]
    [SerializeField] private AudioClip notificationSound;
    [SerializeField] private AudioClip warningSound;
    [SerializeField] private AudioClip errorSound;
    
    private Queue<Notification> activeNotifications = new Queue<Notification>();
    private AudioSource audioSource;
    
    private static NotificationSystem instance;
    
    public static NotificationSystem Instance
    {
        get
        {
            if (instance == null)
            {
                instance = FindObjectOfType<NotificationSystem>();
                
                if (instance == null)
                {
                    GameObject obj = new GameObject("NotificationSystem");
                    instance = obj.AddComponent<NotificationSystem>();
                }
            }
            return instance;
        }
    }
    
    public enum NotificationPosition
    {
        TopLeft,
        TopCenter,
        TopRight,
        BottomLeft,
        BottomCenter,
        BottomRight
    }
    
    public enum NotificationType
    {
        Info,
        Success,
        Warning,
        Error
    }
    
    private void Awake()
    {
        if (instance != null && instance != this)
        {
            Destroy(gameObject);
            return;
        }
        
        instance = this;
        DontDestroyOnLoad(gameObject);
        
        audioSource = gameObject.AddComponent<AudioSource>();
    }
    
    /// <summary>
    /// Show notification
    /// </summary>
    public void ShowNotification(string message, NotificationType type = NotificationType.Info, float duration = -1f)
    {
        if (notificationPrefab == null || notificationContainer == null)
        {
            Debug.LogWarning("Notification prefab or container not set");
            return;
        }
        
        // Remove oldest notification if at max
        if (activeNotifications.Count >= maxNotifications)
        {
            var oldest = activeNotifications.Dequeue();
            if (oldest != null)
            {
                Destroy(oldest.gameObject);
            }
        }
        
        // Create notification
        GameObject notifObj = Instantiate(notificationPrefab, notificationContainer);
        Notification notification = notifObj.GetComponent<Notification>();
        
        if (notification == null)
        {
            notification = notifObj.AddComponent<Notification>();
        }
        
        // Initialize notification
        float displayDuration = duration > 0 ? duration : defaultDuration;
        notification.Initialize(message, type, displayDuration);
        
        activeNotifications.Enqueue(notification);
        
        // Play sound
        PlayNotificationSound(type);
        
        // Animate in
        StartCoroutine(AnimateNotificationIn(notification));
        
        // Auto-dismiss after duration
        StartCoroutine(DismissAfterDelay(notification, displayDuration));
    }
    
    /// <summary>
    /// Show info notification
    /// </summary>
    public void ShowInfo(string message, float duration = -1f)
    {
        ShowNotification(message, NotificationType.Info, duration);
    }
    
    /// <summary>
    /// Show success notification
    /// </summary>
    public void ShowSuccess(string message, float duration = -1f)
    {
        ShowNotification(message, NotificationType.Success, duration);
    }
    
    /// <summary>
    /// Show warning notification
    /// </summary>
    public void ShowWarning(string message, float duration = -1f)
    {
        ShowNotification(message, NotificationType.Warning, duration);
    }
    
    /// <summary>
    /// Show error notification
    /// </summary>
    public void ShowError(string message, float duration = -1f)
    {
        ShowNotification(message, NotificationType.Error, duration);
    }
    
    /// <summary>
    /// Animate notification in
    /// </summary>
    private IEnumerator AnimateNotificationIn(Notification notification)
    {
        if (notification == null) yield break;
        
        RectTransform rect = notification.GetComponent<RectTransform>();
        CanvasGroup canvasGroup = notification.GetComponent<CanvasGroup>();
        
        if (canvasGroup == null)
        {
            canvasGroup = notification.gameObject.AddComponent<CanvasGroup>();
        }
        
        Vector2 startPos = rect.anchoredPosition;
        Vector2 targetPos = startPos;
        
        // Determine slide direction based on position
        switch (position)
        {
            case NotificationPosition.TopRight:
            case NotificationPosition.BottomRight:
                startPos.x += 300f;
                break;
            case NotificationPosition.TopLeft:
            case NotificationPosition.BottomLeft:
                startPos.x -= 300f;
                break;
        }
        
        rect.anchoredPosition = startPos;
        canvasGroup.alpha = 0f;
        
        float elapsed = 0f;
        
        while (elapsed < slideInDuration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = slideInCurve.Evaluate(elapsed / slideInDuration);
            
            rect.anchoredPosition = Vector2.Lerp(startPos, targetPos, t);
            canvasGroup.alpha = t;
            
            yield return null;
        }
        
        rect.anchoredPosition = targetPos;
        canvasGroup.alpha = 1f;
    }
    
    /// <summary>
    /// Dismiss notification after delay
    /// </summary>
    private IEnumerator DismissAfterDelay(Notification notification, float delay)
    {
        yield return new WaitForSecondsRealtime(delay);
        
        if (notification != null)
        {
            DismissNotification(notification);
        }
    }
    
    /// <summary>
    /// Dismiss notification
    /// </summary>
    public void DismissNotification(Notification notification)
    {
        if (notification == null) return;
        
        StartCoroutine(AnimateNotificationOut(notification));
    }
    
    /// <summary>
    /// Animate notification out
    /// </summary>
    private IEnumerator AnimateNotificationOut(Notification notification)
    {
        if (notification == null) yield break;
        
        CanvasGroup canvasGroup = notification.GetComponent<CanvasGroup>();
        if (canvasGroup == null) yield break;
        
        float elapsed = 0f;
        
        while (elapsed < fadeOutDuration)
        {
            elapsed += Time.unscaledDeltaTime;
            canvasGroup.alpha = 1f - (elapsed / fadeOutDuration);
            yield return null;
        }
        
        if (activeNotifications.Contains(notification))
        {
            // Remove from queue (requires conversion to list)
            var list = new List<Notification>(activeNotifications);
            list.Remove(notification);
            activeNotifications = new Queue<Notification>(list);
        }
        
        Destroy(notification.gameObject);
    }
    
    /// <summary>
    /// Play notification sound
    /// </summary>
    private void PlayNotificationSound(NotificationType type)
    {
        AudioClip clip = null;
        
        switch (type)
        {
            case NotificationType.Warning:
                clip = warningSound ?? notificationSound;
                break;
            case NotificationType.Error:
                clip = errorSound ?? notificationSound;
                break;
            default:
                clip = notificationSound;
                break;
        }
        
        if (clip != null && audioSource != null)
        {
            audioSource.PlayOneShot(clip);
        }
    }
    
    /// <summary>
    /// Clear all notifications
    /// </summary>
    public void ClearAllNotifications()
    {
        while (activeNotifications.Count > 0)
        {
            var notification = activeNotifications.Dequeue();
            if (notification != null)
            {
                Destroy(notification.gameObject);
            }
        }
    }
}

/// <summary>
/// Notification - Individual notification component
/// </summary>
public class Notification : MonoBehaviour
{
    [Header("UI References")]
    [SerializeField] private TextMeshProUGUI messageText;
    [SerializeField] private Image backgroundImage;
    [SerializeField] private Image iconImage;
    [SerializeField] private Button closeButton;
    
    [Header("Type Colors")]
    [SerializeField] private Color infoColor = new Color(0.2f, 0.6f, 1f);
    [SerializeField] private Color successColor = new Color(0.2f, 0.8f, 0.2f);
    [SerializeField] private Color warningColor = new Color(1f, 0.8f, 0.2f);
    [SerializeField] private Color errorColor = new Color(1f, 0.3f, 0.3f);
    
    [Header("Icons")]
    [SerializeField] private Sprite infoIcon;
    [SerializeField] private Sprite successIcon;
    [SerializeField] private Sprite warningIcon;
    [SerializeField] private Sprite errorIcon;
    
    private NotificationSystem.NotificationType type;
    
    private void Awake()
    {
        if (closeButton != null)
        {
            closeButton.onClick.AddListener(OnCloseClicked);
        }
    }
    
    /// <summary>
    /// Initialize notification
    /// </summary>
    public void Initialize(string message, NotificationSystem.NotificationType notificationType, float duration)
    {
        type = notificationType;
        
        // Set message
        if (messageText != null)
        {
            messageText.text = message;
        }
        
        // Set colors and icon based on type
        Color typeColor = infoColor;
        Sprite typeIcon = infoIcon;
        
        switch (notificationType)
        {
            case NotificationSystem.NotificationType.Success:
                typeColor = successColor;
                typeIcon = successIcon;
                break;
            case NotificationSystem.NotificationType.Warning:
                typeColor = warningColor;
                typeIcon = warningIcon;
                break;
            case NotificationSystem.NotificationType.Error:
                typeColor = errorColor;
                typeIcon = errorIcon;
                break;
        }
        
        if (backgroundImage != null)
        {
            backgroundImage.color = typeColor;
        }
        
        if (iconImage != null)
        {
            iconImage.sprite = typeIcon;
        }
    }
    
    /// <summary>
    /// Handle close button click
    /// </summary>
    private void OnCloseClicked()
    {
        NotificationSystem.Instance?.DismissNotification(this);
    }
}
'''
    
    def generate_tooltip_system(self) -> str:
        """
        Generate Tooltip System
        
        Dynamic tooltips for UI elements
        """
        return '''using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using TMPro;
using System.Collections;

/// <summary>
/// Tooltip System - Dynamic tooltips for UI elements
/// Part of Module #179: Unity UI System
/// </summary>
public class TooltipSystem : MonoBehaviour
{
    [Header("Tooltip UI")]
    [SerializeField] private GameObject tooltipPanel;
    [SerializeField] private TextMeshProUGUI titleText;
    [SerializeField] private TextMeshProUGUI descriptionText;
    [SerializeField] private RectTransform tooltipRect;
    [SerializeField] private CanvasGroup canvasGroup;
    
    [Header("Settings")]
    [SerializeField] private float showDelay = 0.5f;
    [SerializeField] private float fadeInDuration = 0.2f;
    [SerializeField] private Vector2 offset = new Vector2(10f, -10f);
    [SerializeField] private bool followCursor = true;
    
    [Header("Padding")]
    [SerializeField] private float screenEdgePadding = 10f;
    
    private bool isShowing = false;
    private Coroutine showCoroutine;
    private Coroutine fadeCoroutine;
    
    private static TooltipSystem instance;
    
    public static TooltipSystem Instance
    {
        get
        {
            if (instance == null)
            {
                instance = FindObjectOfType<TooltipSystem>();
                
                if (instance == null)
                {
                    Debug.LogWarning("No TooltipSystem found in scene");
                }
            }
            return instance;
        }
    }
    
    private void Awake()
    {
        if (instance != null && instance != this)
        {
            Destroy(gameObject);
            return;
        }
        
        instance = this;
        
        if (tooltipPanel != null)
        {
            tooltipPanel.SetActive(false);
        }
        
        if (canvasGroup == null && tooltipPanel != null)
        {
            canvasGroup = tooltipPanel.GetComponent<CanvasGroup>();
            if (canvasGroup == null)
            {
                canvasGroup = tooltipPanel.AddComponent<CanvasGroup>();
            }
        }
    }
    
    private void Update()
    {
        if (isShowing && followCursor)
        {
            UpdateTooltipPosition();
        }
    }
    
    /// <summary>
    /// Show tooltip
    /// </summary>
    public void ShowTooltip(string title, string description = "", float delay = -1f)
    {
        if (showCoroutine != null)
        {
            StopCoroutine(showCoroutine);
        }
        
        float actualDelay = delay >= 0 ? delay : showDelay;
        showCoroutine = StartCoroutine(ShowTooltipDelayed(title, description, actualDelay));
    }
    
    /// <summary>
    /// Show tooltip with delay
    /// </summary>
    private IEnumerator ShowTooltipDelayed(string title, string description, float delay)
    {
        yield return new WaitForSecondsRealtime(delay);
        
        // Set text
        if (titleText != null)
        {
            titleText.text = title;
            titleText.gameObject.SetActive(!string.IsNullOrEmpty(title));
        }
        
        if (descriptionText != null)
        {
            descriptionText.text = description;
            descriptionText.gameObject.SetActive(!string.IsNullOrEmpty(description));
        }
        
        // Force layout rebuild
        if (tooltipPanel != null)
        {
            LayoutRebuilder.ForceRebuildLayoutImmediate(tooltipRect);
        }
        
        // Position tooltip
        UpdateTooltipPosition();
        
        // Show panel
        if (tooltipPanel != null)
        {
            tooltipPanel.SetActive(true);
        }
        
        isShowing = true;
        
        // Fade in
        if (fadeCoroutine != null)
        {
            StopCoroutine(fadeCoroutine);
        }
        fadeCoroutine = StartCoroutine(FadeIn());
    }
    
    /// <summary>
    /// Hide tooltip
    /// </summary>
    public void HideTooltip()
    {
        if (showCoroutine != null)
        {
            StopCoroutine(showCoroutine);
            showCoroutine = null;
        }
        
        if (fadeCoroutine != null)
        {
            StopCoroutine(fadeCoroutine);
        }
        
        isShowing = false;
        
        if (tooltipPanel != null)
        {
            tooltipPanel.SetActive(false);
        }
        
        if (canvasGroup != null)
        {
            canvasGroup.alpha = 0f;
        }
    }
    
    /// <summary>
    /// Update tooltip position
    /// </summary>
    private void UpdateTooltipPosition()
    {
        if (tooltipRect == null) return;
        
        Vector2 mousePosition = Input.mousePosition;
        Vector2 position = mousePosition + offset;
        
        // Get canvas
        Canvas canvas = tooltipRect.GetComponentInParent<Canvas>();
        if (canvas == null) return;
        
        RectTransform canvasRect = canvas.GetComponent<RectTransform>();
        
        // Convert to canvas space
        RectTransformUtility.ScreenPointToLocalPointInRectangle(
            canvasRect,
            position,
            canvas.worldCamera,
            out Vector2 localPoint
        );
        
        // Calculate bounds
        Vector2 tooltipSize = tooltipRect.sizeDelta;
        Vector2 canvasSize = canvasRect.sizeDelta;
        
        // Clamp to screen edges
        float minX = -canvasSize.x / 2f + screenEdgePadding;
        float maxX = canvasSize.x / 2f - tooltipSize.x - screenEdgePadding;
        float minY = -canvasSize.y / 2f + screenEdgePadding;
        float maxY = canvasSize.y / 2f - tooltipSize.y - screenEdgePadding;
        
        localPoint.x = Mathf.Clamp(localPoint.x, minX, maxX);
        localPoint.y = Mathf.Clamp(localPoint.y, minY, maxY);
        
        tooltipRect.anchoredPosition = localPoint;
    }
    
    /// <summary>
    /// Fade in animation
    /// </summary>
    private IEnumerator FadeIn()
    {
        if (canvasGroup == null) yield break;
        
        float elapsed = 0f;
        
        while (elapsed < fadeInDuration)
        {
            elapsed += Time.unscaledDeltaTime;
            canvasGroup.alpha = Mathf.Clamp01(elapsed / fadeInDuration);
            yield return null;
        }
        
        canvasGroup.alpha = 1f;
    }
    
    /// <summary>
    /// Check if tooltip is showing
    /// </summary>
    public bool IsShowing()
    {
        return isShowing;
    }
}

/// <summary>
/// Tooltip Trigger - Component for UI elements with tooltips
/// </summary>
public class TooltipTrigger : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler
{
    [Header("Tooltip Content")]
    [SerializeField] private string tooltipTitle;
    [TextArea(2, 4)]
    [SerializeField] private string tooltipDescription;
    [SerializeField] private float showDelay = 0.5f;
    
    [Header("Dynamic Content")]
    [SerializeField] private bool useDynamicContent = false;
    
    /// <summary>
    /// Handle pointer enter
    /// </summary>
    public void OnPointerEnter(PointerEventData eventData)
    {
        if (TooltipSystem.Instance == null) return;
        
        string title = tooltipTitle;
        string description = tooltipDescription;
        
        if (useDynamicContent)
        {
            GetDynamicContent(out title, out description);
        }
        
        TooltipSystem.Instance.ShowTooltip(title, description, showDelay);
    }
    
    /// <summary>
    /// Handle pointer exit
    /// </summary>
    public void OnPointerExit(PointerEventData eventData)
    {
        if (TooltipSystem.Instance != null)
        {
            TooltipSystem.Instance.HideTooltip();
        }
    }
    
    /// <summary>
    /// Get dynamic tooltip content
    /// Override this method for dynamic tooltips
    /// </summary>
    protected virtual void GetDynamicContent(out string title, out string description)
    {
        title = tooltipTitle;
        description = tooltipDescription;
    }
    
    /// <summary>
    /// Set tooltip content
    /// </summary>
    public void SetTooltip(string title, string description = "")
    {
        tooltipTitle = title;
        tooltipDescription = description;
    }
}

/// <summary>
/// Item Tooltip Trigger - Specialized tooltip for items
/// </summary>
public class ItemTooltipTrigger : TooltipTrigger
{
    [Header("Item Data")]
    [SerializeField] private string itemName;
    [SerializeField] private string itemType;
    [SerializeField] private int itemLevel;
    [SerializeField] private string[] itemStats;
    [TextArea(2, 3)]
    [SerializeField] private string itemDescription;
    
    protected override void GetDynamicContent(out string title, out string description)
    {
        // Build title
        title = $"{itemName} ({itemType})";
        
        // Build description
        System.Text.StringBuilder sb = new System.Text.StringBuilder();
        
        if (itemLevel > 0)
        {
            sb.AppendLine($"Level {itemLevel}");
            sb.AppendLine();
        }
        
        if (itemStats != null && itemStats.Length > 0)
        {
            foreach (var stat in itemStats)
            {
                sb.AppendLine(stat);
            }
            sb.AppendLine();
        }
        
        if (!string.IsNullOrEmpty(itemDescription))
        {
            sb.Append(itemDescription);
        }
        
        description = sb.ToString().Trim();
    }
    
    /// <summary>
    /// Set item data
    /// </summary>
    public void SetItemData(string name, string type, int level, string[] stats, string desc)
    {
        itemName = name;
        itemType = type;
        itemLevel = level;
        itemStats = stats;
        itemDescription = desc;
    }
}
'''
    
    def generate_all_notification_tooltip_systems(self) -> dict:
        """Generate all notification and tooltip systems"""
        return {
            "NotificationSystem.cs": self.generate_notification_system(),
            "TooltipSystem.cs": self.generate_tooltip_system(),
        }
