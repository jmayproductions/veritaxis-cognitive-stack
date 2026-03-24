using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Language Detector - Auto-detect system language with fallback logic
/// Detects user's preferred language from system settings
/// </summary>
public class LanguageDetector : MonoBehaviour
{
    [Header("Settings")]
    public bool detectOnStart = true;
    public bool useSystemLanguage = true;
    public bool useBrowserLanguage = true; // For WebGL builds
    
    [Header("Fallback Order")]
    public List<SystemLanguage> fallbackChain = new List<SystemLanguage>
    {
        SystemLanguage.English,
        SystemLanguage.Spanish,
        SystemLanguage.French
    };
    
    [Header("Debug")]
    public bool logDetection = true;
    
    private SystemLanguage detectedLanguage;
    
    void Start()
    {
        if (detectOnStart)
        {
            DetectAndApplyLanguage();
        }
    }
    
    public SystemLanguage DetectLanguage()
    {
        SystemLanguage detected = SystemLanguage.Unknown;
        
        // Try system language first
        if (useSystemLanguage)
        {
            detected = Application.systemLanguage;
            
            if (logDetection)
            {
                Debug.Log($"System language detected: {detected}");
            }
            
            if (detected != SystemLanguage.Unknown && IsSupported(detected))
            {
                detectedLanguage = detected;
                return detected;
            }
        }
        
        // Try browser language for WebGL
#if UNITY_WEBGL && !UNITY_EDITOR
        if (useBrowserLanguage)
        {
            detected = DetectBrowserLanguage();
            if (detected != SystemLanguage.Unknown && IsSupported(detected))
            {
                detectedLanguage = detected;
                return detected;
            }
        }
#endif
        
        // Use fallback chain
        foreach (var fallback in fallbackChain)
        {
            if (IsSupported(fallback))
            {
                if (logDetection)
                {
                    Debug.Log($"Using fallback language: {fallback}");
                }
                detectedLanguage = fallback;
                return fallback;
            }
        }
        
        // Last resort
        detectedLanguage = SystemLanguage.English;
        return detectedLanguage;
    }
    
    public void DetectAndApplyLanguage()
    {
        SystemLanguage detected = DetectLanguage();
        
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.SetLanguage(detected, true);
        }
        else
        {
            Debug.LogWarning("LanguageManager not found! Cannot apply detected language.");
        }
    }
    
    private bool IsSupported(SystemLanguage language)
    {
        if (LanguageManager.Instance == null)
            return false;
            
        return LanguageManager.Instance.IsLanguageSupported(language);
    }
    
#if UNITY_WEBGL && !UNITY_EDITOR
    private SystemLanguage DetectBrowserLanguage()
    {
        try
        {
            string browserLang = GetBrowserLanguage();
            return ParseBrowserLanguageCode(browserLang);
        }
        catch (System.Exception e)
        {
            Debug.LogWarning($"Failed to detect browser language: {e.Message}");
            return SystemLanguage.Unknown;
        }
    }
    
    [System.Runtime.InteropServices.DllImport("__Internal")]
    private static extern string GetBrowserLanguage();
    
    private SystemLanguage ParseBrowserLanguageCode(string code)
    {
        if (string.IsNullOrEmpty(code))
            return SystemLanguage.Unknown;
        
        code = code.ToLower().Substring(0, 2); // Get first 2 chars (en-US -> en)
        
        switch (code)
        {
            case "en": return SystemLanguage.English;
            case "es": return SystemLanguage.Spanish;
            case "fr": return SystemLanguage.French;
            case "de": return SystemLanguage.German;
            case "it": return SystemLanguage.Italian;
            case "ja": return SystemLanguage.Japanese;
            case "ko": return SystemLanguage.Korean;
            case "zh": return SystemLanguage.Chinese;
            case "pt": return SystemLanguage.Portuguese;
            case "ru": return SystemLanguage.Russian;
            default: return SystemLanguage.Unknown;
        }
    }
#else
    private SystemLanguage DetectBrowserLanguage()
    {
        return SystemLanguage.Unknown;
    }
#endif
    
    public SystemLanguage GetDetectedLanguage()
    {
        return detectedLanguage;
    }
    
    public void ForceDetection()
    {
        DetectAndApplyLanguage();
    }
}

/*
USAGE EXAMPLE:

// Auto-detect on start (default behavior)
// Add LanguageDetector component to scene

// Manual detection
LanguageDetector detector = GetComponent<LanguageDetector>();
SystemLanguage detected = detector.DetectLanguage();

// Force re-detection
detector.ForceDetection();

// Check what was detected
Debug.Log($"Detected language: {detector.GetDetectedLanguage()}");
*/

// For WebGL, add this to your HTML:
/*
<script>
mergeInto(LibraryManager.library, {
    GetBrowserLanguage: function() {
        var lang = navigator.language || navigator.userLanguage || 'en';
        var buffer = _malloc(lengthBytesUTF8(lang) + 1);
        stringToUTF8(lang, buffer, lengthBytesUTF8(lang) + 1);
        return buffer;
    }
});
</script>
*/
