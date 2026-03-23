"""
Unity UI System - Animation & Effects Generator
Module #179

Generates UI animation and visual effects systems.
"""


class AnimationEffectsGenerator:
    """Generator for UI animation and effects systems"""
    
    def generate_ui_animator(self) -> str:
        """
        Generate UI Animator
        
        Flexible UI animation system
        """
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections;
using System.Collections.Generic;

/// <summary>
/// UI Animator - Flexible UI animation system
/// Part of Module #179: Unity UI System
/// </summary>
public class UIAnimator : MonoBehaviour
{
    [Header("Animation Settings")]
    [SerializeField] private AnimationType animationType = AnimationType.Scale;
    [SerializeField] private float duration = 0.3f;
    [SerializeField] private AnimationCurve animationCurve = AnimationCurve.EaseInOut(0, 0, 1, 1);
    [SerializeField] private bool playOnEnable = false;
    [SerializeField] private bool loop = false;
    [SerializeField] private float loopDelay = 0f;
    
    [Header("Scale Animation")]
    [SerializeField] private Vector3 startScale = Vector3.zero;
    [SerializeField] private Vector3 endScale = Vector3.one;
    
    [Header("Fade Animation")]
    [SerializeField] private float startAlpha = 0f;
    [SerializeField] private float endAlpha = 1f;
    
    [Header("Move Animation")]
    [SerializeField] private Vector2 startPosition;
    [SerializeField] private Vector2 endPosition;
    [SerializeField] private bool useLocalPosition = true;
    
    [Header("Rotate Animation")]
    [SerializeField] private Vector3 startRotation;
    [SerializeField] private Vector3 endRotation = new Vector3(0, 0, 360);
    
    [Header("Color Animation")]
    [SerializeField] private Color startColor = Color.white;
    [SerializeField] private Color endColor = Color.white;
    
    private RectTransform rectTransform;
    private CanvasGroup canvasGroup;
    private Graphic graphic;
    private Coroutine animationCoroutine;
    
    public enum AnimationType
    {
        Scale,
        Fade,
        Move,
        Rotate,
        Color,
        ScaleAndFade,
        Pulse,
        Shake
    }
    
    private void Awake()
    {
        rectTransform = GetComponent<RectTransform>();
        canvasGroup = GetComponent<CanvasGroup>();
        graphic = GetComponent<Graphic>();
        
        if (canvasGroup == null && animationType == AnimationType.Fade)
        {
            canvasGroup = gameObject.AddComponent<CanvasGroup>();
        }
    }
    
    private void OnEnable()
    {
        if (playOnEnable)
        {
            PlayAnimation();
        }
    }
    
    /// <summary>
    /// Play animation
    /// </summary>
    public void PlayAnimation()
    {
        if (animationCoroutine != null)
        {
            StopCoroutine(animationCoroutine);
        }
        
        animationCoroutine = StartCoroutine(AnimateCoroutine());
    }
    
    /// <summary>
    /// Stop animation
    /// </summary>
    public void StopAnimation()
    {
        if (animationCoroutine != null)
        {
            StopCoroutine(animationCoroutine);
            animationCoroutine = null;
        }
    }
    
    /// <summary>
    /// Animation coroutine
    /// </summary>
    private IEnumerator AnimateCoroutine()
    {
        do
        {
            switch (animationType)
            {
                case AnimationType.Scale:
                    yield return AnimateScale();
                    break;
                case AnimationType.Fade:
                    yield return AnimateFade();
                    break;
                case AnimationType.Move:
                    yield return AnimateMove();
                    break;
                case AnimationType.Rotate:
                    yield return AnimateRotate();
                    break;
                case AnimationType.Color:
                    yield return AnimateColor();
                    break;
                case AnimationType.ScaleAndFade:
                    yield return AnimateScaleAndFade();
                    break;
                case AnimationType.Pulse:
                    yield return AnimatePulse();
                    break;
                case AnimationType.Shake:
                    yield return AnimateShake();
                    break;
            }
            
            if (loop && loopDelay > 0)
            {
                yield return new WaitForSecondsRealtime(loopDelay);
            }
            
        } while (loop);
    }
    
    /// <summary>
    /// Animate scale
    /// </summary>
    private IEnumerator AnimateScale()
    {
        if (rectTransform == null) yield break;
        
        float elapsed = 0f;
        
        while (elapsed < duration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = animationCurve.Evaluate(elapsed / duration);
            rectTransform.localScale = Vector3.Lerp(startScale, endScale, t);
            yield return null;
        }
        
        rectTransform.localScale = endScale;
    }
    
