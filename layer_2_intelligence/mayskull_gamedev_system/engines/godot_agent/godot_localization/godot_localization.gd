extends Node
## Godot Localization System - Industry Grade
## Complete localization - translations, language switching, pluralization, formatting, region support

class_name LocalizationSystem

#region Data Classes

class TranslationEntry:
    var key: String = ""
    var translations: Dictionary = {}  # locale -> text
    var context: String = ""
    var pluralization: bool = false

class LocaleData:
    var locale_code: String = ""
    var language_name: String = ""
    var region_name: String = ""
    var text_direction: String = "ltr"  # ltr, rtl
    var date_format: String = "MM/DD/YYYY"
    var time_format: String = "12h"  # 12h, 24h
    var number_format: Dictionary = {
        "decimal_separator": ".",
        "thousands_separator": ",",
        "currency_symbol": "$",
        "currency_position": "prefix"
    }

class PluralRule:
    var locale: String = ""
    var rule_func: Callable = Callable()

#endregion

#region Signals

signal locale_changed(new_locale: String, old_locale: String)
signal translation_loaded(locale: String, count: int)
signal translation_missing(key: String, locale: String)
signal fallback_used(key: String, from_locale: String, to_locale: String)

#endregion

#region Properties

@export var default_locale: String = "en"
@export var fallback_locale: String = "en"
@export var enable_missing_translation_warnings: bool = true
@export var translation_directory: String = "res://translations"

var current_locale: String = ""
var available_locales: Dictionary = {}  # locale_code -> LocaleData
var translations: Dictionary = {}  # locale -> Dictionary[key -> text]
var translation_entries: Dictionary = {}  # key -> TranslationEntry

# Pluralization rules
var plural_rules: Dictionary = {}  # locale -> PluralRule

# Context translations
var context_translations: Dictionary = {}  # locale -> context -> key -> text

#endregion

func _ready() -> void:
    initialize_localization_system()
    setup_default_locales()
    load_translations()
    set_locale(default_locale)
    print("Localization System initialized - Industry Grade")

#region Initialization

func initialize_localization_system() -> void:
    # Get system locale
    var system_locale = OS.get_locale()
    if system_locale.length() >= 2:
        var lang_code = system_locale.substr(0, 2).to_lower()
        if is_locale_available(lang_code):
            default_locale = lang_code

func setup_default_locales() -> void:
    # English
    register_locale("en", "English", "United States", "ltr", "MM/DD/YYYY", "12h")
    
    # Spanish
    register_locale("es", "Español", "Spain", "ltr", "DD/MM/YYYY", "24h")
    
    # French
    register_locale("fr", "Français", "France", "ltr", "DD/MM/YYYY", "24h")
    
    # German
    register_locale("de", "Deutsch", "Germany", "ltr", "DD.MM.YYYY", "24h")
    
    # Japanese
    register_locale("ja", "日本語", "Japan", "ltr", "YYYY/MM/DD", "24h")
    
    # Chinese (Simplified)
    register_locale("zh", "中文", "China", "ltr", "YYYY-MM-DD", "24h")
    
    # Portuguese
    register_locale("pt", "Português", "Brazil", "ltr", "DD/MM/YYYY", "24h")
    
    # Russian
    register_locale("ru", "Русский", "Russia", "ltr", "DD.MM.YYYY", "24h")
    
    # Arabic
    register_locale("ar", "العربية", "Saudi Arabia", "rtl", "DD/MM/YYYY", "12h")
    
    # Setup default plural rules
    setup_plural_rules()

func setup_plural_rules() -> void:
    # English: one, other
    register_plural_rule("en", func(n): 
        if n == 1: return "one"
        return "other"
    )
    
    # Spanish/French/Portuguese: one, other
    register_plural_rule("es", func(n): 
        if n == 1: return "one"
        return "other"
    )
    register_plural_rule("fr", func(n): 
        if n == 0 or n == 1: return "one"
        return "other"
    )
    register_plural_rule("pt", func(n): 
        if n == 1: return "one"
        return "other"
    )
    
    # Russian: one, few, many, other
    register_plural_rule("ru", func(n):
        var mod10 = n % 10
        var mod100 = n % 100
        if mod10 == 1 and mod100 != 11: return "one"
        if mod10 >= 2 and mod10 <= 4 and (mod100 < 10 or mod100 >= 20): return "few"
        return "many"
    )
    
    # Arabic: zero, one, two, few, many, other
    register_plural_rule("ar", func(n):
        if n == 0: return "zero"
        if n == 1: return "one"
        if n == 2: return "two"
        var mod100 = n % 100
        if mod100 >= 3 and mod100 <= 10: return "few"
        if mod100 >= 11: return "many"
        return "other"
    )

