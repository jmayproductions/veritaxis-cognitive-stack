# Unity Localization Module
**Module #190** - Multi-Language Support & Cultural Formatting

Complete localization system for Unity with language management, text translation, asset localization, and cultural formatting.

## 🌍 Features

### Language Management
- **LanguageManager** - Central language control system
- **LanguageDetector** - Automatic system language detection
- **LanguageSwitcher** - User-friendly language selection UI

### Text Localization
- **LocalizedText** - Auto-updating text components
- **LocalizedStringTable** - CSV/JSON translation storage
- **TextFormatter** - Parameter formatting with plurals

### Asset Localization
- **LocalizedAsset** - Generic asset localization base
- **LocalizedAudio** - Language-specific audio clips
- **LocalizedSprite** - Localized images and UI graphics

### Cultural Formatting
- **LocaleProvider** - Culture-specific data provider
- **CultureFormatter** - Currency, date, number formatting
- **LocaleSelector** - Region selection interface

## 📦 Generated Systems (12 Total)

| System | Description | Use Case |
|--------|-------------|----------|
| **LanguageManager.cs** | Language switching & management | Core language control |
| **LanguageDetector.cs** | Auto-detect system language | First-launch setup |
| **LanguageSwitcher.cs** | Language selection UI | Settings menu |
| **LocalizedText.cs** | Auto-updating text component | All UI text |
| **LocalizedStringTable.cs** | Translation data storage | CSV/JSON strings |
| **TextFormatter.cs** | Parameter & plural formatting | Dynamic text |
| **LocalizedAsset.cs** | Generic asset localization | Any Unity asset |
| **LocalizedAudio.cs** | Audio clip localization | Voice-overs |
| **LocalizedSprite.cs** | Sprite/texture localization | UI graphics |
| **LocaleProvider.cs** | Culture data provider | Regional settings |
| **CultureFormatter.cs** | Format dates/numbers/currency | Display formatting |
| **LocaleSelector.cs** | Locale selection UI | Region picker |

## 🚀 Quick Start

### 1. Run Generator
```python
python localization_engine.py
```

### 2. Setup Scene
```
1. Add LanguageManager to scene
2. Add LocalizedStringTable to scene
3. Add LocaleProvider to scene (optional)
```

### 3. Create String Table
Create `Resources/Localization/strings.csv`:
```csv
Key,English,Spanish,French,German,Japanese
ui.button.start,Start Game,Iniciar Juego,Commencer,Spiel Starten,ゲーム開始
ui.button.quit,Quit,Salir,Quitter,Beenden,終了
ui.menu.settings,Settings,Configuración,Paramètres,Einstellungen,設定
game.score,Score: {0},Puntuación: {0},Score: {0},Punktzahl: {0},スコア: {0}
game.items,You have {0} {plural:0:item|items},Tienes {0} {plural:0:objeto|objetos},Vous avez {0} {plural:0:objet|objets},Du hast {0} {plural:0:Gegenstand|Gegenstände},アイテム {0} 個
```

### 4. Add LocalizedText Component
```csharp
// Add LocalizedText to any TextMeshProUGUI or Text object
// Set localizationKey to "ui.button.start"
// Text updates automatically on language change
```

### 5. Add Language Switcher
```csharp
// Add LanguageSwitcher to GameObject with TMP_Dropdown
// Dropdown populates automatically with available languages
// Users can select their preferred language
```

## 📝 Usage Examples

### Basic Language Switching
```csharp
// Get current language
SystemLanguage current = LanguageManager.Instance.GetCurrentLanguage();

// Change language
LanguageManager.Instance.SetLanguage(SystemLanguage.Spanish);

// Change by code
LanguageManager.Instance.SetLanguageByCode("fr");

// Cycle through languages
LanguageManager.Instance.CycleLanguage();

// Listen to changes
LanguageManager.Instance.OnLanguageChanged.AddListener((lang) => {
    Debug.Log($"Language changed to: {lang}");
});
```

### Text Localization
```csharp
// Simple text localization (auto-updates)
LocalizedText localText = GetComponent<LocalizedText>();
localText.SetKey("ui.button.start");

// Get string manually
string text = LocalizedStringTable.Instance.GetString("ui.button.quit");

// Format with parameters
string score = TextFormatter.Instance.Format("game.score", 1000);
// Result: "Score: 1000" (or localized version)

// Plural formatting
string items = TextFormatter.Instance.Format("game.items", 5);
// Result: "You have 5 items" (or localized version with correct plural)
```

