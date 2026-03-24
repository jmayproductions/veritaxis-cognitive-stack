using UnityEngine;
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