    /// <summary>
    /// Animate fade
    /// </summary>
    private IEnumerator AnimateFade()
    {
        if (canvasGroup == null) yield break;
        
        float elapsed = 0f;
        
        while (elapsed < duration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = animationCurve.Evaluate(elapsed / duration);
            canvasGroup.alpha = Mathf.Lerp(startAlpha, endAlpha, t);
            yield return null;
        }
        
        canvasGroup.alpha = endAlpha;
    }
    
    /// <summary>
    /// Animate move
    /// </summary>
    private IEnumerator AnimateMove()
    {
        if (rectTransform == null) yield break;
        
        float elapsed = 0f;
        
        while (elapsed < duration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = animationCurve.Evaluate(elapsed / duration);
            
            if (useLocalPosition)
            {
                rectTransform.anchoredPosition = Vector2.Lerp(startPosition, endPosition, t);
            }
            else
            {
                rectTransform.position = Vector2.Lerp(startPosition, endPosition, t);
            }
            
            yield return null;
        }
        
        if (useLocalPosition)
        {
            rectTransform.anchoredPosition = endPosition;
        }
        else
        {
            rectTransform.position = endPosition;
        }
    }
    
    /// <summary>
    /// Animate rotate
    /// </summary>
    private IEnumerator AnimateRotate()
    {
        if (rectTransform == null) yield break;
        
        float elapsed = 0f;
        
        while (elapsed < duration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = animationCurve.Evaluate(elapsed / duration);
            rectTransform.localEulerAngles = Vector3.Lerp(startRotation, endRotation, t);
            yield return null;
        }
        
        rectTransform.localEulerAngles = endRotation;
    }
    
    /// <summary>
    /// Animate color
    /// </summary>
    private IEnumerator AnimateColor()
    {
        if (graphic == null) yield break;
        
        float elapsed = 0f;
        
        while (elapsed < duration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = animationCurve.Evaluate(elapsed / duration);
            graphic.color = Color.Lerp(startColor, endColor, t);
            yield return null;
        }
        
        graphic.color = endColor;
    }
    
    /// <summary>
    /// Animate scale and fade combined
    /// </summary>
    private IEnumerator AnimateScaleAndFade()
    {
        if (rectTransform == null) yield break;
        
        if (canvasGroup == null)
        {
            canvasGroup = gameObject.AddComponent<CanvasGroup>();
        }
        
        float elapsed = 0f;
        
        while (elapsed < duration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = animationCurve.Evaluate(elapsed / duration);
            
            rectTransform.localScale = Vector3.Lerp(startScale, endScale, t);
            canvasGroup.alpha = Mathf.Lerp(startAlpha, endAlpha, t);
            
            yield return null;
        }
        
        rectTransform.localScale = endScale;
        canvasGroup.alpha = endAlpha;
    }
    
    /// <summary>
    /// Animate pulse (scale up and down)
    /// </summary>
    private IEnumerator AnimatePulse()
    {
        if (rectTransform == null) yield break;
        
        Vector3 originalScale = rectTransform.localScale;
        Vector3 pulseScale = originalScale * 1.1f;
        
        float elapsed = 0f;
        
        while (elapsed < duration / 2f)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = animationCurve.Evaluate(elapsed / (duration / 2f));
            rectTransform.localScale = Vector3.Lerp(originalScale, pulseScale, t);
            yield return null;
        }
        
        elapsed = 0f;
        
        while (elapsed < duration / 2f)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = animationCurve.Evaluate(elapsed / (duration / 2f));
            rectTransform.localScale = Vector3.Lerp(pulseScale, originalScale, t);
            yield return null;
        }
        
        rectTransform.localScale = originalScale;
    }
    
    /// <summary>
    /// Animate shake
    /// </summary>
    private IEnumerator AnimateShake()
    {
        if (rectTransform == null) yield break;
        
        Vector2 originalPosition = rectTransform.anchoredPosition;
        float elapsed = 0f;
        float shakeIntensity = 10f;
        
        while (elapsed < duration)
        {
            elapsed += Time.unscaledDeltaTime;
            float intensity = shakeIntensity * (1f - (elapsed / duration));
            
            Vector2 shake = new Vector2(
                Random.Range(-1f, 1f) * intensity,
                Random.Range(-1f, 1f) * intensity
            );
            
            rectTransform.anchoredPosition = originalPosition + shake;
            
            yield return null;
        }
        
        rectTransform.anchoredPosition = originalPosition;
    }
}

