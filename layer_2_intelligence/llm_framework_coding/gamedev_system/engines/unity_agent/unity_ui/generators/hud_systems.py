"""
Unity UI Intelligence - HUD & Health Bar Systems
Module #170

Generates Unity C# code for HUD elements:
- Health bars
- Progress bars
- Damage numbers
- Minimap
"""


class HUDSystemsGenerator:
    """Generate Unity C# code for HUD systems"""
    
    def __init__(self):
        self.namespace = "Game.UI"
    
    def generate_health_bar(self) -> str:
        """
        Generate HealthBar
        
        Features:
        - Smooth fill animation
        - Damage flash effect
        - Color gradient
        - Shake on damage
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections;

namespace Game.UI
{
    /// <summary>
    /// Health bar with smooth animations
    /// </summary>
    public class HealthBar : MonoBehaviour
    {
        [Header("UI Elements")]
        [SerializeField] private Image fillImage;
        [SerializeField] private Image backgroundImage;
        [SerializeField] private Text healthText;
        
        [Header("Settings")]
        [SerializeField] private float smoothSpeed = 5f;
        [SerializeField] private bool showText = true;
        [SerializeField] private bool usePercentage = false;
        
        [Header("Colors")]
        [SerializeField] private Gradient healthGradient;
        [SerializeField] private Color damageFlashColor = Color.white;
        [SerializeField] private float flashDuration = 0.1f;
        
        [Header("Effects")]
        [SerializeField] private bool shakeOnDamage = true;
        [SerializeField] private float shakeIntensity = 5f;
        [SerializeField] private float shakeDuration = 0.2f;
        
        private float currentHealth;
        private float maxHealth;
        private float targetFillAmount;
        private Vector3 originalPosition;
        
        private void Awake()
        {
            originalPosition = transform.localPosition;
        }
        
        /// <summary>
        /// Initialize health bar
        /// </summary>
        public void Initialize(float maxHP)
        {
            maxHealth = maxHP;
            currentHealth = maxHP;
            targetFillAmount = 1f;
            UpdateDisplay(true);
        }
        
        /// <summary>
        /// Set health
        /// </summary>
        public void SetHealth(float health, bool immediate = false)
        {
            float previousHealth = currentHealth;
            currentHealth = Mathf.Clamp(health, 0f, maxHealth);
            targetFillAmount = currentHealth / maxHealth;
            
            if (immediate)
            {
                fillImage.fillAmount = targetFillAmount;
            }
            
            UpdateDisplay(immediate);
            
            // Effects on damage
            if (currentHealth < previousHealth)
            {
                StartCoroutine(DamageFlash());
                if (shakeOnDamage)
                {
                    StartCoroutine(Shake());
                }
            }
        }
        
        /// <summary>
        /// Adjust health by delta
        /// </summary>
        public void ModifyHealth(float delta)
        {
            SetHealth(currentHealth + delta);
        }
        
        private void Update()
        {
            // Smooth fill animation
            if (Mathf.Abs(fillImage.fillAmount - targetFillAmount) > 0.001f)
            {
                fillImage.fillAmount = Mathf.Lerp(
                    fillImage.fillAmount,
                    targetFillAmount,
                    Time.deltaTime * smoothSpeed
                );
                
                UpdateColor();
            }
        }
        
        private void UpdateDisplay(bool immediate)
        {
            if (immediate)
            {
                fillImage.fillAmount = targetFillAmount;
            }
            
            UpdateColor();
            UpdateText();
        }
        
        private void UpdateColor()
        {
            if (healthGradient != null && fillImage != null)
            {
                fillImage.color = healthGradient.Evaluate(fillImage.fillAmount);
            }
        }
        
        private void UpdateText()
        {
            if (healthText != null && showText)
            {
                if (usePercentage)
                {
                    int percentage = Mathf.RoundToInt((currentHealth / maxHealth) * 100f);
                    healthText.text = $"{percentage}%";
                }
                else
                {
                    healthText.text = $"{Mathf.RoundToInt(currentHealth)}/{Mathf.RoundToInt(maxHealth)}";
                }
            }
        }
        
        private IEnumerator DamageFlash()
        {
            Color originalColor = fillImage.color;
            fillImage.color = damageFlashColor;
            
            yield return new WaitForSeconds(flashDuration);
            
            fillImage.color = originalColor;
            UpdateColor();
        }
        
        private IEnumerator Shake()
        {
            float elapsed = 0f;
            
            while (elapsed < shakeDuration)
            {
                elapsed += Time.deltaTime;
                
                float x = Random.Range(-1f, 1f) * shakeIntensity;
                float y = Random.Range(-1f, 1f) * shakeIntensity;
                
                transform.localPosition = originalPosition + new Vector3(x, y, 0f);
                
                yield return null;
            }
            
            transform.localPosition = originalPosition;
        }
        
        /// <summary>
        /// Get current health
        /// </summary>
        public float GetHealth()
        {
            return currentHealth;
        }
        
        /// <summary>
        /// Get health percentage (0-1)
        /// </summary>
        public float GetHealthPercentage()
        {
            return currentHealth / maxHealth;
        }
    }
}'''
    
    def generate_progress_bar(self) -> str:
        """
        Generate ProgressBar
        
        Features:
        - Radial/linear fill
        - Auto-hide when complete
        - Pulse animation
        - Label text
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections;

