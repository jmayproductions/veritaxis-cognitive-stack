using UnityEngine;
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
