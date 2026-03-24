using UnityEngine;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;

/// <summary>
/// Locale Provider - Provides locale-specific data and formatting information
/// Central access point for culture-specific settings
/// </summary>
public class LocaleProvider : MonoBehaviour
{
    [Header("Locale Configuration")]
    public List<LocaleData> locales = new List<LocaleData>();
    public bool autoLoadFromSystem = true;
    
    [Header("Default Settings")]
    public string defaultCultureCode = "en-US";
    
    private static LocaleProvider instance;
    private LocaleData currentLocale;
    private CultureInfo currentCulture;
    
    public static LocaleProvider Instance
    {
        get
        {
            if (instance == null)
            {
                instance = FindObjectOfType<LocaleProvider>();
                if (instance == null)
                {
                    GameObject go = new GameObject("LocaleProvider");
                    instance = go.AddComponent<LocaleProvider>();
                }
            }
            return instance;
        }
    }
    
    void Awake()
    {
        if (instance != null && instance != this)
        {
            Destroy(gameObject);
            return;
        }
        
        instance = this;
        DontDestroyOnLoad(gameObject);
        
        InitializeLocales();
        
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.AddListener(OnLanguageChanged);
        }
    }
    
    void InitializeLocales()
    {
        if (locales.Count == 0)
        {
            LoadDefaultLocales();
        }
        
        // Set initial locale
        if (autoLoadFromSystem)
        {
            LoadSystemLocale();
        }
        else
        {
            SetLocale(defaultCultureCode);
        }
    }
    
    void LoadDefaultLocales()
    {
        locales = new List<LocaleData>
        {
            new LocaleData 
            { 
                cultureCode = "en-US", 
                language = SystemLanguage.English,
                displayName = "English (United States)",
                currencySymbol = "$",
                decimalSeparator = ".",
                thousandSeparator = ",",
                dateFormat = "MM/dd/yyyy",
                timeFormat = "h:mm tt",
                isRTL = false
            },
            new LocaleData 
            { 
                cultureCode = "es-ES", 
                language = SystemLanguage.Spanish,
                displayName = "Español (España)",
                currencySymbol = "€",
                decimalSeparator = ",",
                thousandSeparator = ".",
                dateFormat = "dd/MM/yyyy",
                timeFormat = "HH:mm",
                isRTL = false
            },
            new LocaleData 
            { 
                cultureCode = "fr-FR", 
                language = SystemLanguage.French,
                displayName = "Français (France)",
                currencySymbol = "€",
                decimalSeparator = ",",
                thousandSeparator = " ",
                dateFormat = "dd/MM/yyyy",
                timeFormat = "HH:mm",
                isRTL = false
            },
            new LocaleData 
            { 
                cultureCode = "de-DE", 
                language = SystemLanguage.German,
                displayName = "Deutsch (Deutschland)",
                currencySymbol = "€",
                decimalSeparator = ",",
                thousandSeparator = ".",
                dateFormat = "dd.MM.yyyy",
                timeFormat = "HH:mm",
                isRTL = false
            },
            new LocaleData 
            { 
                cultureCode = "ja-JP", 
                language = SystemLanguage.Japanese,
                displayName = "日本語 (日本)",
                currencySymbol = "¥",
                decimalSeparator = ".",
                thousandSeparator = ",",
                dateFormat = "yyyy/MM/dd",
                timeFormat = "H:mm",
                isRTL = false
            },
            new LocaleData 
            { 
                cultureCode = "zh-CN", 
                language = SystemLanguage.Chinese,
                displayName = "中文 (中国)",
                currencySymbol = "¥",
                decimalSeparator = ".",
                thousandSeparator = ",",
                dateFormat = "yyyy/M/d",
                timeFormat = "H:mm",
                isRTL = false
            },
            new LocaleData 
            { 
                cultureCode = "ar-SA", 
                language = SystemLanguage.Arabic,
                displayName = "العربية (السعودية)",
                currencySymbol = "﷼",
                decimalSeparator = ".",
                thousandSeparator = ",",
                dateFormat = "dd/MM/yyyy",
                timeFormat = "hh:mm tt",
                isRTL = true
            }
        };
    }
    
    void LoadSystemLocale()
    {
        try
        {
            CultureInfo systemCulture = CultureInfo.CurrentCulture;
            SetLocale(systemCulture.Name);
        }
        catch (System.Exception e)
        {
            Debug.LogWarning($"Failed to load system locale: {e.Message}");
            SetLocale(defaultCultureCode);
        }
    }
    
    public void SetLocale(string cultureCode)
    {
        LocaleData locale = locales.FirstOrDefault(l => l.cultureCode == cultureCode);
        
        if (locale == null)
        {
            // Try to match by language only
            string langCode = cultureCode.Split('-')[0];
            locale = locales.FirstOrDefault(l => l.cultureCode.StartsWith(langCode));
        }
        
        if (locale == null)
        {
            Debug.LogWarning($"Locale not found: {cultureCode}, using default");
            locale = locales.FirstOrDefault(l => l.cultureCode == defaultCultureCode);
        }
        
        if (locale != null)
        {
            currentLocale = locale;
            
            try
            {
                currentCulture = new CultureInfo(locale.cultureCode);
            }
            catch
            {
                currentCulture = CultureInfo.InvariantCulture;
            }
            
            Debug.Log($"Locale set to: {locale.displayName}");
        }
    }
    
    void OnLanguageChanged(SystemLanguage newLanguage)
    {
        // Find matching locale for language
        LocaleData locale = locales.FirstOrDefault(l => l.language == newLanguage);
        
        if (locale != null)
        {
            SetLocale(locale.cultureCode);
        }
    }
    
    public LocaleData GetCurrentLocale()
    {
        return currentLocale;
    }
    
    public CultureInfo GetCurrentCulture()
    {
        return currentCulture ?? CultureInfo.InvariantCulture;
    }
    
    public string GetCurrencySymbol()
    {
        return currentLocale?.currencySymbol ?? "$";
    }
    
    public string GetDecimalSeparator()
    {
        return currentLocale?.decimalSeparator ?? ".";
    }
    
    public string GetThousandSeparator()
    {
        return currentLocale?.thousandSeparator ?? ",";
    }
    
    public bool IsRightToLeft()
    {
        return currentLocale?.isRTL ?? false;
    }
    
    public List<LocaleData> GetAvailableLocales()
    {
        return new List<LocaleData>(locales);
    }
}

[System.Serializable]
public class LocaleData
{
    public string cultureCode;
    public SystemLanguage language;
    public string displayName;
    public string currencySymbol;
    public string decimalSeparator;
    public string thousandSeparator;
    public string dateFormat;
    public string timeFormat;
    public bool isRTL;
}

/*
USAGE EXAMPLE:

1. Get Current Locale:
   LocaleData locale = LocaleProvider.Instance.GetCurrentLocale();
   Debug.Log($"Current locale: {locale.displayName}");

2. Currency Symbol:
   string symbol = LocaleProvider.Instance.GetCurrencySymbol();
   Debug.Log($"Currency: {symbol}");

3. Right-to-Left Check:
   if (LocaleProvider.Instance.IsRightToLeft())
   {
       // Adjust UI layout for RTL
   }

4. Change Locale:
   LocaleProvider.Instance.SetLocale("ja-JP");

5. Access Culture Info:
   CultureInfo culture = LocaleProvider.Instance.GetCurrentCulture();
   string formattedDate = DateTime.Now.ToString("d", culture);
*/
