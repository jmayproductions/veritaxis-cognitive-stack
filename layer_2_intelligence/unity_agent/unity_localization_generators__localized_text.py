"""
Localized Text Generators for Unity Localization
"""


class LocalizedTextGenerator:
    """Generates Unity localized text systems"""
    
    @staticmethod
    def generate_localized_text():
        """Generate LocalizedText - Text component that auto-updates"""
        return """using UnityEngine;
using TMPro;
using UnityEngine.UI;

/// <summary>
/// Localized Text - Text component that automatically updates on language change
/// Supports both TextMeshPro and legacy UI Text
/// </summary>
[ExecuteInEditMode]
public class LocalizedText : MonoBehaviour
{
    [Header("Localization Key")]
    [Tooltip("Key to look up in the string table")]
    public string localizationKey;
    
    [Header("Text Component")]
    public TextMeshProUGUI tmpText;
    public Text legacyText;
    
    [Header("Options")]
    public bool autoFindTextComponent = true;
    public bool updateInEditMode = false;
    
    [Header("Fallback")]
    public string fallbackText = "";
    public bool showKeyIfMissing = true;
    
    void Awake()
    {
        if (autoFindTextComponent)
        {
            FindTextComponent();
        }
    }
    
    void OnEnable()
    {
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.AddListener(OnLanguageChanged);
        }
        
        UpdateText();
    }
    
    void OnDisable()
    {
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.RemoveListener(OnLanguageChanged);
        }
    }
    
#if UNITY_EDITOR
    void Update()
    {
        if (updateInEditMode && !Application.isPlaying)
        {
            UpdateText();
        }
    }
#endif
    
    void FindTextComponent()
    {
        if (tmpText == null)
        {
            tmpText = GetComponent<TextMeshProUGUI>();
        }
        
        if (legacyText == null && tmpText == null)
        {
            legacyText = GetComponent<Text>();
        }
    }
    
    public void SetKey(string key)
    {
        localizationKey = key;
        UpdateText();
    }
    
    public void UpdateText()
    {
        if (string.IsNullOrEmpty(localizationKey))
        {
            SetTextValue(fallbackText);
            return;
        }
        
        string localizedString = GetLocalizedString();
        SetTextValue(localizedString);
    }
    
    string GetLocalizedString()
    {
        if (LocalizedStringTable.Instance != null)
        {
            string result = LocalizedStringTable.Instance.GetString(localizationKey);
            
            if (!string.IsNullOrEmpty(result))
            {
                return result;
            }
        }
        
        // Fallback logic
        if (!string.IsNullOrEmpty(fallbackText))
        {
            return fallbackText;
        }
        
        if (showKeyIfMissing)
        {
            return $"[{localizationKey}]";
        }
        
        return "";
    }
    
    void SetTextValue(string value)
    {
        if (tmpText != null)
        {
            tmpText.text = value;
        }
        else if (legacyText != null)
        {
            legacyText.text = value;
        }
    }
    
    void OnLanguageChanged(SystemLanguage newLanguage)
    {
        UpdateText();
    }
    
    public string GetCurrentText()
    {
        if (tmpText != null)
            return tmpText.text;
        if (legacyText != null)
            return legacyText.text;
        return "";
    }
}

/*
USAGE EXAMPLE:

1. Simple Setup:
   - Add LocalizedText to TextMeshProUGUI or Text object
   - Set localizationKey (e.g., "ui.button.start")
   - Text updates automatically on language change

2. Runtime Key Change:
   LocalizedText localizedText = GetComponent<LocalizedText>();
   localizedText.SetKey("ui.button.cancel");

3. With Fallback:
   - Set fallbackText for missing translations
   - Set showKeyIfMissing = true to show key when translation missing

4. Multiple Text Components:
   - Priority: TextMeshProUGUI > Legacy Text
   - Can manually assign specific component
*/
"""
    
    @staticmethod
    def generate_localized_string_table():
        """Generate LocalizedStringTable - Key-value translation system"""
        return """using UnityEngine;
using System.Collections.Generic;
using System.IO;
using System.Linq;

/// <summary>
/// Localized String Table - Key-value translation system with CSV/JSON loading
/// Central repository for all localized strings
/// </summary>
public class LocalizedStringTable : MonoBehaviour
{
    [Header("Data Source")]
    public TextAsset csvFile;
    public TextAsset jsonFile;
    public bool loadFromResources = true;
    public string resourcesPath = "Localization/";
    
    [Header("Settings")]
    public bool loadOnStart = true;
    public char csvDelimiter = ',';
    
    private static LocalizedStringTable instance;
    private Dictionary<string, Dictionary<SystemLanguage, string>> stringTable;
    private bool isLoaded = false;
    
    public static LocalizedStringTable Instance
    {
        get
        {
            if (instance == null)
            {
                instance = FindObjectOfType<LocalizedStringTable>();
                if (instance == null)
                {
                    GameObject go = new GameObject("LocalizedStringTable");
                    instance = go.AddComponent<LocalizedStringTable>();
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
        
        stringTable = new Dictionary<string, Dictionary<SystemLanguage, string>>();
        
        if (loadOnStart)
        {
            LoadStrings();
        }
    }
    
    public void LoadStrings()
    {
        stringTable.Clear();
        
        // Try CSV first
        if (csvFile != null)
        {
            LoadFromCSV(csvFile.text);
        }
        else if (loadFromResources)
        {
            TextAsset csv = Resources.Load<TextAsset>(resourcesPath + "strings");
            if (csv != null)
            {
                LoadFromCSV(csv.text);
            }
        }
        
        // Try JSON
        if (jsonFile != null)
        {
            LoadFromJSON(jsonFile.text);
        }
        
        isLoaded = true;
        Debug.Log($"Loaded {stringTable.Count} localization keys");
    }
    
    void LoadFromCSV(string csvContent)
    {
        string[] lines = csvContent.Split('\n');
        
        if (lines.Length < 2)
        {
            Debug.LogWarning("CSV file is empty or malformed");
            return;
        }
        
        // Parse header to get languages
        string[] headers = ParseCSVLine(lines[0]);
        List<SystemLanguage> languages = new List<SystemLanguage>();
        
        for (int i = 1; i < headers.Length; i++)
        {
            SystemLanguage lang = ParseLanguage(headers[i].Trim());
            languages.Add(lang);
        }
        
        // Parse data rows
        for (int i = 1; i < lines.Length; i++)
        {
            string line = lines[i].Trim();
            if (string.IsNullOrEmpty(line)) continue;
            
            string[] values = ParseCSVLine(line);
            if (values.Length < 2) continue;
            
            string key = values[0].Trim();
            if (string.IsNullOrEmpty(key)) continue;
            
            Dictionary<SystemLanguage, string> translations = new Dictionary<SystemLanguage, string>();
            
            for (int j = 1; j < values.Length && j - 1 < languages.Count; j++)
            {
                string value = values[j].Trim();
                if (!string.IsNullOrEmpty(value))
                {
                    translations[languages[j - 1]] = value;
                }
            }
            
            if (translations.Count > 0)
            {
                stringTable[key] = translations;
            }
        }
    }
    
    string[] ParseCSVLine(string line)
    {
        List<string> values = new List<string>();
        bool inQuotes = false;
        string current = "";
        
        for (int i = 0; i < line.Length; i++)
        {
            char c = line[i];
            
            if (c == '"')
            {
                inQuotes = !inQuotes;
            }
            else if (c == csvDelimiter && !inQuotes)
            {
                values.Add(current);
                current = "";
            }
            else
            {
                current += c;
            }
        }
        
        values.Add(current);
        return values.ToArray();
    }
    
    void LoadFromJSON(string jsonContent)
    {
        try
        {
            LocalizationData data = JsonUtility.FromJson<LocalizationData>(jsonContent);
            
            foreach (var entry in data.entries)
            {
                Dictionary<SystemLanguage, string> translations = new Dictionary<SystemLanguage, string>();
                
                foreach (var translation in entry.translations)
                {
                    SystemLanguage lang = ParseLanguage(translation.language);
                    translations[lang] = translation.value;
                }
                
                stringTable[entry.key] = translations;
            }
        }
        catch (System.Exception e)
        {
            Debug.LogError($"Failed to parse JSON: {e.Message}");
        }
    }
    
    SystemLanguage ParseLanguage(string languageString)
    {
        languageString = languageString.ToLower().Trim();
        
        switch (languageString)
        {
            case "en": case "english": return SystemLanguage.English;
            case "es": case "spanish": return SystemLanguage.Spanish;
            case "fr": case "french": return SystemLanguage.French;
            case "de": case "german": return SystemLanguage.German;
            case "it": case "italian": return SystemLanguage.Italian;
            case "ja": case "japanese": return SystemLanguage.Japanese;
            case "ko": case "korean": return SystemLanguage.Korean;
            case "zh": case "chinese": return SystemLanguage.Chinese;
            case "pt": case "portuguese": return SystemLanguage.Portuguese;
            case "ru": case "russian": return SystemLanguage.Russian;
            default: return SystemLanguage.English;
        }
    }
    
    public string GetString(string key)
    {
        if (!isLoaded)
        {
            LoadStrings();
        }
        
        if (!stringTable.ContainsKey(key))
        {
            Debug.LogWarning($"Localization key not found: {key}");
            return null;
        }
        
        SystemLanguage currentLang = SystemLanguage.English;
        if (LanguageManager.Instance != null)
        {
            currentLang = LanguageManager.Instance.GetCurrentLanguage();
        }
        
        Dictionary<SystemLanguage, string> translations = stringTable[key];
        
        // Try current language
        if (translations.ContainsKey(currentLang))
        {
            return translations[currentLang];
        }
        
        // Fallback to English
        if (translations.ContainsKey(SystemLanguage.English))
        {
            return translations[SystemLanguage.English];
        }
        
        // Return first available
        return translations.Values.FirstOrDefault();
    }
    
    public bool HasKey(string key)
    {
        return stringTable.ContainsKey(key);
    }
    
    public void AddString(string key, SystemLanguage language, string value)
    {
        if (!stringTable.ContainsKey(key))
        {
            stringTable[key] = new Dictionary<SystemLanguage, string>();
        }
        
        stringTable[key][language] = value;
    }
    
    public int GetKeyCount()
    {
        return stringTable.Count;
    }
}

[System.Serializable]
public class LocalizationData
{
    public LocalizationEntry[] entries;
}

[System.Serializable]
public class LocalizationEntry
{
    public string key;
    public Translation[] translations;
}

[System.Serializable]
public class Translation
{
    public string language;
    public string value;
}

/*
USAGE EXAMPLE:

1. CSV Format (Resources/Localization/strings.csv):
Key,English,Spanish,French
ui.button.start,Start Game,Iniciar Juego,Commencer
ui.button.quit,Quit,Salir,Quitter
game.score,Score: {0},Puntuación: {0},Score: {0}

2. JSON Format:
{
  "entries": [
    {
      "key": "ui.button.start",
      "translations": [
        { "language": "en", "value": "Start Game" },
        { "language": "es", "value": "Iniciar Juego" }
      ]
    }
  ]
}

3. Runtime Usage:
string localizedText = LocalizedStringTable.Instance.GetString("ui.button.start");

4. Add at Runtime:
LocalizedStringTable.Instance.AddString("custom.key", SystemLanguage.English, "Custom Text");
*/
"""
    
    @staticmethod
    def generate_text_formatter():
        """Generate TextFormatter - Format with parameters (plurals, numbers)"""
        return """using UnityEngine;
using System.Collections.Generic;
using System.Text.RegularExpressions;

/// <summary>
/// Text Formatter - Format localized strings with parameters, plurals, and numbers
/// Supports string.Format syntax plus custom formatters
/// </summary>
public class TextFormatter : MonoBehaviour
{
    [Header("Formatting Rules")]
    public bool enablePluralRules = true;
    public bool enableNumberFormatting = true;
    public bool enableGenderRules = false;
    
    [Header("Number Formatting")]
    public string defaultNumberFormat = "N0"; // 1,234
    public string defaultCurrencyFormat = "C2"; // $1,234.56
    public string defaultPercentFormat = "P1"; // 50.5%
    
    private static TextFormatter instance;
    private Dictionary<string, PluralRule> pluralRules;
    
    public static TextFormatter Instance
    {
        get
        {
            if (instance == null)
            {
                instance = FindObjectOfType<TextFormatter>();
                if (instance == null)
                {
                    GameObject go = new GameObject("TextFormatter");
                    instance = go.AddComponent<TextFormatter>();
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
        
        InitializePluralRules();
    }
    
    void InitializePluralRules()
    {
        pluralRules = new Dictionary<string, PluralRule>();
        
        // English: 1 = singular, other = plural
        pluralRules["en"] = (n) => n == 1 ? 0 : 1;
        
        // Spanish/French: 0-1 = singular, other = plural
        pluralRules["es"] = (n) => (n == 0 || n == 1) ? 0 : 1;
        pluralRules["fr"] = (n) => (n == 0 || n == 1) ? 0 : 1;
        
        // Russian: complex rules
        pluralRules["ru"] = (n) =>
        {
            if (n % 10 == 1 && n % 100 != 11) return 0; // 1, 21, 31...
            if (n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20)) return 1; // 2-4, 22-24...
            return 2; // 0, 5-20, 25-30...
        };
    }
    
    public string Format(string key, params object[] args)
    {
        string template = LocalizedStringTable.Instance?.GetString(key);
        
        if (string.IsNullOrEmpty(template))
        {
            return $"[{key}]";
        }
        
        return FormatString(template, args);
    }
    
    public string FormatString(string template, params object[] args)
    {
        if (string.IsNullOrEmpty(template))
            return template;
        
        string result = template;
        
        // Process custom formatters
        if (enablePluralRules)
        {
            result = ProcessPlurals(result, args);
        }
        
        // Standard string.Format
        try
        {
            result = string.Format(result, args);
        }
        catch (System.Exception e)
        {
            Debug.LogWarning($"Format error: {e.Message}");
        }
        
        return result;
    }
    
    string ProcessPlurals(string template, object[] args)
    {
        // Pattern: {plural:0:singular|plural} or {plural:0:zero|one|other}
        string pattern = @"\{plural:(\d+):([^}]+)\}";
        
        return Regex.Replace(template, pattern, (match) =>
        {
            int argIndex = int.Parse(match.Groups[1].Value);
            string[] forms = match.Groups[2].Value.Split('|');
            
            if (argIndex >= args.Length || !(args[argIndex] is int || args[argIndex] is float))
            {
                return match.Value;
            }
            
            int count = System.Convert.ToInt32(args[argIndex]);
            int formIndex = GetPluralForm(count);
            
            if (formIndex >= forms.Length)
                formIndex = forms.Length - 1;
            
            return forms[formIndex];
        });
    }
    
    int GetPluralForm(int n)
    {
        string langCode = "en";
        
        if (LanguageManager.Instance != null)
        {
            langCode = LanguageManager.Instance.GetCurrentLanguageCode();
        }
        
        if (pluralRules.ContainsKey(langCode))
        {
            return pluralRules[langCode](n);
        }
        
        // Default: English rules
        return n == 1 ? 0 : 1;
    }
    
    public string FormatNumber(int number)
    {
        return number.ToString(defaultNumberFormat);
    }
    
    public string FormatNumber(float number, int decimals = 2)
    {
        return number.ToString($"N{decimals}");
    }
    
    public string FormatCurrency(float amount)
    {
        return amount.ToString(defaultCurrencyFormat);
    }
    
    public string FormatPercent(float value)
    {
        return value.ToString(defaultPercentFormat);
    }
    
    public string FormatTime(float seconds)
    {
        int hours = Mathf.FloorToInt(seconds / 3600);
        int minutes = Mathf.FloorToInt((seconds % 3600) / 60);
        int secs = Mathf.FloorToInt(seconds % 60);
        
        if (hours > 0)
            return $"{hours:00}:{minutes:00}:{secs:00}";
        else
            return $"{minutes:00}:{secs:00}";
    }
    
    public string FormatDate(System.DateTime date, string format = "d")
    {
        return date.ToString(format, System.Globalization.CultureInfo.CurrentCulture);
    }
}

public delegate int PluralRule(int n);

/*
USAGE EXAMPLE:

1. Simple Formatting:
   String table: "Hello, {0}!"
   string result = TextFormatter.Instance.Format("greeting", "World");
   // Result: "Hello, World!"

2. Plural Forms:
   String table: "You have {0} {plural:0:item|items}"
   string result = TextFormatter.Instance.Format("inventory.count", 1);
   // Result: "You have 1 item"
   result = TextFormatter.Instance.Format("inventory.count", 5);
   // Result: "You have 5 items"

3. Multiple Parameters:
   String table: "{0} killed {1} {plural:1:enemy|enemies}"
   string result = TextFormatter.Instance.Format("kill.message", "Player", 3);
   // Result: "Player killed 3 enemies"

4. Number Formatting:
   string score = TextFormatter.Instance.FormatNumber(1234567);
   // Result: "1,234,567"

5. Currency:
   string price = TextFormatter.Instance.FormatCurrency(19.99f);
   // Result: "$19.99"

6. Time:
   string time = TextFormatter.Instance.FormatTime(125.5f);
   // Result: "02:05"

CSV Examples:
Key,English,Spanish
inventory.count,"You have {0} {plural:0:item|items}","Tienes {0} {plural:0:objeto|objetos}"
score.display,"Score: {0}","Puntuación: {0}"
*/
"""
    
    @staticmethod
    def generate_all():
        """Generate all localized text systems"""
        return {
            'LocalizedText.cs': LocalizedTextGenerator.generate_localized_text(),
            'LocalizedStringTable.cs': LocalizedTextGenerator.generate_localized_string_table(),
            'TextFormatter.cs': LocalizedTextGenerator.generate_text_formatter()
        }