#endregion

#region Locale Management

func register_locale(locale_code: String, language_name: String, region_name: String,
                     text_direction: String = "ltr", date_format: String = "MM/DD/YYYY",
                     time_format: String = "12h") -> void:
    var locale_data = LocaleData.new()
    locale_data.locale_code = locale_code
    locale_data.language_name = language_name
    locale_data.region_name = region_name
    locale_data.text_direction = text_direction
    locale_data.date_format = date_format
    locale_data.time_format = time_format
    
    available_locales[locale_code] = locale_data

func set_locale(locale_code: String) -> bool:
    if not is_locale_available(locale_code):
        push_warning("Locale not available: " + locale_code)
        return false
    
    var old_locale = current_locale
    current_locale = locale_code
    
    # Set Godot's TranslationServer locale
    TranslationServer.set_locale(locale_code)
    
    locale_changed.emit(current_locale, old_locale)
    return true

func get_current_locale() -> String:
    return current_locale

func is_locale_available(locale_code: String) -> bool:
    return available_locales.has(locale_code)

func get_available_locales() -> Array[String]:
    var locales: Array[String] = []
    locales.assign(available_locales.keys())
    return locales

func get_locale_display_name(locale_code: String) -> String:
    if available_locales.has(locale_code):
        var locale_data = available_locales[locale_code]
        return locale_data.language_name
    return locale_code

#endregion

#region Translation Loading

func load_translations() -> void:
    # Load from CSV files
    load_translations_from_csv()
    
    # Load from Godot Translation resources
    load_godot_translations()

func load_translations_from_csv() -> void:
    var dir = DirAccess.open(translation_directory)
    if not dir:
        return
    
    dir.list_dir_begin()
    var file_name = dir.get_next()
    
    while file_name != "":
        if file_name.ends_with(".csv"):
            parse_csv_translation(translation_directory + "/" + file_name)
        file_name = dir.get_next()
    
    dir.list_dir_end()

func parse_csv_translation(file_path: String) -> void:
    if not FileAccess.file_exists(file_path):
        return
    
    var file = FileAccess.open(file_path, FileAccess.READ)
    if not file:
        return
    
    # First line is header with locales
    var header = file.get_csv_line()
    var locales = header.slice(1)  # Skip first column (keys)
    
    # Read translations
    while not file.eof_reached():
        var line = file.get_csv_line()
        if line.size() < 2:
            continue
        
        var key = line[0]
        for i in range(locales.size()):
            if i + 1 < line.size():
                var locale = locales[i]
                var text = line[i + 1]
                add_translation(key, locale, text)
    
    file.close()

func load_godot_translations() -> void:
    # Load Translation resources
    for locale in available_locales.keys():
        var translation_path = translation_directory + "/" + locale + ".translation"
        if ResourceLoader.exists(translation_path):
            var translation = load(translation_path) as Translation
            if translation:
                TranslationServer.add_translation(translation)

func add_translation(key: String, locale: String, text: String) -> void:
    if not translations.has(locale):
        translations[locale] = {}
    
    translations[locale][key] = text
    
    # Store in entry
    if not translation_entries.has(key):
        var entry = TranslationEntry.new()
        entry.key = key
        translation_entries[key] = entry
    
    translation_entries[key].translations[locale] = text

#endregion

#region Translation Retrieval

func tr(key: String, context: String = "") -> String:
    return get_translation(key, current_locale, context)

func get_translation(key: String, locale: String = "", context: String = "") -> String:
    if locale.is_empty():
        locale = current_locale
    
    # Check context translations first
    if not context.is_empty():
        if context_translations.has(locale):
            if context_translations[locale].has(context):
                if context_translations[locale][context].has(key):
                    return context_translations[locale][context][key]
    
    # Check regular translations
    if translations.has(locale) and translations[locale].has(key):
        return translations[locale][key]
    
    # Try fallback locale
    if locale != fallback_locale:
        if translations.has(fallback_locale) and translations[fallback_locale].has(key):
            fallback_used.emit(key, locale, fallback_locale)
            return translations[fallback_locale][key]
    
    # Missing translation
    if enable_missing_translation_warnings:
        translation_missing.emit(key, locale)
        push_warning("Missing translation: %s (%s)" % [key, locale])
    
    return key

func tr_n(key: String, count: int, context: String = "") -> String:
    var plural_form = get_plural_form(count, current_locale)
    var plural_key = key + "." + plural_form
    
    var text = get_translation(plural_key, current_locale, context)
    
    # Replace {n} with count
    text = text.replace("{n}", str(count))
    
    return text

