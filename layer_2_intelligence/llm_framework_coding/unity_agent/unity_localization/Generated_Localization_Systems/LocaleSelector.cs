using UnityEngine;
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
