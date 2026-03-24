using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Manages shader quality levels for different platforms
/// Automatically adjusts shader complexity based on performance
/// </summary>
public class ShaderQualityManager : MonoBehaviour
{
    public enum QualityLevel
    {
        Low,
        Medium,
        High,
        Ultra
    }

    [Header("Quality Settings")]
    public QualityLevel currentQuality = QualityLevel.High;
    public bool autoAdjustQuality = false;
    public float targetFrameRate = 60f;

    [Header("Quality Configurations")]
    public QualityConfig lowQuality;
    public QualityConfig mediumQuality;
    public QualityConfig highQuality;
    public QualityConfig ultraQuality;

    [System.Serializable]
    public class QualityConfig
    {
        public int shaderLOD = 200;
        public int maxPixelLights = 4;
        public bool enableShadows = true;
        public UnityEngine.Rendering.ShadowQuality shadowQuality = UnityEngine.Rendering.ShadowQuality.All;
        public List<string> disabledKeywords = new List<string>();
        public List<string> enabledKeywords = new List<string>();
    }

    private float frameTimeAccumulator = 0f;
    private int frameCount = 0;
    private const int FRAME_SAMPLE_COUNT = 60;

    private void Start()
    {
        InitializeQualityConfigs();
        ApplyQualityLevel(currentQuality);
    }

    private void Update()
    {
        if (autoAdjustQuality)
        {
            MonitorPerformance();
        }
    }

    private void InitializeQualityConfigs()
    {
        // Low quality
        if (lowQuality == null)
        {
            lowQuality = new QualityConfig
            {
                shaderLOD = 100,
                maxPixelLights = 1,
                enableShadows = false,
                shadowQuality = UnityEngine.Rendering.ShadowQuality.Disable
            };
            lowQuality.disabledKeywords.Add("_NORMALMAP");
            lowQuality.disabledKeywords.Add("_SPECGLOSSMAP");
        }

        // Medium quality
        if (mediumQuality == null)
        {
            mediumQuality = new QualityConfig
            {
                shaderLOD = 200,
                maxPixelLights = 2,
                enableShadows = true,
                shadowQuality = UnityEngine.Rendering.ShadowQuality.HardOnly
            };
        }

        // High quality
        if (highQuality == null)
        {
            highQuality = new QualityConfig
            {
                shaderLOD = 300,
                maxPixelLights = 4,
                enableShadows = true,
                shadowQuality = UnityEngine.Rendering.ShadowQuality.All
            };
            highQuality.enabledKeywords.Add("_NORMALMAP");
        }

        // Ultra quality
        if (ultraQuality == null)
        {
            ultraQuality = new QualityConfig
            {
                shaderLOD = 600,
                maxPixelLights = 8,
                enableShadows = true,
                shadowQuality = UnityEngine.Rendering.ShadowQuality.All
            };
            ultraQuality.enabledKeywords.Add("_NORMALMAP");
            ultraQuality.enabledKeywords.Add("_SPECGLOSSMAP");
            ultraQuality.enabledKeywords.Add("_PARALLAXMAP");
        }
    }

    /// <summary>
    /// Apply shader quality level
    /// </summary>
    public void ApplyQualityLevel(QualityLevel level)
    {
        currentQuality = level;
        QualityConfig config = GetQualityConfig(level);

        if (config != null)
        {
            // Apply shader LOD
            Shader.globalMaximumLOD = config.shaderLOD;

            // Apply lighting settings
            QualitySettings.pixelLightCount = config.maxPixelLights;
            QualitySettings.shadows = config.enableShadows ? UnityEngine.Rendering.ShadowQuality.All : UnityEngine.Rendering.ShadowQuality.Disable;
            QualitySettings.shadowResolution = config.shadowQuality;

            // Apply shader keywords
            foreach (string keyword in config.disabledKeywords)
            {
                Shader.DisableKeyword(keyword);
            }
            foreach (string keyword in config.enabledKeywords)
            {
                Shader.EnableKeyword(keyword);
            }

            Debug.Log($"Applied quality level: {level}");
        }
    }

    private QualityConfig GetQualityConfig(QualityLevel level)
    {
        switch (level)
        {
            case QualityLevel.Low: return lowQuality;
            case QualityLevel.Medium: return mediumQuality;
            case QualityLevel.High: return highQuality;
            case QualityLevel.Ultra: return ultraQuality;
            default: return mediumQuality;
        }
    }

    /// <summary>
    /// Monitor performance and adjust quality
    /// </summary>
    private void MonitorPerformance()
    {
        frameTimeAccumulator += Time.unscaledDeltaTime;
        frameCount++;

        if (frameCount >= FRAME_SAMPLE_COUNT)
        {
            float averageFrameTime = frameTimeAccumulator / frameCount;
            float averageFPS = 1f / averageFrameTime;

            // Adjust quality based on FPS
            if (averageFPS < targetFrameRate * 0.8f && currentQuality > QualityLevel.Low)
            {
                // Decrease quality
                ApplyQualityLevel(currentQuality - 1);
                Debug.Log($"Performance low ({averageFPS:F1} FPS), decreasing quality");
            }
            else if (averageFPS > targetFrameRate * 1.2f && currentQuality < QualityLevel.Ultra)
            {
                // Can increase quality
                ApplyQualityLevel(currentQuality + 1);
                Debug.Log($"Performance good ({averageFPS:F1} FPS), increasing quality");
            }

            // Reset counters
            frameTimeAccumulator = 0f;
            frameCount = 0;
        }
    }

    /// <summary>
    /// Set quality for platform
    /// </summary>
    public void SetQualityForPlatform()
    {
        #if UNITY_ANDROID || UNITY_IOS
            ApplyQualityLevel(QualityLevel.Low);
        #elif UNITY_STANDALONE
            ApplyQualityLevel(QualityLevel.High);
        #elif UNITY_WEBGL
            ApplyQualityLevel(QualityLevel.Medium);
        #else
            ApplyQualityLevel(QualityLevel.Medium);
        #endif
    }
}
