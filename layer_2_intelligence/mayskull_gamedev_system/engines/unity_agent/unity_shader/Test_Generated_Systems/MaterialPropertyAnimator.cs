using UnityEngine;
using System.Collections;

/// <summary>
/// Animates material properties over time
/// Supports float, color, and vector properties
/// </summary>
public class MaterialPropertyAnimator : MonoBehaviour
{
    [Header("Target")]
    public Renderer targetRenderer;
    public Material targetMaterial;

    [Header("Animation Settings")]
    public string propertyName = "_Color";
    public AnimationType animationType = AnimationType.PingPong;
    public PropertyType propertyType = PropertyType.Color;

    [Header("Float Animation")]
    public float floatStart = 0f;
    public float floatEnd = 1f;

    [Header("Color Animation")]
    public Color colorStart = Color.white;
    public Color colorEnd = Color.red;

    [Header("Timing")]
    public float duration = 2f;
    public AnimationCurve curve = AnimationCurve.EaseInOut(0, 0, 1, 1);
    public bool playOnStart = true;

    public enum AnimationType
    {
        Once,
        Loop,
        PingPong
    }

    public enum PropertyType
    {
        Float,
        Color,
        Vector
    }

    private Material instanceMaterial;
    private bool isAnimating = false;

    private void Start()
    {
        // Get material instance
        if (targetRenderer != null)
        {
            instanceMaterial = targetRenderer.material;
        }
        else if (targetMaterial != null)
        {
            instanceMaterial = new Material(targetMaterial);
        }

        if (playOnStart && instanceMaterial != null)
        {
            Play();
        }
    }

    /// <summary>
    /// Start animation
    /// </summary>
    public void Play()
    {
        if (instanceMaterial == null) return;
        
        if (!isAnimating)
        {
            StartCoroutine(AnimateProperty());
        }
    }

    /// <summary>
    /// Stop animation
    /// </summary>
    public void Stop()
    {
        isAnimating = false;
        StopAllCoroutines();
    }

    private IEnumerator AnimateProperty()
    {
        isAnimating = true;

        while (isAnimating)
        {
            float elapsed = 0f;

            // Forward animation
            while (elapsed < duration && isAnimating)
            {
                elapsed += Time.deltaTime;
                float t = curve.Evaluate(elapsed / duration);

                switch (propertyType)
                {
                    case PropertyType.Float:
                        float value = Mathf.Lerp(floatStart, floatEnd, t);
                        instanceMaterial.SetFloat(propertyName, value);
                        break;

                    case PropertyType.Color:
                        Color color = Color.Lerp(colorStart, colorEnd, t);
                        instanceMaterial.SetColor(propertyName, color);
                        break;
                }

                yield return null;
            }

            // Handle animation type
            switch (animationType)
            {
                case AnimationType.Once:
                    isAnimating = false;
                    break;

                case AnimationType.Loop:
                    // Reset to start
                    break;

                case AnimationType.PingPong:
                    // Animate backward
                    elapsed = 0f;
                    while (elapsed < duration && isAnimating)
                    {
                        elapsed += Time.deltaTime;
                        float t = curve.Evaluate(1f - (elapsed / duration));

                        switch (propertyType)
                        {
                            case PropertyType.Float:
                                float value = Mathf.Lerp(floatStart, floatEnd, t);
                                instanceMaterial.SetFloat(propertyName, value);
                                break;

                            case PropertyType.Color:
                                Color color = Color.Lerp(colorStart, colorEnd, t);
                                instanceMaterial.SetColor(propertyName, color);
                                break;
                        }

                        yield return null;
                    }
                    break;
            }

            yield return null;
        }
    }

    /// <summary>
    /// Set animation to specific time (0-1)
    /// </summary>
    public void SetTime(float normalizedTime)
    {
        if (instanceMaterial == null) return;

        float t = curve.Evaluate(Mathf.Clamp01(normalizedTime));

        switch (propertyType)
        {
            case PropertyType.Float:
                float value = Mathf.Lerp(floatStart, floatEnd, t);
                instanceMaterial.SetFloat(propertyName, value);
                break;

            case PropertyType.Color:
                Color color = Color.Lerp(colorStart, colorEnd, t);
                instanceMaterial.SetColor(propertyName, color);
                break;
        }
    }

    private void OnDestroy()
    {
        // Clean up material instance
        if (instanceMaterial != null && targetRenderer != null)
        {
            Destroy(instanceMaterial);
        }
    }
}
