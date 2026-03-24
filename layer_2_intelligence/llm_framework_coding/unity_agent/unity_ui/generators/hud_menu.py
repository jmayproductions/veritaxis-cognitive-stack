"""
Unity UI System - HUD & Menu Generator
Module #179

Generates HUD display and menu management systems.
"""


class HUDMenuGenerator:
    """Generator for HUD and menu systems"""
    
    def generate_hud_system(self) -> str:
        """
        Generate HUD System
        
        Complete heads-up display management
        """
        return '''using UnityEngine;
using UnityEngine.UI;
using TMPro;
using System.Collections.Generic;

/// <summary>
/// HUD System - Complete heads-up display management
/// Part of Module #179: Unity UI System
/// </summary>
public class HUDSystem : MonoBehaviour
{
    [Header("Health Display")]
    [SerializeField] private Slider healthBar;
    [SerializeField] private TextMeshProUGUI healthText;
    [SerializeField] private Image healthFillImage;
    [SerializeField] private Gradient healthColorGradient;
    
    [Header("Resource Displays")]
    [SerializeField] private Slider manaBar;
    [SerializeField] private TextMeshProUGUI manaText;
    [SerializeField] private Slider staminaBar;
    [SerializeField] private TextMeshProUGUI staminaText;
    [SerializeField] private TextMeshProUGUI currencyText;
    
    [Header("Player Info")]
    [SerializeField] private TextMeshProUGUI playerNameText;
    [SerializeField] private TextMeshProUGUI levelText;
    [SerializeField] private Slider experienceBar;
    
    [Header("Minimap")]
    [SerializeField] private RawImage minimapDisplay;
    [SerializeField] private Transform minimapPlayerIcon;
    [SerializeField] private Camera minimapCamera;
    
    [Header("Quest Tracker")]
    [SerializeField] private GameObject questTrackerPanel;
    [SerializeField] private Transform questListContainer;
    [SerializeField] private GameObject questEntryPrefab;
    
    [Header("Hotbar")]
    [SerializeField] private Transform hotbarContainer;
    [SerializeField] private GameObject hotbarSlotPrefab;
    [SerializeField] private int hotbarSlots = 10;
    
    [Header("Status Effects")]
    [SerializeField] private Transform statusEffectContainer;
    [SerializeField] private GameObject statusEffectIconPrefab;
    
    [Header("Indicators")]
    [SerializeField] private GameObject damageIndicatorPrefab;
    [SerializeField] private Transform indicatorContainer;
    [SerializeField] private GameObject interactionPrompt;
    [SerializeField] private TextMeshProUGUI interactionText;
    
    // State
    private List<HotbarSlot> hotbarSlots_list = new List<HotbarSlot>();
    private List<StatusEffectIcon> activeStatusIcons = new List<StatusEffectIcon>();
    private List<QuestTrackerEntry> activeQuests = new List<QuestTrackerEntry>();
    
    private void Awake()
    {
        InitializeHotbar();
        
        if (interactionPrompt != null)
        {
            interactionPrompt.SetActive(false);
        }
    }
    
    /// <summary>
    /// Update health display
    /// </summary>
    public void UpdateHealth(float current, float max)
    {
        if (healthBar != null)
        {
            healthBar.maxValue = max;
            healthBar.value = current;
        }
        
        if (healthText != null)
        {
            healthText.text = $"{Mathf.CeilToInt(current)} / {Mathf.CeilToInt(max)}";
        }
        
        if (healthFillImage != null && healthColorGradient != null)
        {
            float normalizedHealth = current / max;
            healthFillImage.color = healthColorGradient.Evaluate(normalizedHealth);
        }
    }
    
    /// <summary>
    /// Update mana display
    /// </summary>
    public void UpdateMana(float current, float max)
    {
        if (manaBar != null)
        {
            manaBar.maxValue = max;
            manaBar.value = current;
        }
        
        if (manaText != null)
        {
            manaText.text = $"{Mathf.CeilToInt(current)} / {Mathf.CeilToInt(max)}";
        }
    }
    
    /// <summary>
    /// Update stamina display
    /// </summary>
    public void UpdateStamina(float current, float max)
    {
        if (staminaBar != null)
        {
            staminaBar.maxValue = max;
            staminaBar.value = current;
        }
        
        if (staminaText != null)
        {
            staminaText.text = $"{Mathf.CeilToInt(current)} / {Mathf.CeilToInt(max)}";
        }
    }
    
    /// <summary>
    /// Update currency display
    /// </summary>
    public void UpdateCurrency(int amount)
    {
        if (currencyText != null)
        {
            currencyText.text = amount.ToString("N0");
        }
    }
    
    /// <summary>
    /// Update player info
    /// </summary>
    public void UpdatePlayerInfo(string playerName, int level, float currentExp, float nextLevelExp)
    {
        if (playerNameText != null)
        {
            playerNameText.text = playerName;
        }
        
        if (levelText != null)
        {
            levelText.text = $"Level {level}";
        }
        
        if (experienceBar != null)
        {
            experienceBar.maxValue = nextLevelExp;
            experienceBar.value = currentExp;
        }
    }
    
    /// <summary>
    /// Initialize hotbar
    /// </summary>
    private void InitializeHotbar()
    {
        if (hotbarContainer == null || hotbarSlotPrefab == null)
        {
            return;
        }
        
        for (int i = 0; i < hotbarSlots; i++)
        {
            GameObject slotObj = Instantiate(hotbarSlotPrefab, hotbarContainer);
            HotbarSlot slot = slotObj.GetComponent<HotbarSlot>();
            
            if (slot == null)
            {
                slot = slotObj.AddComponent<HotbarSlot>();
            }
            
            slot.Initialize(i);
            hotbarSlots_list.Add(slot);
        }
    }
    
    /// <summary>
    /// Update hotbar slot
    /// </summary>
    public void UpdateHotbarSlot(int slotIndex, Sprite icon, int quantity = 1, KeyCode hotkey = KeyCode.None)
    {
        if (slotIndex < 0 || slotIndex >= hotbarSlots_list.Count)
        {
            return;
        }
        
        hotbarSlots_list[slotIndex].UpdateSlot(icon, quantity, hotkey);
    }
    
    /// <summary>
    /// Clear hotbar slot
    /// </summary>
    public void ClearHotbarSlot(int slotIndex)
    {
        if (slotIndex >= 0 && slotIndex < hotbarSlots_list.Count)
        {
            hotbarSlots_list[slotIndex].ClearSlot();
        }
    }
    
    /// <summary>
    /// Add status effect icon
    /// </summary>
    public void AddStatusEffect(string effectId, Sprite icon, float duration)
    {
        if (statusEffectContainer == null || statusEffectIconPrefab == null)
        {
            return;
        }
        
        GameObject iconObj = Instantiate(statusEffectIconPrefab, statusEffectContainer);
        StatusEffectIcon effectIcon = iconObj.GetComponent<StatusEffectIcon>();
        
        if (effectIcon == null)
        {
            effectIcon = iconObj.AddComponent<StatusEffectIcon>();
        }
        
        effectIcon.Initialize(effectId, icon, duration);
        activeStatusIcons.Add(effectIcon);
    }
    
    /// <summary>
    /// Remove status effect icon
    /// </summary>
    public void RemoveStatusEffect(string effectId)
    {
        var icon = activeStatusIcons.Find(i => i.effectId == effectId);
        
        if (icon != null)
        {
            activeStatusIcons.Remove(icon);
            Destroy(icon.gameObject);
        }
    }
    
    /// <summary>
    /// Show damage indicator
    /// </summary>
    public void ShowDamageIndicator(Vector3 worldPosition, float damage, DamageType type = DamageType.Normal)
    {
        if (damageIndicatorPrefab == null || indicatorContainer == null)
        {
            return;
        }
        
        // Convert world position to screen position
        Vector3 screenPos = Camera.main.WorldToScreenPoint(worldPosition);
        
        GameObject indicatorObj = Instantiate(damageIndicatorPrefab, indicatorContainer);
        DamageIndicator indicator = indicatorObj.GetComponent<DamageIndicator>();
        
        if (indicator != null)
        {
            RectTransform rect = indicatorObj.GetComponent<RectTransform>();
            rect.position = screenPos;
            indicator.Show(damage, type);
        }
    }
    
    /// <summary>
    /// Show interaction prompt
    /// </summary>
    public void ShowInteractionPrompt(string text)
    {
        if (interactionPrompt != null)
        {
            interactionPrompt.SetActive(true);
        }
        
        if (interactionText != null)
        {
            interactionText.text = text;
        }
    }
    
    /// <summary>
    /// Hide interaction prompt
    /// </summary>
    public void HideInteractionPrompt()
    {
        if (interactionPrompt != null)
        {
            interactionPrompt.SetActive(false);
        }
    }
    
    /// <summary>
    /// Add quest to tracker
    /// </summary>
    public void AddQuestToTracker(string questId, string questName, List<string> objectives)
    {
        if (questListContainer == null || questEntryPrefab == null)
        {
            return;
        }
        
        GameObject entryObj = Instantiate(questEntryPrefab, questListContainer);
        QuestTrackerEntry entry = entryObj.GetComponent<QuestTrackerEntry>();
        
        if (entry == null)
        {
            entry = entryObj.AddComponent<QuestTrackerEntry>();
        }
        
        entry.Initialize(questId, questName, objectives);
        activeQuests.Add(entry);
    }
    
    /// <summary>
    /// Remove quest from tracker
    /// </summary>
    public void RemoveQuestFromTracker(string questId)
    {
        var quest = activeQuests.Find(q => q.questId == questId);
        
        if (quest != null)
        {
            activeQuests.Remove(quest);
            Destroy(quest.gameObject);
        }
    }
    
    /// <summary>
    /// Update quest objective
    /// </summary>
    public void UpdateQuestObjective(string questId, int objectiveIndex, bool completed)
    {
        var quest = activeQuests.Find(q => q.questId == questId);
        quest?.UpdateObjective(objectiveIndex, completed);
    }
    
    public enum DamageType
    {
        Normal,
        Critical,
        Heal,
        Miss
    }
}

/// <summary>
/// Hotbar Slot - Individual hotbar slot component
/// </summary>
public class HotbarSlot : MonoBehaviour
{
    public int slotIndex;
    public Image iconImage;
    public TextMeshProUGUI quantityText;
    public TextMeshProUGUI hotkeyText;
    
    public void Initialize(int index)
    {
        slotIndex = index;
        ClearSlot();
    }
    
    public void UpdateSlot(Sprite icon, int quantity, KeyCode hotkey)
    {
        if (iconImage != null)
        {
            iconImage.sprite = icon;
            iconImage.enabled = icon != null;
        }
        
        if (quantityText != null)
        {
            quantityText.text = quantity > 1 ? quantity.ToString() : "";
        }
        
        if (hotkeyText != null && hotkey != KeyCode.None)
        {
            hotkeyText.text = hotkey.ToString();
        }
    }
    
    public void ClearSlot()
    {
        if (iconImage != null)
        {
            iconImage.sprite = null;
            iconImage.enabled = false;
        }
        
        if (quantityText != null)
        {
            quantityText.text = "";
        }
    }
}

/// <summary>
/// Status Effect Icon - Status effect display
/// </summary>
public class StatusEffectIcon : MonoBehaviour
{
    public string effectId;
    public Image iconImage;
    public Image durationFillImage;
    private float duration;
    private float elapsed;
    
    public void Initialize(string id, Sprite icon, float durationTime)
    {
        effectId = id;
        duration = durationTime;
        elapsed = 0f;
        
        if (iconImage != null)
        {
            iconImage.sprite = icon;
        }
    }
    
    private void Update()
    {
        elapsed += Time.deltaTime;
        
        if (durationFillImage != null)
        {
            durationFillImage.fillAmount = 1f - (elapsed / duration);
        }
        
        if (elapsed >= duration)
        {
            Destroy(gameObject);
        }
    }
}

/// <summary>
/// Damage Indicator - Floating damage text
/// </summary>
public class DamageIndicator : MonoBehaviour
{
    [SerializeField] private TextMeshProUGUI damageText;
    [SerializeField] private float lifetime = 1f;
    [SerializeField] private float moveSpeed = 50f;
    
    public void Show(float damage, HUDSystem.DamageType type)
    {
        if (damageText != null)
        {
            damageText.text = Mathf.Abs(damage).ToString("F0");
            
            switch (type)
            {
                case HUDSystem.DamageType.Critical:
                    damageText.color = Color.red;
                    damageText.fontSize = 36;
                    break;
                case HUDSystem.DamageType.Heal:
                    damageText.color = Color.green;
                    damageText.text = "+" + damageText.text;
                    break;
                case HUDSystem.DamageType.Miss:
                    damageText.color = Color.gray;
                    damageText.text = "MISS";
                    break;
                default:
                    damageText.color = Color.white;
                    break;
            }
        }
        
        Destroy(gameObject, lifetime);
    }
    
    private void Update()
    {
        transform.position += Vector3.up * moveSpeed * Time.deltaTime;
    }
}

/// <summary>
/// Quest Tracker Entry - Quest display in HUD
/// </summary>
public class QuestTrackerEntry : MonoBehaviour
{
    public string questId;
    public TextMeshProUGUI questNameText;
    public Transform objectivesContainer;
    public GameObject objectivePrefab;
    
    private List<TextMeshProUGUI> objectiveTexts = new List<TextMeshProUGUI>();
    
    public void Initialize(string id, string name, List<string> objectives)
    {
        questId = id;
        
        if (questNameText != null)
        {
            questNameText.text = name;
        }
        
        foreach (var objective in objectives)
        {
            AddObjective(objective);
        }
    }
    
    private void AddObjective(string text)
    {
        if (objectivesContainer == null || objectivePrefab == null)
        {
            return;
        }
        
        GameObject obj = Instantiate(objectivePrefab, objectivesContainer);
        TextMeshProUGUI textComponent = obj.GetComponent<TextMeshProUGUI>();
        
        if (textComponent != null)
        {
            textComponent.text = "□ " + text;
            objectiveTexts.Add(textComponent);
        }
    }
    
    public void UpdateObjective(int index, bool completed)
    {
        if (index >= 0 && index < objectiveTexts.Count)
        {
            string currentText = objectiveTexts[index].text;
            objectiveTexts[index].text = completed ?
                currentText.Replace("□", "☑") :
                currentText.Replace("☑", "□");
        }
    }
}
'''
    
    def generate_menu_system(self) -> str:
        """
        Generate Menu System
        
        Complete menu management with navigation
        """
        return '''using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using System.Collections.Generic;
using System;

/// <summary>
/// Menu System - Complete menu management
/// Part of Module #179: Unity UI System
/// </summary>
public class MenuSystem : MonoBehaviour
{
    [Header("Menu Stack")]
    [SerializeField] private List<Menu> allMenus = new List<Menu>();
    private Stack<Menu> menuStack = new Stack<Menu>();
    
    [Header("Settings")]
    [SerializeField] private bool pauseGameOnMenu = true;
    [SerializeField] private KeyCode menuKey = KeyCode.Escape;
    
    [Header("Audio")]
    [SerializeField] private AudioClip menuOpenSound;
    [SerializeField] private AudioClip menuCloseSound;
    [SerializeField] private AudioClip buttonClickSound;
    
    private AudioSource audioSource;
    private static MenuSystem instance;
    
    public static MenuSystem Instance
    {
        get
        {
            if (instance == null)
            {
                instance = FindObjectOfType<MenuSystem>();
            }
            return instance;
        }
    }
    
    // Events
    public event Action<Menu> OnMenuOpened;
    public event Action<Menu> OnMenuClosed;
    
    private void Awake()
    {
        if (instance != null && instance != this)
        {
            Destroy(gameObject);
            return;
        }
        
        instance = this;
        
        audioSource = gameObject.AddComponent<AudioSource>();
        
        // Initialize all menus
        foreach (var menu in allMenus)
        {
            if (menu != null)
            {
                menu.Initialize(this);
                menu.gameObject.SetActive(false);
            }
        }
    }
    
    private void Update()
    {
        if (Input.GetKeyDown(menuKey))
        {
            if (menuStack.Count > 0)
            {
                CloseCurrentMenu();
            }
            else
            {
                OpenMenu("MainMenu");
            }
        }
    }
    
    /// <summary>
    /// Open menu by name
    /// </summary>
    public void OpenMenu(string menuName)
    {
        var menu = allMenus.Find(m => m.menuName == menuName);
        
        if (menu == null)
        {
            Debug.LogError($"Menu not found: {menuName}");
            return;
        }
        
        OpenMenu(menu);
    }
    
    /// <summary>
    /// Open menu
    /// </summary>
    public void OpenMenu(Menu menu)
    {
        if (menu == null)
        {
            return;
        }
        
        // Close current menu if exists
        if (menuStack.Count > 0)
        {
            var current = menuStack.Peek();
            current.gameObject.SetActive(false);
        }
        
        // Open new menu
        menuStack.Push(menu);
        menu.gameObject.SetActive(true);
        menu.OnOpen();
        
        // Pause game if configured
        if (pauseGameOnMenu)
        {
            Time.timeScale = 0f;
        }
        
        // Play sound
        if (menuOpenSound != null)
        {
            audioSource.PlayOneShot(menuOpenSound);
        }
        
        OnMenuOpened?.Invoke(menu);
    }
    
    /// <summary>
    /// Close current menu
    /// </summary>
    public void CloseCurrentMenu()
    {
        if (menuStack.Count == 0)
        {
            return;
        }
        
        var menu = menuStack.Pop();
        menu.OnClose();
        menu.gameObject.SetActive(false);
        
        // Reopen previous menu if exists
        if (menuStack.Count > 0)
        {
            var previous = menuStack.Peek();
            previous.gameObject.SetActive(true);
            previous.OnOpen();
        }
        else
        {
            // No more menus, resume game
            if (pauseGameOnMenu)
            {
                Time.timeScale = 1f;
            }
        }
        
        // Play sound
        if (menuCloseSound != null)
        {
            audioSource.PlayOneShot(menuCloseSound);
        }
        
        OnMenuClosed?.Invoke(menu);
    }
    
    /// <summary>
    /// Close all menus
    /// </summary>
    public void CloseAllMenus()
    {
        while (menuStack.Count > 0)
        {
            CloseCurrentMenu();
        }
    }
    
    /// <summary>
    /// Play button click sound
    /// </summary>
    public void PlayButtonSound()
    {
        if (buttonClickSound != null)
        {
            audioSource.PlayOneShot(buttonClickSound);
        }
    }
    
    /// <summary>
    /// Check if any menu is open
    /// </summary>
    public bool IsAnyMenuOpen()
    {
        return menuStack.Count > 0;
    }
    
    /// <summary>
    /// Get current menu
    /// </summary>
    public Menu GetCurrentMenu()
    {
        return menuStack.Count > 0 ? menuStack.Peek() : null;
    }
}

/// <summary>
/// Menu - Base class for all menus
/// </summary>
public abstract class Menu : MonoBehaviour
{
    [Header("Menu Settings")]
    public string menuName;
    public bool rememberPreviousMenu = true;
    
    [Header("Navigation")]
    public GameObject firstSelected;
    
    protected MenuSystem menuSystem;
    protected EventSystem eventSystem;
    
    /// <summary>
    /// Initialize menu
    /// </summary>
    public virtual void Initialize(MenuSystem system)
    {
        menuSystem = system;
        eventSystem = EventSystem.current;
    }
    
    /// <summary>
    /// Called when menu opens
    /// </summary>
    public virtual void OnOpen()
    {
        // Set first selected button
        if (firstSelected != null && eventSystem != null)
        {
            eventSystem.SetSelectedGameObject(firstSelected);
        }
    }
    
    /// <summary>
    /// Called when menu closes
    /// </summary>
    public virtual void OnClose()
    {
        // Override in derived classes
    }
    
    /// <summary>
    /// Close this menu
    /// </summary>
    public void Close()
    {
        menuSystem?.CloseCurrentMenu();
    }
    
    /// <summary>
    /// Open another menu
    /// </summary>
    public void OpenMenu(string menuName)
    {
        menuSystem?.OpenMenu(menuName);
    }
}

/// <summary>
/// Main Menu - Main menu implementation
/// </summary>
public class MainMenu : Menu
{
    public void NewGame()
    {
        Debug.Log("Starting new game...");
        menuSystem?.CloseAllMenus();
        // TODO: Load game scene
    }
    
    public void Continue()
    {
        Debug.Log("Continuing game...");
        menuSystem?.CloseAllMenus();
    }
    
    public void OpenSettings()
    {
        OpenMenu("SettingsMenu");
    }
    
    public void QuitGame()
    {
        Debug.Log("Quitting game...");
        Application.Quit();
        
        #if UNITY_EDITOR
        UnityEditor.EditorApplication.isPlaying = false;
        #endif
    }
}

/// <summary>
/// Pause Menu - In-game pause menu
/// </summary>
public class PauseMenu : Menu
{
    public void Resume()
    {
        Close();
    }
    
    public void OpenSettings()
    {
        OpenMenu("SettingsMenu");
    }
    
    public void ReturnToMainMenu()
    {
        menuSystem?.CloseAllMenus();
        // TODO: Load main menu scene
        Debug.Log("Returning to main menu...");
    }
}

/// <summary>
/// Settings Menu - Game settings
/// </summary>
public class SettingsMenu : Menu
{
    [Header("Audio Settings")]
    [SerializeField] private Slider masterVolumeSlider;
    [SerializeField] private Slider musicVolumeSlider;
    [SerializeField] private Slider sfxVolumeSlider;
    
    [Header("Graphics Settings")]
    [SerializeField] private TMPro.TMP_Dropdown qualityDropdown;
    [SerializeField] private TMPro.TMP_Dropdown resolutionDropdown;
    [SerializeField] private Toggle fullscreenToggle;
    
    public override void OnOpen()
    {
        base.OnOpen();
        LoadSettings();
    }
    
    private void LoadSettings()
    {
        // Load saved settings
        if (masterVolumeSlider != null)
        {
            masterVolumeSlider.value = PlayerPrefs.GetFloat("MasterVolume", 1f);
        }
        
        if (musicVolumeSlider != null)
        {
            musicVolumeSlider.value = PlayerPrefs.GetFloat("MusicVolume", 1f);
        }
        
        if (sfxVolumeSlider != null)
        {
            sfxVolumeSlider.value = PlayerPrefs.GetFloat("SFXVolume", 1f);
        }
        
        if (qualityDropdown != null)
        {
            qualityDropdown.value = QualitySettings.GetQualityLevel();
        }
        
        if (fullscreenToggle != null)
        {
            fullscreenToggle.isOn = Screen.fullScreen;
        }
    }
    
    public void ApplySettings()
    {
        // Save settings
        if (masterVolumeSlider != null)
        {
            PlayerPrefs.SetFloat("MasterVolume", masterVolumeSlider.value);
            AudioListener.volume = masterVolumeSlider.value;
        }
        
        if (musicVolumeSlider != null)
        {
            PlayerPrefs.SetFloat("MusicVolume", musicVolumeSlider.value);
        }
        
        if (sfxVolumeSlider != null)
        {
            PlayerPrefs.SetFloat("SFXVolume", sfxVolumeSlider.value);
        }
        
        if (qualityDropdown != null)
        {
            QualitySettings.SetQualityLevel(qualityDropdown.value);
        }
        
        if (fullscreenToggle != null)
        {
            Screen.fullScreen = fullscreenToggle.isOn;
        }
        
        PlayerPrefs.Save();
    }
    
    public void ResetToDefaults()
    {
        PlayerPrefs.DeleteAll();
        LoadSettings();
    }
}
'''
    
    def generate_all_hud_menu_systems(self) -> dict:
        """Generate all HUD and menu systems"""
        return {
            "HUDSystem.cs": self.generate_hud_system(),
            "MenuSystem.cs": self.generate_menu_system(),
        }