/// <summary>
/// UI Button Animator - Automatic button animations
/// </summary>
[RequireComponent(typeof(Button))]
public class UIButtonAnimator : MonoBehaviour
{
    [Header("Hover Animation")]
    [SerializeField] private bool animateOnHover = true;
    [SerializeField] private float hoverScale = 1.1f;
    [SerializeField] private float hoverDuration = 0.2f;
    
    [Header("Click Animation")]
    [SerializeField] private bool animateOnClick = true;
    [SerializeField] private float clickScale = 0.9f;
    [SerializeField] private float clickDuration = 0.1f;
    
    [Header("Audio")]
    [SerializeField] private AudioClip hoverSound;
    [SerializeField] private AudioClip clickSound;
    
    private RectTransform rectTransform;
    private Vector3 originalScale;
    private Button button;
    private AudioSource audioSource;
    private Coroutine animationCoroutine;
    
    private void Awake()
    {
        rectTransform = GetComponent<RectTransform>();
        button = GetComponent<Button>();
        audioSource = GetComponent<AudioSource>();
        
        if (audioSource == null)
        {
            audioSource = gameObject.AddComponent<AudioSource>();
        }
        
        originalScale = rectTransform.localScale;
        
        if (button != null)
        {
            button.onClick.AddListener(OnClick);
        }
    }
    
    /// <summary>
    /// Handle pointer enter
    /// </summary>
    public void OnPointerEnter()
    {
        if (!animateOnHover || !button.interactable) return;
        
        if (animationCoroutine != null)
        {
            StopCoroutine(animationCoroutine);
        }
        
        animationCoroutine = StartCoroutine(AnimateToScale(originalScale * hoverScale, hoverDuration));
        
        if (hoverSound != null)
        {
            audioSource.PlayOneShot(hoverSound);
        }
    }
    
    /// <summary>
    /// Handle pointer exit
    /// </summary>
    public void OnPointerExit()
    {
        if (!animateOnHover || !button.interactable) return;
        
        if (animationCoroutine != null)
        {
            StopCoroutine(animationCoroutine);
        }
        
        animationCoroutine = StartCoroutine(AnimateToScale(originalScale, hoverDuration));
    }
    
    /// <summary>
    /// Handle click
    /// </summary>
    private void OnClick()
    {
        if (!animateOnClick) return;
        
        StartCoroutine(ClickAnimation());
        
        if (clickSound != null)
        {
            audioSource.PlayOneShot(clickSound);
        }
    }
    
    /// <summary>
    /// Click animation
    /// </summary>
    private IEnumerator ClickAnimation()
    {
        Vector3 targetScale = originalScale * clickScale;
        
        // Scale down
        yield return AnimateToScale(targetScale, clickDuration);
        
        // Scale back up
        yield return AnimateToScale(originalScale, clickDuration);
    }
    