### Asset Localization
```csharp
// Localized audio (voice-overs)
LocalizedAudio audio = GetComponent<LocalizedAudio>();
audio.SetAudioKey("voiceover/intro");
audio.Play();

// Localized sprites (UI graphics with text)
LocalizedSprite sprite = GetComponent<LocalizedSprite>();
sprite.SetSpriteKey("ui/logo");

// Generic asset localization
LocalizedAsset asset = GetComponent<LocalizedAsset>();
asset.SetKey("prefabs/character");
GameObject prefab = asset.GetCurrentAsset<GameObject>();
```

### Cultural Formatting
```csharp
// Currency formatting
string price = CultureFormatter.Instance.FormatCurrency(19.99m);
// US: "$19.99"
// EU: "19,99 €"
// JP: "¥20"

// Number formatting
string score = CultureFormatter.Instance.FormatNumber(1234567.89);
// US: "1,234,567.89"
// EU: "1.234.567,89"

// Date formatting
string date = CultureFormatter.Instance.FormatDate(DateTime.Now);
// US: "12/25/2023"
// EU: "25/12/2023"
// JP: "2023/12/25"

// Time formatting
string time = CultureFormatter.Instance.FormatTime(DateTime.Now);
// US: "3:45 PM"
// EU: "15:45"
```

### Auto-Detection
```csharp
// Add LanguageDetector component to auto-detect on start
// It will:
// 1. Check saved preference
// 2. Try system language
// 3. Try browser language (WebGL)
// 4. Fall back to default
```

### Locale/Region Selection
```csharp
// Get locale info
LocaleData locale = LocaleProvider.Instance.GetCurrentLocale();
Debug.Log($"Locale: {locale.displayName}");
Debug.Log($"Currency: {locale.currencySymbol}");

// Check RTL
if (LocaleProvider.Instance.IsRightToLeft()) {
    // Adjust UI layout for RTL languages
}

// Change locale
LocaleProvider.Instance.SetLocale("ja-JP");
```

## 📁 Folder Structure

### String Tables
```
Resources/
  Localization/
    strings.csv         # Main translation table
    strings.json        # Alternative JSON format (optional)
```

### Localized Assets
```
Resources/
  Localization/
    Sprites/
      en/
        ui/
          logo.png
        signs/
          shop_sign.png
      es/
        ui/
          logo.png
        signs/
          shop_sign.png
    Audio/
      en/
        voiceover/
          intro.wav
          level_complete.wav
      es/
        voiceover/
          intro.wav
          level_complete.wav
```

## 🎨 UI Setup Examples

### Language Switcher Dropdown
```
1. Create UI Dropdown (TextMeshPro)
2. Add LanguageSwitcher component
3. Assign dropdown reference
4. (Optional) Assign flag sprites
5. Dropdown auto-populates with languages
```

### Settings Menu Example
```
Settings
├── [Dropdown: Language]  ← LanguageSwitcher
├── [Dropdown: Region]    ← LocaleSelector
└── [Button: Apply]
```

### Localized Text Setup
```
Every UI Text element:
1. Add LocalizedText component
2. Set localizationKey (e.g., "ui.button.start")
3. Set fallback text (optional)
4. Component auto-updates on language change
```

## 🔧 Advanced Features

### Custom Plural Rules
```csharp
// TextFormatter supports language-specific plural rules
// English: 1 = singular, other = plural
// Spanish: 0-1 = singular, other = plural
// Russian: Complex rules with 3 forms

// String table format:
"You have {0} {plural:0:item|items}"

// Usage:
TextFormatter.Instance.Format("inventory.count", 1);  // "1 item"
TextFormatter.Instance.Format("inventory.count", 5);  // "5 items"
```

### Manual Clip Assignment
```csharp
// Assign audio clips in Inspector instead of Resources
LocalizedAudio audio = GetComponent<LocalizedAudio>();
// Add entries to manualClips array in Inspector
// Useful for small projects or when not using Resources
```

### WebGL Browser Language Detection
```csharp
// LanguageDetector automatically detects browser language
// Requires JavaScript plugin (included in code comments)
// Falls back gracefully if not available
```

### JSON String Table Format
```json
{
  "entries": [
    {
      "key": "ui.button.start",
      "translations": [
        { "language": "en", "value": "Start Game" },
        { "language": "es", "value": "Iniciar Juego" },
        { "language": "fr", "value": "Commencer" }
      ]
    }
  ]
}
```

