"""
Unity Localization Module - Language, Text, Assets & Locale Systems
Module #190 - Multi-language support and cultural formatting
"""

import os
import sys

# Add generators to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'generators'))

from language_manager import LanguageManagerGenerator
from localized_text import LocalizedTextGenerator
from asset_localization import AssetLocalizationGenerator
from locale_systems import LocaleSystemGenerator


class LocalizationEngine:
    """Main engine for generating Unity localization systems"""
    
    def __init__(self, output_dir="Generated_Localization_Systems"):
        self.output_dir = output_dir
        self.generators = {
            'Language Manager': LanguageManagerGenerator,
            'Localized Text': LocalizedTextGenerator,
            'Asset Localization': AssetLocalizationGenerator,
            'Locale Systems': LocaleSystemGenerator
        }
    
    def generate_all(self):
        """Generate all localization systems"""
        os.makedirs(self.output_dir, exist_ok=True)
        
        all_systems = {}
        
        print("=" * 60)
        print("Unity Localization System Generator")
        print("Module #190 - Multi-Language Support & Cultural Formatting")
        print("=" * 60)
        print()
        
        for category, generator in self.generators.items():
            print(f"Generating {category}...")
            systems = generator.generate_all()
            
            for filename, code in systems.items():
                filepath = os.path.join(self.output_dir, filename)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(code)
                print(f"  ✓ {filename}")
                all_systems[filename] = code
            
            print()
        
        self._generate_summary(all_systems)
        
        print("=" * 60)
        print(f"Generated {len(all_systems)} localization systems")
        print(f"Output directory: {self.output_dir}")
        print("=" * 60)
        
        return all_systems
    
    def _generate_summary(self, systems):
        """Generate summary documentation"""
        summary = """# Unity Localization Systems - Generation Summary

## Module Information
- **Module Number**: #190
- **Category**: Unity Localization
- **Systems Generated**: {count}
- **Focus**: Multi-language support, cultural formatting, localized assets

## System Categories

### Language Manager (3 systems)
1. **LanguageManager** - Main language switching and management
   - Language selection and switching
   - Language persistence
   - Event-driven language changes
   - Support for multiple languages

2. **LanguageDetector** - Auto-detect system language
   - System language detection
   - Browser language detection (WebGL)
   - Fallback chain
   - Platform-specific detection

3. **LanguageSwitcher** - UI for language selection
   - Dropdown-based language selector
   - Cycle button support
   - Native language names
   - Flag icon support

### Localized Text (3 systems)
1. **LocalizedText** - Text component that auto-updates
   - Automatic text updates on language change
   - TextMeshPro and legacy Text support
   - Key-based string lookup
   - Fallback handling

2. **LocalizedStringTable** - Key-value translation system
   - CSV and JSON data loading
   - Multi-language string storage
   - Resources-based loading
   - Runtime string addition

3. **TextFormatter** - Format with parameters
   - String formatting with parameters
   - Plural rule handling
   - Number, currency, date formatting
   - Culture-aware formatting

### Asset Localization (3 systems)
1. **LocalizedAsset** - Generic asset localization
   - Universal asset localization base
   - Resources-based asset loading
   - Language-specific asset paths
   - Type-safe asset retrieval

2. **LocalizedAudio** - Audio clip localization
   - AudioClip switching per language
   - AudioSource integration
   - Voice-over support
   - Manual and automatic loading

3. **LocalizedSprite** - Sprite/texture localization
   - UI Image and SpriteRenderer support
   - Language-specific graphics
   - Signs, logos, and UI elements
   - Native size preservation

### Locale Systems (3 systems)
1. **LocaleProvider** - Locale data provider
   - Culture-specific data
   - Currency symbols
   - Number/date separators
   - RTL language support

2. **CultureFormatter** - Culture-specific formatting
   - Currency formatting
   - Date/time formatting
   - Number formatting
   - File size, distance formatting

3. **LocaleSelector** - Locale selection UI
   - Region/locale picker
   - Format preview
   - Culture-specific settings
   - Integration with language system

## Quick Start Guide

### Basic Setup
1. Add LanguageManager to scene
2. Add LocalizedStringTable with CSV/JSON data
3. Add LocalizedText components to UI text elements
4. Set localization keys on components

### CSV Data Format
```csv
Key,English,Spanish,French
ui.button.start,Start Game,Iniciar Juego,Commencer
ui.button.quit,Quit,Salir,Quitter
game.score,Score: {{0}},Puntuación: {{0}},Score: {{0}}
```

### Usage Examples
```csharp
// Change language
LanguageManager.Instance.SetLanguage(SystemLanguage.Spanish);

// Get localized string
string text = LocalizedStringTable.Instance.GetString("ui.button.start");

// Format with parameters
string msg = TextFormatter.Instance.Format("game.score", 1000);

// Format currency
string price = CultureFormatter.Instance.FormatCurrency(19.99m);

// Localized audio
LocalizedAudio audio = GetComponent<LocalizedAudio>();
audio.SetAudioKey("voiceover/intro");
```

## Folder Structure

### String Tables
```
Resources/
  Localization/
    strings.csv         # Main string table
    strings.json        # Alternative JSON format
```

### Localized Assets
```
Resources/
  Localization/
    en/                 # English assets
      ui/
        logo.png
      audio/
        intro.wav
    es/                 # Spanish assets
      ui/
        logo.png
      audio/
        intro.wav
```

## Key Features

### Language Management
- Multiple language support
- Persistent language selection
- Auto-detection
- Easy switching

### Text Localization
- Key-based translation
- CSV/JSON data sources
- Automatic updates
- Plural rules
- Parameter formatting

### Asset Localization
- Sprites and images
- Audio clips
- Generic assets
- Voice-overs

### Cultural Formatting
- Currency formatting
- Date/time formatting
- Number formatting
- RTL language support

## Integration Tips

1. **Start with Core Systems**
   - LanguageManager (singleton)
   - LocalizedStringTable (singleton)
   - LocaleProvider (singleton)

2. **Add UI Components**
   - LocalizedText on all text elements
   - LanguageSwitcher for user control
   - LocaleSelector for region settings

3. **Localize Assets**
   - LocalizedSprite for UI graphics with text
   - LocalizedAudio for voice-overs
   - Organize by language folders

4. **Use Formatters**
   - TextFormatter for dynamic text
   - CultureFormatter for numbers/dates
   - Consistent formatting across UI

## Best Practices

1. **Key Naming Convention**
   - Use dotted notation: "ui.menu.settings"
   - Group by category: "game.score", "game.level"
   - Keep keys consistent

2. **Fallback Strategy**
   - Always provide English as fallback
   - Set fallback text on components
   - Handle missing translations gracefully

3. **Testing**
   - Test all supported languages
   - Verify text fits in UI
   - Check RTL languages
   - Test formatting with various values

4. **Performance**
   - Load string tables once
   - Cache formatted strings when possible
   - Use Resources wisely
   - Consider AssetBundles for large projects

## Files Generated
{file_list}

---
Generated by Unity Localization Module #190
Total Systems: {count}
"""
        
        file_list = "\n".join([f"- {filename}" for filename in sorted(systems.keys())])
        
        summary = summary.format(
            count=len(systems),
            file_list=file_list
        )
        
        summary_path = os.path.join(self.output_dir, "GENERATION_SUMMARY.md")
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(summary)
        print(f"  ✓ GENERATION_SUMMARY.md")


def main():
    """Main execution function"""
    engine = LocalizationEngine()
    engine.generate_all()
    
    print("\n✓ Localization systems generated successfully!")
    print("\nNext steps:")
    print("1. Add LanguageManager, LocalizedStringTable, and LocaleProvider to your scene")
    print("2. Create localization CSV file in Resources/Localization/strings.csv")
    print("3. Add LocalizedText components to UI text elements")
    print("4. Set localization keys on components")
    print("5. Test language switching with LanguageSwitcher")


if __name__ == "__main__":
    main()