namespace Game.UI
{
    /// <summary>
    /// Generic progress bar
    /// </summary>
    public class ProgressBar : MonoBehaviour
    {
        public enum FillMode
        {
            Linear,
            Radial
        }
        
        [Header("UI Elements")]
        [SerializeField] private Image fillImage;
        [SerializeField] private Text labelText;
        [SerializeField] private Text percentageText;
        
        [Header("Settings")]
        [SerializeField] private FillMode fillMode = FillMode.Linear;
        [SerializeField] private float smoothSpeed = 5f;
        [SerializeField] private bool autoHideWhenComplete = false;
        [SerializeField] private float hideDelay = 0.5f;
        
        [Header("Animation")]
        [SerializeField] private bool pulseWhenActive = false;
        [SerializeField] private float pulseSpeed = 2f;
        [SerializeField] private float pulseAmount = 0.1f;
        
        [Header("Colors")]
        [SerializeField] private Color incompleteColor = Color.yellow;
        [SerializeField] private Color completeColor = Color.green;
        
        private float currentProgress = 0f;
        private float targetProgress = 0f;
        private bool isComplete = false;
        private CanvasGroup canvasGroup;
        
        private void Awake()
        {
            canvasGroup = GetComponent<CanvasGroup>();
            if (canvasGroup == null)
            {
                canvasGroup = gameObject.AddComponent<CanvasGroup>();
            }
            
            SetupFillMode();
        }
        
        private void SetupFillMode()
        {
            if (fillImage != null)
            {
                if (fillMode == FillMode.Linear)
                {
                    fillImage.type = Image.Type.Filled;
                    fillImage.fillMethod = Image.FillMethod.Horizontal;
                }
                else if (fillMode == FillMode.Radial)
                {
                    fillImage.type = Image.Type.Filled;
                    fillImage.fillMethod = Image.FillMethod.Radial360;
                }
            }
        }
        
        private void Update()
        {
            // Smooth progress
            if (Mathf.Abs(currentProgress - targetProgress) > 0.001f)
            {
                currentProgress = Mathf.Lerp(
                    currentProgress,
                    targetProgress,
                    Time.deltaTime * smoothSpeed
                );
                
                UpdateDisplay();
            }
            
            // Pulse animation
            if (pulseWhenActive && targetProgress > 0f && targetProgress < 1f)
            {
                float scale = 1f + Mathf.Sin(Time.time * pulseSpeed) * pulseAmount;
                fillImage.transform.localScale = Vector3.one * scale;
            }
            else
            {
                fillImage.transform.localScale = Vector3.one;
            }
        }
        
        /// <summary>
        /// Set progress (0-1)
        /// </summary>
        public void SetProgress(float progress, bool immediate = false)
        {
            targetProgress = Mathf.Clamp01(progress);
            
            if (immediate)
            {
                currentProgress = targetProgress;
                UpdateDisplay();
            }
            
            // Check completion
            if (targetProgress >= 1f && !isComplete)
            {
                isComplete = true;
                OnComplete();
            }
            else if (targetProgress < 1f)
            {
                isComplete = false;
            }
        }
        
        /// <summary>
        /// Set label text
        /// </summary>
        public void SetLabel(string label)
        {
            if (labelText != null)
            {
                labelText.text = label;
            }
        }
        
