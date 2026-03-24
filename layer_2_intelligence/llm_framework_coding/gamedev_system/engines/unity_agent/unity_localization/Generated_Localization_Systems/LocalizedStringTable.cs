using UnityEngine;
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
        string[] lines = csvContent.Split('
');
        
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