func get_plural_form(count: int, locale: String) -> String:
    if plural_rules.has(locale):
        var rule = plural_rules[locale]
        if rule.rule_func.is_valid():
            return rule.rule_func.call(count)
    
    # Default English rule
    return "one" if count == 1 else "other"

#endregion

#region Pluralization

func register_plural_rule(locale: String, rule_func: Callable) -> void:
    var rule = PluralRule.new()
    rule.locale = locale
    rule.rule_func = rule_func
    plural_rules[locale] = rule

func add_plural_translation(key: String, locale: String, forms: Dictionary) -> void:
    # forms: {"one": "1 item", "other": "{n} items"}
    for form in forms.keys():
        var plural_key = key + "." + form
        add_translation(plural_key, locale, forms[form])

#endregion

#region Formatting

func format_date(date: Dictionary, locale: String = "") -> String:
    if locale.is_empty():
        locale = current_locale
    
    if not available_locales.has(locale):
        locale = fallback_locale
    
    var locale_data = available_locales[locale]
    var format = locale_data.date_format
    
    format = format.replace("YYYY", str(date.get("year", 2024)))
    format = format.replace("MM", "%02d" % date.get("month", 1))
    format = format.replace("DD", "%02d" % date.get("day", 1))
    
    return format

func format_time(time: Dictionary, locale: String = "") -> String:
    if locale.is_empty():
        locale = current_locale
    
    if not available_locales.has(locale):
        locale = fallback_locale
    
    var locale_data = available_locales[locale]
    var hour = time.get("hour", 0)
    var minute = time.get("minute", 0)
    
    if locale_data.time_format == "12h":
        var period = "AM" if hour < 12 else "PM"
        hour = hour % 12
        if hour == 0:
            hour = 12
        return "%d:%02d %s" % [hour, minute, period]
    else:
        return "%02d:%02d" % [hour, minute]

func format_number(number: float, decimals: int = 2, locale: String = "") -> String:
    if locale.is_empty():
        locale = current_locale
    
    if not available_locales.has(locale):
        locale = fallback_locale
    
    var locale_data = available_locales[locale]
    var format_settings = locale_data.number_format
    
    var formatted = ("%.{0}f" % decimals) % number
    
    # Replace separators
    var parts = formatted.split(".")
    if parts.size() == 2:
        # Add thousands separator
        var integer_part = parts[0]
        var result = ""
        var count = 0
        for i in range(integer_part.length() - 1, -1, -1):
            if count > 0 and count % 3 == 0:
                result = format_settings["thousands_separator"] + result
            result = integer_part[i] + result
            count += 1
        
        formatted = result + format_settings["decimal_separator"] + parts[1]
    
    return formatted

func format_currency(amount: float, locale: String = "") -> String:
    if locale.is_empty():
        locale = current_locale
    
    if not available_locales.has(locale):
        locale = fallback_locale
    
    var locale_data = available_locales[locale]
    var format_settings = locale_data.number_format
    
    var number_str = format_number(amount, 2, locale)
    var symbol = format_settings["currency_symbol"]
    
    if format_settings["currency_position"] == "prefix":
        return symbol + number_str
    else:
        return number_str + symbol

#endregion

#region Context Translations

func add_context_translation(key: String, locale: String, context: String, text: String) -> void:
    if not context_translations.has(locale):
        context_translations[locale] = {}
    
    if not context_translations[locale].has(context):
        context_translations[locale][context] = {}
    
    context_translations[locale][context][key] = text

#endregion

#region Export/Import

func export_translations_to_csv(file_path: String) -> void:
    var file = FileAccess.open(file_path, FileAccess.WRITE)
    if not file:
        return
    
    # Write header
    var header = "key"
    for locale in available_locales.keys():
        header += "," + locale
    file.store_line(header)
    
    # Write translations
    for key in translation_entries.keys():
        var entry = translation_entries[key]
        var line = key
        for locale in available_locales.keys():
            var text = entry.translations.get(locale, "")
            line += "," + text.replace(",", "\\,")
        file.store_line(line)
    
    file.close()

#endregion

#region Utility

func get_translation_coverage(locale: String) -> float:
    if not translations.has(locale):
        return 0.0
    
    var total_keys = translation_entries.size()
    if total_keys == 0:
        return 0.0
    
    var translated = translations[locale].size()
    return float(translated) / float(total_keys)

func get_missing_translations(locale: String) -> Array[String]:
    var missing: Array[String] = []
    
    for key in translation_entries.keys():
        if not translations.has(locale) or not translations[locale].has(key):
            missing.append(key)
    
    return missing

func clear_translations() -> void:
    translations.clear()
    translation_entries.clear()
    context_translations.clear()

#endregion