        private void UpdateDisplay()
        {
            if (fillImage != null)
            {
                fillImage.fillAmount = currentProgress;
                fillImage.color = Color.Lerp(incompleteColor, completeColor, currentProgress);
            }
            
            if (percentageText != null)
            {
                int percentage = Mathf.RoundToInt(currentProgress * 100f);
                percentageText.text = $"{percentage}%";
            }
        }
        
        private void OnComplete()
        {
            if (autoHideWhenComplete)
            {
                StartCoroutine(HideAfterDelay());
            }
        }
        
        private IEnumerator HideAfterDelay()
        {
            yield return new WaitForSeconds(hideDelay);
            
            float elapsed = 0f;
            float duration = 0.3f;
            
            while (elapsed < duration)
            {
                elapsed += Time.deltaTime;
                canvasGroup.alpha = Mathf.Lerp(1f, 0f, elapsed / duration);
                yield return null;
            }
            
            gameObject.SetActive(false);
        }
        
        /// <summary>
        /// Show progress bar
        /// </summary>
        public void Show()
        {
            gameObject.SetActive(true);
            canvasGroup.alpha = 1f;
        }
        
        /// <summary>
        /// Reset progress
        /// </summary>
        public void Reset()
        {
            currentProgress = 0f;
            targetProgress = 0f;
            isComplete = false;
            UpdateDisplay();
        }
    }
}'''
    
    def generate_damage_numbers(self) -> str:
        """
        Generate DamageNumbers
        
        Features:
        - Floating damage text
        - Color coding (damage/heal)
        - Bounce animation
        - Auto-pooling
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections;
using System.Collections.Generic;

namespace Game.UI
{
    /// <summary>
    /// Floating damage numbers
    /// </summary>
    public class DamageNumbers : MonoBehaviour
    {
        [System.Serializable]
        public class DamageNumberSettings
        {
            public Color normalColor = Color.white;
            public Color criticalColor = Color.yellow;
            public Color healColor = Color.green;
            public float fontSize = 24f;
            public float floatSpeed = 100f;
            public float lifetime = 1.5f;
            public bool randomSpread = true;
            public float spreadAmount = 50f;
        }
        
        [Header("Prefab")]
        [SerializeField] private GameObject damageNumberPrefab;
        
        [Header("Settings")]
        [SerializeField] private DamageNumberSettings settings;
        
        [Header("Pool")]
        [SerializeField] private int poolSize = 20;
        
        private Queue<GameObject> pool = new Queue<GameObject>();
        private Canvas canvas;
        
        private void Awake()
        {
            canvas = GetComponentInParent<Canvas>();
            InitializePool();
        }
        
        private void InitializePool()
        {
            for (int i = 0; i < poolSize; i++)
            {
                CreateNumber();
            }
        }
        
        private GameObject CreateNumber()
        {
            GameObject numberObj;
            
            if (damageNumberPrefab != null)
            {
                numberObj = Instantiate(damageNumberPrefab, transform);
            }
            else
            {
                numberObj = new GameObject("DamageNumber");
                numberObj.transform.SetParent(transform);
                
                Text text = numberObj.AddComponent<Text>();
                text.font = Resources.GetBuiltinResource<Font>("Arial.ttf");
                text.fontSize = 24;
                text.alignment = TextAnchor.MiddleCenter;
                
                Outline outline = numberObj.AddComponent<Outline>();
                outline.effectColor = Color.black;
            }
            
            numberObj.SetActive(false);
            pool.Enqueue(numberObj);
            
            return numberObj;
        }
        
        private GameObject GetNumber()
        {
            if (pool.Count == 0)
            {
                return CreateNumber();
            }
            
            return pool.Dequeue();
        }
        
        private void ReturnNumber(GameObject numberObj)
        {
            numberObj.SetActive(false);
            pool.Enqueue(numberObj);
        }
        
        /// <summary>
        /// Show damage number
        /// </summary>
        public void ShowDamage(Vector3 worldPosition, float damage, bool isCritical = false)
        {
            ShowNumber(worldPosition, Mathf.RoundToInt(damage).ToString(), 
                isCritical ? settings.criticalColor : settings.normalColor, 
                isCritical ? settings.fontSize * 1.5f : settings.fontSize);
        }
        
        /// <summary>
        /// Show heal number
        /// </summary>
        public void ShowHeal(Vector3 worldPosition, float healAmount)
        {
            ShowNumber(worldPosition, $"+{Mathf.RoundToInt(healAmount)}", 
                settings.healColor, settings.fontSize);
        }
        
        /// <summary>
        /// Show custom text
        /// </summary>
        public void ShowText(Vector3 worldPosition, string text, Color color)
        {
            ShowNumber(worldPosition, text, color, settings.fontSize);
        }
        
        private void ShowNumber(Vector3 worldPosition, string text, Color color, float fontSize)
        {
            GameObject numberObj = GetNumber();
            RectTransform rectTransform = numberObj.GetComponent<RectTransform>();
            Text textComponent = numberObj.GetComponent<Text>();
            
            // Convert world to screen position
            Vector2 screenPos = RectTransformUtility.WorldToScreenPoint(
                Camera.main, worldPosition);
            
            Vector2 localPos;
            RectTransformUtility.ScreenPointToLocalPointInRectangle(
                canvas.GetComponent<RectTransform>(),
                screenPos,
                canvas.worldCamera,
                out localPos
            );
            
            // Apply random spread
            if (settings.randomSpread)
            {
                localPos.x += Random.Range(-settings.spreadAmount, settings.spreadAmount);
                localPos.y += Random.Range(-settings.spreadAmount * 0.5f, settings.spreadAmount * 0.5f);
            }
            
            rectTransform.anchoredPosition = localPos;
            
            // Setup text
            textComponent.text = text;
            textComponent.color = color;
            textComponent.fontSize = Mathf.RoundToInt(fontSize);
            
            numberObj.SetActive(true);
            
            StartCoroutine(AnimateNumber(numberObj, rectTransform));
        }
        
        private IEnumerator AnimateNumber(GameObject numberObj, RectTransform rectTransform)
        {
            Text textComponent = numberObj.GetComponent<Text>();
            Vector2 startPos = rectTransform.anchoredPosition;
            float elapsed = 0f;
            
            while (elapsed < settings.lifetime)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / settings.lifetime;
                
                // Float upward
                Vector2 newPos = startPos;
                newPos.y += settings.floatSpeed * elapsed;
                rectTransform.anchoredPosition = newPos;
                
                // Scale bounce
                float scale = 1f + Mathf.Sin(t * Mathf.PI * 2f) * 0.2f;
                rectTransform.localScale = Vector3.one * scale;
                
                // Fade out
                Color color = textComponent.color;
                color.a = 1f - t;
                textComponent.color = color;
                
                yield return null;
            }
            
            ReturnNumber(numberObj);
        }
    }
}'''
    
    def generate_minimap(self) -> str:
        """
        Generate Minimap
        
        Features:
        - Follow player
        - Show icons
        - Zoom control
        - Rotate with player
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections.Generic;

namespace Game.UI
{
    /// <summary>
    /// Minimap system
    /// </summary>
    public class Minimap : MonoBehaviour
    {
        [System.Serializable]
        public class MinimapIcon
        {
            public Transform target;
            public Sprite icon;
            public Color color = Color.white;
            public float size = 10f;
            [HideInInspector] public RectTransform uiElement;
        }
        
        [Header("Camera")]
        [SerializeField] private Camera minimapCamera;
        [SerializeField] private Transform followTarget;
        
        [Header("UI")]
        [SerializeField] private RectTransform minimapRect;
        [SerializeField] private Image playerIcon;
        
        [Header("Settings")]
        [SerializeField] private float zoomLevel = 50f;
        [SerializeField] private float minZoom = 20f;
        [SerializeField] private float maxZoom = 100f;
        [SerializeField] private bool rotateWithPlayer = true;
        [SerializeField] private float cameraHeight = 100f;
        
        [Header("Icons")]
        [SerializeField] private GameObject iconPrefab;
        [SerializeField] private List<MinimapIcon> icons = new List<MinimapIcon>();
        
        private Dictionary<Transform, MinimapIcon> iconMap = new Dictionary<Transform, MinimapIcon>();
        
        private void Start()
        {
            SetupMinimapCamera();
            SetupIcons();
        }
        
        private void LateUpdate()
        {
            UpdateCameraPosition();
            UpdateIcons();
        }
        
        private void SetupMinimapCamera()
        {
            if (minimapCamera == null)
                return;
            
            minimapCamera.orthographic = true;
            minimapCamera.orthographicSize = zoomLevel;
            minimapCamera.transform.rotation = Quaternion.Euler(90f, 0f, 0f);
        }
        
        private void SetupIcons()
        {
            foreach (var icon in icons)
            {
                if (icon.target != null)
                {
                    CreateIconUI(icon);
                    iconMap[icon.target] = icon;
                }
            }
        }
        
        private void CreateIconUI(MinimapIcon icon)
        {
            GameObject iconObj;
            
            if (iconPrefab != null)
            {
                iconObj = Instantiate(iconPrefab, minimapRect);
            }
            else
            {
                iconObj = new GameObject($"Icon_{icon.target.name}");
                iconObj.transform.SetParent(minimapRect);
                
                Image image = iconObj.AddComponent<Image>();
                image.sprite = icon.icon;
                image.color = icon.color;
            }
            
            RectTransform rect = iconObj.GetComponent<RectTransform>();
            rect.sizeDelta = Vector2.one * icon.size;
            
            icon.uiElement = rect;
        }
        
        private void UpdateCameraPosition()
        {
            if (followTarget == null || minimapCamera == null)
                return;
            
            // Follow target
            Vector3 pos = followTarget.position;
            pos.y = cameraHeight;
            minimapCamera.transform.position = pos;
            
            // Rotate with player
            if (rotateWithPlayer)
            {
                float yRotation = followTarget.eulerAngles.y;
                minimapCamera.transform.rotation = Quaternion.Euler(90f, yRotation, 0f);
                
                // Rotate minimap rect inverse
                if (minimapRect != null)
                {
                    minimapRect.rotation = Quaternion.Euler(0f, 0f, -yRotation);
                }
            }
        }
        
        private void UpdateIcons()
        {
            foreach (var icon in icons)
            {
                if (icon.target == null || icon.uiElement == null)
                    continue;
                
                // Convert world position to minimap position
                Vector3 targetPos = icon.target.position;
                Vector3 playerPos = followTarget.position;
                
                Vector3 offset = targetPos - playerPos;
                offset.y = 0f;
                
                // Scale by zoom
                Vector2 minimapPos = new Vector2(offset.x, offset.z);
                minimapPos *= minimapRect.rect.width / (zoomLevel * 2f);
                
                icon.uiElement.anchoredPosition = minimapPos;
                
                // Hide if out of range
                float distance = offset.magnitude;
                bool inRange = distance <= zoomLevel;
                icon.uiElement.gameObject.SetActive(inRange);
            }
        }
        
        /// <summary>
        /// Set zoom level
        /// </summary>
        public void SetZoom(float zoom)
        {
            zoomLevel = Mathf.Clamp(zoom, minZoom, maxZoom);
            if (minimapCamera != null)
            {
                minimapCamera.orthographicSize = zoomLevel;
            }
        }
        
        /// <summary>
        /// Add icon to minimap
        /// </summary>
        public void AddIcon(Transform target, Sprite icon, Color color)
        {
            MinimapIcon newIcon = new MinimapIcon
            {
                target = target,
                icon = icon,
                color = color,
                size = 10f
            };
            
            CreateIconUI(newIcon);
            icons.Add(newIcon);
            iconMap[target] = newIcon;
        }
        
        /// <summary>
        /// Remove icon from minimap
        /// </summary>
        public void RemoveIcon(Transform target)
        {
            if (iconMap.ContainsKey(target))
            {
                MinimapIcon icon = iconMap[target];
                if (icon.uiElement != null)
                {
                    Destroy(icon.uiElement.gameObject);
                }
                icons.Remove(icon);
                iconMap.Remove(target);
            }
        }
    }
}'''
    
    def generate_all_hud_systems(self) -> dict:
        """Generate all HUD systems"""
        
        return {
            "HealthBar.cs": self.generate_health_bar(),
            "ProgressBar.cs": self.generate_progress_bar(),
            "DamageNumbers.cs": self.generate_damage_numbers(),
            "Minimap.cs": self.generate_minimap()
        }


if __name__ == "__main__":
    generator = HUDSystemsGenerator()
    
    print("Unity UI Intelligence - HUD & Health Bar Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. HealthBar - Health bar with smooth animations")
    print("  2. ProgressBar - Generic progress bar")
    print("  3. DamageNumbers - Floating damage numbers")
    print("  4. Minimap - Minimap system")
    print("\n" + "=" * 60)