### RTL Language Support
```csharp
// Check if current language is RTL (Arabic, Hebrew, etc.)
if (LocaleProvider.Instance.IsRightToLeft()) {
    // Flip UI layout
    rectTransform.pivot = new Vector2(1, 0.5f);
    // Reverse text alignment
    textComponent.alignment = TextAlignmentOptions.Right;
}
```

## 🎯 Common Use Cases

### 1. Mobile Game with Multi-Language Support
```csharp
// Setup
- LanguageManager (auto-detect on first launch)
- LocalizedText on all UI
- LanguageSwitcher in settings
- CSV with 10+ languages

// Result: Players see game in their language
```

### 2. Educational App with Voice-Overs
```csharp
// Setup
- LocalizedAudio on narrator
- Separate voice-overs per language
- Professional voice actors per region

// Result: Native language narration
```

### 3. Global Business App
```csharp
// Setup
- LocaleProvider for regional settings
- CultureFormatter for all numbers/dates
- LocaleSelector for region choice
- Proper currency display

// Result: Correct regional formatting
```

### 4. Game with Text in Graphics
```csharp
// Setup
- LocalizedSprite on all signs
- Separate graphics per language
- Tutorial images with text

// Result: All graphics in player's language
```

## ⚙️ Configuration

### Supported Languages (Default)
- English (en)
- Spanish (es)
- French (fr)
- German (de)
- Italian (it)
- Japanese (ja)
- Korean (ko)
- Chinese (zh)
- Portuguese (pt)
- Russian (ru)
- Arabic (ar)

### Adding New Languages
```csharp
// In LanguageManager Inspector:
1. Add language to supportedLanguages list
2. Add column to CSV file
3. Create language folder in Resources/Localization/

// Done! System automatically supports new language
```

## 🐛 Troubleshooting

### Text Not Updating
- Check LocalizedText component is active
- Verify localizationKey matches CSV
- Check LanguageManager is in scene
- Ensure LocalizedStringTable loaded CSV

### Missing Translations
- Check CSV format (commas, quotes)
- Verify key spelling matches exactly
- Check fallbackText is set
- Enable showKeyIfMissing to see keys

### Audio Not Switching
- Verify file path matches audioKey
- Check language folders exist
- Ensure AudioSource component present
- Check Resources folder location

### Formatting Issues
- Verify LocaleProvider in scene
- Check culture code format (en-US)
- Test with different locales
- Check CultureFormatter settings

## 📚 API Reference

### LanguageManager
```csharp
SetLanguage(SystemLanguage language)
SetLanguageByCode(string code)
GetCurrentLanguage() → SystemLanguage
GetCurrentLanguageCode() → string
CycleLanguage()
IsLanguageSupported(SystemLanguage) → bool
```

### LocalizedStringTable
```csharp
GetString(string key) → string
HasKey(string key) → bool
AddString(string key, SystemLanguage lang, string value)
LoadStrings()
```

### TextFormatter
```csharp
Format(string key, params object[] args) → string
FormatString(string template, params object[] args) → string
FormatNumber(int number) → string
FormatCurrency(float amount) → string
FormatTime(float seconds) → string
```

### CultureFormatter
```csharp
FormatCurrency(decimal amount) → string
FormatNumber(double number, int decimals) → string
FormatDate(DateTime date) → string
FormatTime(DateTime time) → string
FormatPercent(float value) → string
```

## 🎓 Best Practices

1. **Key Naming**
   - Use hierarchical keys: "ui.menu.settings"
   - Group by feature: "game.score", "game.level"
   - Keep keys consistent and descriptive

2. **Fallback Strategy**
   - Always provide English translations
   - Set fallback text on components
   - Handle missing keys gracefully

3. **Testing**
   - Test all supported languages
   - Check text fits in UI bounds
   - Verify RTL language layouts
   - Test with longest translations

4. **Performance**
   - Load string tables once at startup
   - Cache formatted strings when possible
   - Use Resources for smaller projects
   - Consider AssetBundles for large projects

5. **Organization**
   - Keep CSV organized by category
   - Comment sections in CSV
   - Version control string tables
   - Use consistent formatting

## 📄 License
Part of Unity Modules Collection - Module #190

## 🤝 Integration
Works seamlessly with:
- Unity UI (Canvas, TextMeshPro)
- Audio systems
- Sprite systems
- Save systems (for preferences)
- Settings menus

---

**Module #190** | Unity Localization | 12 Systems Generated
