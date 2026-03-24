"""
Locale System Generators for Unity Localization
"""


class LocaleSystemGenerator:
    """Generates Unity locale and culture systems"""
    
    @staticmethod
    def generate_locale_provider():
        """Generate LocaleProvider - Locale data provider"""
        return """using UnityEngine;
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
"""
    
    @staticmethod
    def generate_culture_formatter():
        """Generate CultureFormatter - Culture-specific formatting"""
        return """using UnityEngine;
using System;
using System.Globalization;

/// <summary>
/// Culture Formatter - Culture-specific formatting for dates, numbers, currency
/// Provides localized formatting based on current locale
/// </summary>
public class CultureFormatter : MonoBehaviour
{
    [Header("Formatting Options")]
    public bool useLocaleCurrency = true;
    public bool useLocaleNumbers = true;
    public bool useLocaleDates = true;
    
    [Header("Custom Formats")]
    public string customDateFormat = "";
    public string customTimeFormat = "";
    public string customCurrencyFormat = "";
    
    private static CultureFormatter instance;
    
    public static CultureFormatter Instance
    {
        get
        {
            if (instance == null)
            {
                instance = FindObjectOfType<CultureFormatter>();
                if (instance == null)
                {
                    GameObject go = new GameObject("CultureFormatter");
                    instance = go.AddComponent<CultureFormatter>();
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
    }
    
    public string FormatCurrency(decimal amount)
    {
        if (!useLocaleCurrency)
        {
            return $"${amount:0.00}";
        }
        
        CultureInfo culture = GetCulture();
        
        if (!string.IsNullOrEmpty(customCurrencyFormat))
        {
            return amount.ToString(customCurrencyFormat, culture);
        }
        
        return amount.ToString("C", culture);
    }
    
    public string FormatNumber(double number, int decimals = 2)
    {
        if (!useLocaleNumbers)
        {
            return number.ToString($"N{decimals}");
        }
        
        CultureInfo culture = GetCulture();
        return number.ToString($"N{decimals}", culture);
    }
    
    public string FormatInteger(int number)
    {
        if (!useLocaleNumbers)
        {
            return number.ToString("N0");
        }
        
        CultureInfo culture = GetCulture();
        return number.ToString("N0", culture);
    }
    
    public string FormatPercent(float value, int decimals = 1)
    {
        CultureInfo culture = GetCulture();
        return value.ToString($"P{decimals}", culture);
    }
    
    public string FormatDate(DateTime date)
    {
        if (!useLocaleDates)
        {
            return date.ToString("yyyy-MM-dd");
        }
        
        CultureInfo culture = GetCulture();
        
        if (!string.IsNullOrEmpty(customDateFormat))
        {
            return date.ToString(customDateFormat, culture);
        }
        
        LocaleData locale = LocaleProvider.Instance?.GetCurrentLocale();
        if (locale != null && !string.IsNullOrEmpty(locale.dateFormat))
        {
            return date.ToString(locale.dateFormat, culture);
        }
        
        return date.ToString("d", culture); // Short date pattern
    }
    
    public string FormatTime(DateTime time)
    {
        if (!useLocaleDates)
        {
            return time.ToString("HH:mm:ss");
        }
        
        CultureInfo culture = GetCulture();
        
        if (!string.IsNullOrEmpty(customTimeFormat))
        {
            return time.ToString(customTimeFormat, culture);
        }
        
        LocaleData locale = LocaleProvider.Instance?.GetCurrentLocale();
        if (locale != null && !string.IsNullOrEmpty(locale.timeFormat))
        {
            return time.ToString(locale.timeFormat, culture);
        }
        
        return time.ToString("t", culture); // Short time pattern
    }
    
    public string FormatDateTime(DateTime dateTime)
    {
        CultureInfo culture = GetCulture();
        return dateTime.ToString("g", culture); // General short date/time
    }
    
    public string FormatLongDate(DateTime date)
    {
        CultureInfo culture = GetCulture();
        return date.ToString("D", culture); // Long date pattern
    }
    
    public string FormatTimeSpan(TimeSpan timeSpan)
    {
        if (timeSpan.TotalDays >= 1)
        {
            return $"{(int)timeSpan.TotalDays}d {timeSpan.Hours}h";
        }
        else if (timeSpan.TotalHours >= 1)
        {
            return $"{(int)timeSpan.TotalHours}h {timeSpan.Minutes}m";
        }
        else if (timeSpan.TotalMinutes >= 1)
        {
            return $"{(int)timeSpan.TotalMinutes}m {timeSpan.Seconds}s";
        }
        else
        {
            return $"{timeSpan.Seconds}s";
        }
    }
    
    public string FormatFileSize(long bytes)
    {
        string[] sizes = { "B", "KB", "MB", "GB", "TB" };
        double len = bytes;
        int order = 0;
        
        while (len >= 1024 && order < sizes.Length - 1)
        {
            order++;
            len = len / 1024;
        }
        
        return $"{FormatNumber(len, 2)} {sizes[order]}";
    }
    
    public string FormatDistance(float meters)
    {
        // Can be extended to support metric vs imperial
        if (meters < 1000)
        {
            return $"{FormatNumber(meters, 1)} m";
        }
        else
        {
            return $"{FormatNumber(meters / 1000, 2)} km";
        }
    }
    
    public string FormatOrdinal(int number)
    {
        // English ordinals (can be extended for other languages)
        if (number % 100 >= 11 && number % 100 <= 13)
        {
            return number + "th";
        }
        
        switch (number % 10)
        {
            case 1: return number + "st";
            case 2: return number + "nd";
            case 3: return number + "rd";
            default: return number + "th";
        }
    }
    
    private CultureInfo GetCulture()
    {
        if (LocaleProvider.Instance != null)
        {
            return LocaleProvider.Instance.GetCurrentCulture();
        }
        return CultureInfo.CurrentCulture;
    }
}

/*
USAGE EXAMPLE:

1. Currency Formatting:
   string price = CultureFormatter.Instance.FormatCurrency(19.99m);
   // US: "$19.99"
   // EU: "19,99 €"
   // JP: "¥20"

2. Number Formatting:
   string score = CultureFormatter.Instance.FormatNumber(1234567.89);
   // US: "1,234,567.89"
   // EU: "1.234.567,89"

3. Date Formatting:
   string date = CultureFormatter.Instance.FormatDate(DateTime.Now);
   // US: "12/25/2023"
   // EU: "25/12/2023"
   // JP: "2023/12/25"

4. Time Formatting:
   string time = CultureFormatter.Instance.FormatTime(DateTime.Now);
   // US: "3:45 PM"
   // EU: "15:45"

5. Percent:
   string percent = CultureFormatter.Instance.FormatPercent(0.75f);
   // "75.0%"

6. File Size:
   string size = CultureFormatter.Instance.FormatFileSize(1048576);
   // "1.00 MB"

7. In UI Text:
   text.text = $"Total: {CultureFormatter.Instance.FormatCurrency(totalAmount)}";
   text.text = $"Score: {CultureFormatter.Instance.FormatInteger(score)}";
   text.text = $"Date: {CultureFormatter.Instance.FormatDate(saveDate)}";
*/
"""
    
    @staticmethod
    def generate_locale_selector():
        """Generate LocaleSelector - Locale selection UI"""
        return """using UnityEngine;
using UnityEngine.UI;
using TMPro;
using System.Collections.Generic;

/// <summary>
/// Locale Selector - UI component for locale/region selection
/// Allows users to choose specific regional settings
/// </summary>
public class LocaleSelector : MonoBehaviour
{
    [Header("UI References")]
    public TMP_Dropdown localeDropdown;
    public TextMeshProUGUI currentLocaleText;
    public Button applyButton;
    
    [Header("Display Options")]
    public bool showLanguageInNative = true;
    public bool sortAlphabetically = false;
    public bool groupByLanguage = false;
    
    [Header("Preview")]
    public TextMeshProUGUI previewCurrency;
    public TextMeshProUGUI previewDate;
    public TextMeshProUGUI previewNumber;
    
    private List<LocaleData> availableLocales;
    private LocaleData selectedLocale;
    
    void Start()
    {
        SetupLocaleOptions();
        UpdateCurrentLocaleDisplay();
        UpdatePreview();
        
        if (localeDropdown != null)
        {
            localeDropdown.onValueChanged.AddListener(OnLocaleDropdownChanged);
        }
        
        if (applyButton != null)
        {
            applyButton.onClick.AddListener(ApplySelectedLocale);
        }
        
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.AddListener(OnLanguageChanged);
        }
    }
    
    void SetupLocaleOptions()
    {
        if (LocaleProvider.Instance == null)
        {
            Debug.LogError("LocaleProvider not found!");
            return;
        }
        
        availableLocales = LocaleProvider.Instance.GetAvailableLocales();
        
        if (sortAlphabetically)
        {
            availableLocales.Sort((a, b) => a.displayName.CompareTo(b.displayName));
        }
        
        if (localeDropdown != null)
        {
            localeDropdown.ClearOptions();
            List<TMP_Dropdown.OptionData> options = new List<TMP_Dropdown.OptionData>();
            
            foreach (var locale in availableLocales)
            {
                string displayText = locale.displayName;
                
                TMP_Dropdown.OptionData option = new TMP_Dropdown.OptionData(displayText);
                options.Add(option);
            }
            
            localeDropdown.AddOptions(options);
            
            // Set current selection
            LocaleData current = LocaleProvider.Instance.GetCurrentLocale();
            if (current != null)
            {
                int currentIndex = availableLocales.FindIndex(l => l.cultureCode == current.cultureCode);
                if (currentIndex >= 0)
                {
                    localeDropdown.SetValueWithoutNotify(currentIndex);
                    selectedLocale = current;
                }
            }
        }
    }
    
    void OnLocaleDropdownChanged(int index)
    {
        if (index < 0 || index >= availableLocales.Count)
            return;
        
        selectedLocale = availableLocales[index];
        UpdatePreview();
    }
    
    void ApplySelectedLocale()
    {
        if (selectedLocale != null && LocaleProvider.Instance != null)
        {
            LocaleProvider.Instance.SetLocale(selectedLocale.cultureCode);
            UpdateCurrentLocaleDisplay();
            
            // Also update language if needed
            if (LanguageManager.Instance != null)
            {
                LanguageManager.Instance.SetLanguage(selectedLocale.language);
            }
        }
    }
    
    void UpdateCurrentLocaleDisplay()
    {
        if (currentLocaleText != null && LocaleProvider.Instance != null)
        {
            LocaleData current = LocaleProvider.Instance.GetCurrentLocale();
            if (current != null)
            {
                currentLocaleText.text = current.displayName;
            }
        }
    }
    
    void UpdatePreview()
    {
        if (selectedLocale == null)
            return;
        
        // Create temporary culture for preview
        System.Globalization.CultureInfo previewCulture;
        try
        {
            previewCulture = new System.Globalization.CultureInfo(selectedLocale.cultureCode);
        }
        catch
        {
            previewCulture = System.Globalization.CultureInfo.InvariantCulture;
        }
        
        // Currency preview
        if (previewCurrency != null)
        {
            decimal sampleAmount = 1234.56m;
            previewCurrency.text = $"Currency: {sampleAmount.ToString("C", previewCulture)}";
        }
        
        // Date preview
        if (previewDate != null)
        {
            System.DateTime now = System.DateTime.Now;
            string dateStr = now.ToString(selectedLocale.dateFormat, previewCulture);
            previewDate.text = $"Date: {dateStr}";
        }
        
        // Number preview
        if (previewNumber != null)
        {
            double sampleNumber = 9876543.21;
            previewNumber.text = $"Number: {sampleNumber.ToString("N2", previewCulture)}";
        }
    }
    
    void OnLanguageChanged(SystemLanguage newLanguage)
    {
        // Update selection to match new language
        LocaleData matchingLocale = availableLocales.Find(l => l.language == newLanguage);
        if (matchingLocale != null)
        {
            int index = availableLocales.IndexOf(matchingLocale);
            if (index >= 0 && localeDropdown != null)
            {
                localeDropdown.SetValueWithoutNotify(index);
                selectedLocale = matchingLocale;
                UpdatePreview();
            }
        }
        
        UpdateCurrentLocaleDisplay();
    }
    
    public void SetLocaleByCode(string cultureCode)
    {
        LocaleData locale = availableLocales.Find(l => l.cultureCode == cultureCode);
        if (locale != null)
        {
            int index = availableLocales.IndexOf(locale);
            if (index >= 0 && localeDropdown != null)
            {
                localeDropdown.value = index;
            }
        }
    }
    
    void OnDestroy()
    {
        if (localeDropdown != null)
        {
            localeDropdown.onValueChanged.RemoveListener(OnLocaleDropdownChanged);
        }
        
        if (applyButton != null)
        {
            applyButton.onClick.RemoveListener(ApplySelectedLocale);
        }
        
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.RemoveListener(OnLanguageChanged);
        }
    }
}

/*
USAGE EXAMPLE:

1. Basic Setup:
   - Add LocaleSelector to GameObject
   - Assign TMP_Dropdown reference
   - Optionally assign preview text fields
   - Dropdown will show all available locales

2. With Apply Button:
   - Assign Button reference
   - User selects locale from dropdown
   - Clicks apply to change locale
   - Previews update before applying

3. Preview Display:
   - Shows how numbers/dates/currency will look
   - Updates as user changes selection
   - Helps user understand regional differences

4. Auto-Apply Mode:
   - Don't assign applyButton
   - Changes apply immediately on selection

5. UI Layout Example:
   [Dropdown: Select Region]
   Preview:
   - Currency: $1,234.56
   - Date: 12/25/2023
   - Number: 9,876,543.21
   [Apply Button]

6. Integration with Language Switcher:
   - Works alongside LanguageSwitcher
   - Changing language updates locale dropdown
   - Changing locale updates language
*/
"""
    
    @staticmethod
    def generate_all():
        """Generate all locale systems"""
        return {
            'LocaleProvider.cs': LocaleSystemGenerator.generate_locale_provider(),
            'CultureFormatter.cs': LocaleSystemGenerator.generate_culture_formatter(),
            'LocaleSelector.cs': LocaleSystemGenerator.generate_locale_selector()
        }