    /// <summary>
    /// Animate to target scale
    /// </summary>
    private IEnumerator AnimateToScale(Vector3 targetScale, float duration)
    {
        Vector3 startScale = rectTransform.localScale;
        float elapsed = 0f;
        
        while (elapsed < duration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = elapsed / duration;
            rectTransform.localScale = Vector3.Lerp(startScale, targetScale, t);
            yield return null;
        }
        
        rectTransform.localScale = targetScale;
    }
}
'''
    
    def generate_ui_effects(self) -> str:
        """
        Generate UI Effects System
        
        Particle effects and visual flourishes for UI
        """
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections;
using System.Collections.Generic;

/// <summary>
/// UI Effects System - Particle effects and visual flourishes
/// Part of Module #179: Unity UI System
/// </summary>
public class UIEffectsSystem : MonoBehaviour
{
    [Header("Effect Prefabs")]
    [SerializeField] private GameObject clickEffectPrefab;
    [SerializeField] private GameObject glowEffectPrefab;
    [SerializeField] private GameObject sparkleEffectPrefab;
    [SerializeField] private GameObject trailEffectPrefab;
    
    [Header("Screen Effects")]
    [SerializeField] private Image screenFlashImage;
    [SerializeField] private Image vignetteImage;
    
    [Header("Settings")]
    [SerializeField] private Transform effectsContainer;
    [SerializeField] private int maxActiveEffects = 20;
    
    private Queue<GameObject> activeEffects = new Queue<GameObject>();
    private static UIEffectsSystem instance;
    
    public static UIEffectsSystem Instance
    {
        get
        {
            if (instance == null)
            {
                instance = FindObjectOfType<UIEffectsSystem>();
                
                if (instance == null)
                {
                    GameObject obj = new GameObject("UIEffectsSystem");
                    instance = obj.AddComponent<UIEffectsSystem>();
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
        DontDestroyOnLoad(gameObject);
    }
    
    /// <summary>
    /// Spawn click effect at position
    /// </summary>
    public void SpawnClickEffect(Vector3 position)
    {
        SpawnEffect(clickEffectPrefab, position);
    }
    
    /// <summary>
    /// Spawn glow effect on UI element
    /// </summary>
    public void SpawnGlowEffect(RectTransform target, float duration = 1f)
    {
        if (glowEffectPrefab == null || target == null) return;
        
        GameObject effect = SpawnEffect(glowEffectPrefab, target.position, target);
        
        if (duration > 0)
        {
            Destroy(effect, duration);
        }
    }
    
    /// <summary>
    /// Spawn sparkle effect
    /// </summary>
    public void SpawnSparkleEffect(Vector3 position, int count = 5)
    {
        if (sparkleEffectPrefab == null) return;
        
        for (int i = 0; i < count; i++)
        {
            Vector3 offset = new Vector3(
                Random.Range(-50f, 50f),
                Random.Range(-50f, 50f),
                0f
            );
            
            SpawnEffect(sparkleEffectPrefab, position + offset);
        }
    }
    
    /// <summary>
    /// Spawn trail effect between two points
    /// </summary>
    public void SpawnTrailEffect(Vector3 start, Vector3 end, float duration = 1f)
    {
        if (trailEffectPrefab == null) return;
        
        GameObject effect = SpawnEffect(trailEffectPrefab, start);
        
        StartCoroutine(AnimateTrail(effect.transform, start, end, duration));
    }
    
    /// <summary>
    /// Spawn generic effect
    /// </summary>
    private GameObject SpawnEffect(GameObject prefab, Vector3 position, Transform parent = null)
    {
        if (prefab == null) return null;
        
        // Remove oldest effect if at max
        if (activeEffects.Count >= maxActiveEffects)
        {
            GameObject oldest = activeEffects.Dequeue();
            if (oldest != null)
            {
                Destroy(oldest);
            }
        }
        
        Transform spawnParent = parent ?? effectsContainer ?? transform;
        GameObject effect = Instantiate(prefab, spawnParent);
        
        RectTransform rectTransform = effect.GetComponent<RectTransform>();
        if (rectTransform != null)
        {
            rectTransform.position = position;
        }
        else
        {
            effect.transform.position = position;
        }
        
        activeEffects.Enqueue(effect);
        
        // Auto-destroy after particle system duration
        ParticleSystem ps = effect.GetComponent<ParticleSystem>();
        if (ps != null)
        {
            Destroy(effect, ps.main.duration + ps.main.startLifetime.constantMax);
        }
        
        return effect;
    }
    
    /// <summary>
    /// Animate trail effect
    /// </summary>
    private IEnumerator AnimateTrail(Transform trail, Vector3 start, Vector3 end, float duration)
    {
        float elapsed = 0f;
        
        while (elapsed < duration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = elapsed / duration;
            trail.position = Vector3.Lerp(start, end, t);
            yield return null;
        }
        
        trail.position = end;
    }
    
    /// <summary>
    /// Flash screen with color
    /// </summary>
    public void FlashScreen(Color color, float duration = 0.5f, float intensity = 0.5f)
    {
        if (screenFlashImage == null) return;
        
        StartCoroutine(FlashCoroutine(color, duration, intensity));
    }
    
    /// <summary>
    /// Flash screen coroutine
    /// </summary>
    private IEnumerator FlashCoroutine(Color color, float duration, float intensity)
    {
        screenFlashImage.gameObject.SetActive(true);
        screenFlashImage.color = new Color(color.r, color.g, color.b, 0f);
        
        float halfDuration = duration / 2f;
        float elapsed = 0f;
        
        // Fade in
        while (elapsed < halfDuration)
        {
            elapsed += Time.unscaledDeltaTime;
            float alpha = (elapsed / halfDuration) * intensity;
            screenFlashImage.color = new Color(color.r, color.g, color.b, alpha);
            yield return null;
        }
        
        elapsed = 0f;
        
        // Fade out
        while (elapsed < halfDuration)
        {
            elapsed += Time.unscaledDeltaTime;
            float alpha = intensity * (1f - (elapsed / halfDuration));
            screenFlashImage.color = new Color(color.r, color.g, color.b, alpha);
            yield return null;
        }
        
        screenFlashImage.gameObject.SetActive(false);
    }
    
    /// <summary>
    /// Show vignette effect
    /// </summary>
    public void ShowVignette(float intensity = 0.5f, float duration = 1f)
    {
        if (vignetteImage == null) return;
        
        StartCoroutine(VignetteCoroutine(intensity, duration));
    }
    
    /// <summary>
    /// Vignette effect coroutine
    /// </summary>
    private IEnumerator VignetteCoroutine(float intensity, float duration)
    {
        vignetteImage.gameObject.SetActive(true);
        
        Color startColor = vignetteImage.color;
        Color targetColor = new Color(startColor.r, startColor.g, startColor.b, intensity);
        
        float elapsed = 0f;
        
        // Fade in
        while (elapsed < duration / 2f)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = elapsed / (duration / 2f);
            vignetteImage.color = Color.Lerp(startColor, targetColor, t);
            yield return null;
        }
        
        elapsed = 0f;
        
        // Fade out
        while (elapsed < duration / 2f)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = elapsed / (duration / 2f);
            vignetteImage.color = Color.Lerp(targetColor, startColor, t);
            yield return null;
        }
        
        vignetteImage.gameObject.SetActive(false);
    }
    
    /// <summary>
    /// Clear all active effects
    /// </summary>
    public void ClearAllEffects()
    {
        while (activeEffects.Count > 0)
        {
            GameObject effect = activeEffects.Dequeue();
            if (effect != null)
            {
                Destroy(effect);
            }
        }
    }
}

/// <summary>
/// UI Particle Effect - Simple particle effect for UI
/// </summary>
public class UIParticleEffect : MonoBehaviour
{
    [Header("Particle Settings")]
    [SerializeField] private Sprite particleSprite;
    [SerializeField] private int particleCount = 10;
    [SerializeField] private float lifetime = 1f;
    [SerializeField] private float speed = 100f;
    [SerializeField] private Vector2 spreadAngle = new Vector2(0f, 360f);
    [SerializeField] private Gradient colorOverLifetime;
    [SerializeField] private AnimationCurve sizeOverLifetime = AnimationCurve.Linear(0, 1, 1, 0);
    
    [Header("Spawn Settings")]
    [SerializeField] private bool spawnOnStart = true;
    [SerializeField] private GameObject particlePrefab;
    [SerializeField] private Transform particleContainer;
    
    private void Start()
    {
        if (spawnOnStart)
        {
            SpawnParticles();
        }
    }
    
    /// <summary>
    /// Spawn particles
    /// </summary>
    public void SpawnParticles()
    {
        Transform container = particleContainer ?? transform;
        
        for (int i = 0; i < particleCount; i++)
        {
            GameObject particle = particlePrefab != null ?
                Instantiate(particlePrefab, container) :
                CreateParticle(container);
            
            float angle = Random.Range(spreadAngle.x, spreadAngle.y) * Mathf.Deg2Rad;
            Vector2 direction = new Vector2(Mathf.Cos(angle), Mathf.Sin(angle));
            
            StartCoroutine(AnimateParticle(particle, direction));
        }
    }
    
    /// <summary>
    /// Create simple particle
    /// </summary>
    private GameObject CreateParticle(Transform parent)
    {
        GameObject obj = new GameObject("Particle");
        obj.transform.SetParent(parent, false);
        
        Image image = obj.AddComponent<Image>();
        image.sprite = particleSprite;
        image.raycastTarget = false;
        
        RectTransform rect = obj.GetComponent<RectTransform>();
        rect.sizeDelta = new Vector2(10f, 10f);
        
        return obj;
    }
    
    /// <summary>
    /// Animate particle
    /// </summary>
    private IEnumerator AnimateParticle(GameObject particle, Vector2 direction)
    {
        if (particle == null) yield break;
        
        RectTransform rect = particle.GetComponent<RectTransform>();
        Image image = particle.GetComponent<Image>();
        Vector2 startPos = rect.anchoredPosition;
        
        float elapsed = 0f;
        
        while (elapsed < lifetime)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = elapsed / lifetime;
            
            // Move
            rect.anchoredPosition = startPos + direction * speed * elapsed;
            
            // Color
            if (colorOverLifetime != null && image != null)
            {
                image.color = colorOverLifetime.Evaluate(t);
            }
            
            // Size
            if (sizeOverLifetime != null && rect != null)
            {
                float size = sizeOverLifetime.Evaluate(t) * 10f;
                rect.sizeDelta = new Vector2(size, size);
            }
            
            yield return null;
        }
        
        Destroy(particle);
    }
}
'''
    
    def generate_all_animation_effects_systems(self) -> dict:
        """Generate all animation and effects systems"""
        return {
            "UIAnimator.cs": self.generate_ui_animator(),
            "UIEffectsSystem.cs": self.generate_ui_effects(),
        }
