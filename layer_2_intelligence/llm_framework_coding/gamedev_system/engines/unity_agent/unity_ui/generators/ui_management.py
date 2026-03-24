"""
Unity UI Intelligence - UI Management & Menu Systems
Module #170

Generates Unity C# code for UI management:
- UI Manager
- Menu system
- Screen transitions
- UI pooling
"""


class UIManagementGenerator:
    """Generate Unity C# code for UI management systems"""
    
    def __init__(self):
        self.namespace = "Game.UI"
    
    def generate_ui_manager(self) -> str:
        """
        Generate UIManager
        
        Features:
        - Screen stack management
        - UI pooling
        - Transition animations
        - Input blocking during transitions
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections;
using System.Collections.Generic;

namespace Game.UI
{
    /// <summary>
    /// Central UI manager with screen stack
    /// </summary>
    public class UIManager : MonoBehaviour
    {
        private static UIManager instance;
        public static UIManager Instance
        {
            get
            {
                if (instance == null)
                {
                    instance = FindObjectOfType<UIManager>();
                    if (instance == null)
                    {
                        GameObject go = new GameObject("UIManager");
                        instance = go.AddComponent<UIManager>();
                    }
                }
                return instance;
            }
        }
        
        [Header("Canvas")]
        [SerializeField] private Canvas mainCanvas;
        [SerializeField] private CanvasScaler canvasScaler;
        [SerializeField] private GraphicRaycaster raycaster;
        
        [Header("Screens")]
        [SerializeField] private UIScreen[] screens;
        
        [Header("Settings")]
        [SerializeField] private float defaultTransitionDuration = 0.3f;
        [SerializeField] private bool blockInputDuringTransitions = true;
        
        private Stack<UIScreen> screenStack = new Stack<UIScreen>();
        private Dictionary<string, UIScreen> screenMap = new Dictionary<string, UIScreen>();
        private bool isTransitioning = false;
        
        private void Awake()
        {
            if (instance == null)
            {
                instance = this;
                DontDestroyOnLoad(gameObject);
            }
            else if (instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            SetupCanvas();
            BuildScreenMap();
        }
        
        private void SetupCanvas()
        {
            if (mainCanvas == null)
            {
                mainCanvas = GetComponentInChildren<Canvas>();
                if (mainCanvas == null)
                {
                    GameObject canvasObj = new GameObject("MainCanvas");
                    canvasObj.transform.SetParent(transform);
                    mainCanvas = canvasObj.AddComponent<Canvas>();
                    mainCanvas.renderMode = RenderMode.ScreenSpaceOverlay;
                    
                    canvasScaler = canvasObj.AddComponent<CanvasScaler>();
                    canvasScaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
                    canvasScaler.referenceResolution = new Vector2(1920, 1080);
                    
                    raycaster = canvasObj.AddComponent<GraphicRaycaster>();
                }
            }
        }
        
        private void BuildScreenMap()
        {
            screenMap.Clear();
            foreach (var screen in screens)
            {
                if (screen != null)
                {
                    screenMap[screen.ScreenName] = screen;
                    screen.gameObject.SetActive(false);
                }
            }
        }
        
        /// <summary>
        /// Open screen and add to stack
        /// </summary>
        public void OpenScreen(string screenName, bool immediate = false)
        {
            if (isTransitioning && !immediate)
                return;
            
            if (!screenMap.ContainsKey(screenName))
            {
                Debug.LogWarning($"Screen '{screenName}' not found");
                return;
            }
            
            UIScreen screen = screenMap[screenName];
            StartCoroutine(OpenScreenCoroutine(screen, immediate));
        }
        
        private IEnumerator OpenScreenCoroutine(UIScreen screen, bool immediate)
        {
            if (blockInputDuringTransitions && !immediate)
            {
                isTransitioning = true;
                SetInputEnabled(false);
            }
            
            // Close current screen if exists
            if (screenStack.Count > 0)
            {
                UIScreen current = screenStack.Peek();
                if (immediate)
                {
                    current.HideImmediate();
                }
                else
                {
                    yield return StartCoroutine(current.Hide());
                }
            }
            
            // Open new screen
            screenStack.Push(screen);
            screen.gameObject.SetActive(true);
            
            if (immediate)
            {
                screen.ShowImmediate();
            }
            else
            {
                yield return StartCoroutine(screen.Show());
            }
            
            if (blockInputDuringTransitions && !immediate)
            {
                SetInputEnabled(true);
                isTransitioning = false;
            }
        }
        
        /// <summary>
        /// Close current screen
        /// </summary>
        public void CloseScreen(bool immediate = false)
        {
            if (screenStack.Count == 0)
                return;
            
            StartCoroutine(CloseScreenCoroutine(immediate));
        }
        
        private IEnumerator CloseScreenCoroutine(bool immediate)
        {
            if (blockInputDuringTransitions && !immediate)
            {
                isTransitioning = true;
                SetInputEnabled(false);
            }
            
            UIScreen current = screenStack.Pop();
            
            if (immediate)
            {
                current.HideImmediate();
            }
            else
            {
                yield return StartCoroutine(current.Hide());
            }
            
            current.gameObject.SetActive(false);
            
            // Show previous screen
            if (screenStack.Count > 0)
            {
                UIScreen previous = screenStack.Peek();
                previous.gameObject.SetActive(true);
                
                if (immediate)
                {
                    previous.ShowImmediate();
                }
                else
                {
                    yield return StartCoroutine(previous.Show());
                }
            }
            
            if (blockInputDuringTransitions && !immediate)
            {
                SetInputEnabled(true);
                isTransitioning = false;
            }
        }
        
        /// <summary>
        /// Close all screens
        /// </summary>
        public void CloseAllScreens(bool immediate = false)
        {
            StartCoroutine(CloseAllScreensCoroutine(immediate));
        }
        
        private IEnumerator CloseAllScreensCoroutine(bool immediate)
        {
            while (screenStack.Count > 0)
            {
                yield return StartCoroutine(CloseScreenCoroutine(immediate));
            }
        }
        
        /// <summary>
        /// Switch to screen (closes all, opens new)
        /// </summary>
        public void SwitchToScreen(string screenName, bool immediate = false)
        {
            StartCoroutine(SwitchToScreenCoroutine(screenName, immediate));
        }
        
        private IEnumerator SwitchToScreenCoroutine(string screenName, bool immediate)
        {
            yield return StartCoroutine(CloseAllScreensCoroutine(immediate));
            yield return StartCoroutine(OpenScreenCoroutine(screenMap[screenName], immediate));
        }
        
        private void SetInputEnabled(bool enabled)
        {
            if (raycaster != null)
            {
                raycaster.enabled = enabled;
            }
        }
        
        /// <summary>
        /// Get screen by name
        /// </summary>
        public UIScreen GetScreen(string screenName)
        {
            return screenMap.ContainsKey(screenName) ? screenMap[screenName] : null;
        }
        
        /// <summary>
        /// Check if screen is open
        /// </summary>
        public bool IsScreenOpen(string screenName)
        {
            if (!screenMap.ContainsKey(screenName))
                return false;
            
            return screenStack.Contains(screenMap[screenName]);
        }
        
        /// <summary>
        /// Get current screen
        /// </summary>
        public UIScreen GetCurrentScreen()
        {
            return screenStack.Count > 0 ? screenStack.Peek() : null;
        }
    }
}'''
    
    def generate_ui_screen(self) -> str:
        """
        Generate UIScreen base class
        
        Features:
        - Show/hide animations
        - Fade transitions
        - Scale transitions
        - Slide transitions
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections;

namespace Game.UI
{
    /// <summary>
    /// Base class for UI screens
    /// </summary>
    [RequireComponent(typeof(CanvasGroup))]
    public class UIScreen : MonoBehaviour
    {
        public enum TransitionType
        {
            None,
            Fade,
            Scale,
            SlideLeft,
            SlideRight,
            SlideUp,
            SlideDown
        }
        
        [Header("Screen Info")]
        [SerializeField] private string screenName;
        
        [Header("Transitions")]
        [SerializeField] private TransitionType showTransition = TransitionType.Fade;
        [SerializeField] private TransitionType hideTransition = TransitionType.Fade;
        [SerializeField] private float transitionDuration = 0.3f;
        [SerializeField] private AnimationCurve transitionCurve = AnimationCurve.EaseInOut(0, 0, 1, 1);
        
        private CanvasGroup canvasGroup;
        private RectTransform rectTransform;
        
        public string ScreenName => screenName;
        
        protected virtual void Awake()
        {
            canvasGroup = GetComponent<CanvasGroup>();
            rectTransform = GetComponent<RectTransform>();
        }
        
        /// <summary>
        /// Show screen with transition
        /// </summary>
        public IEnumerator Show()
        {
            yield return StartCoroutine(PlayTransition(showTransition, true));
            OnShown();
        }
        
        /// <summary>
        /// Hide screen with transition
        /// </summary>
        public IEnumerator Hide()
        {
            OnHiding();
            yield return StartCoroutine(PlayTransition(hideTransition, false));
        }
        
        /// <summary>
        /// Show immediately
        /// </summary>
        public void ShowImmediate()
        {
            canvasGroup.alpha = 1f;
            canvasGroup.interactable = true;
            canvasGroup.blocksRaycasts = true;
            rectTransform.localScale = Vector3.one;
            rectTransform.anchoredPosition = Vector2.zero;
            OnShown();
        }
        
        /// <summary>
        /// Hide immediately
        /// </summary>
        public void HideImmediate()
        {
            OnHiding();
            canvasGroup.alpha = 0f;
            canvasGroup.interactable = false;
            canvasGroup.blocksRaycasts = false;
        }
        
        private IEnumerator PlayTransition(TransitionType type, bool show)
        {
            float elapsed = 0f;
            
            // Setup start values
            Vector2 startPos = rectTransform.anchoredPosition;
            Vector3 startScale = rectTransform.localScale;
            float startAlpha = canvasGroup.alpha;
            
            Vector2 targetPos = Vector2.zero;
            Vector3 targetScale = Vector3.one;
            float targetAlpha = show ? 1f : 0f;
            
            switch (type)
            {
                case TransitionType.Fade:
                    if (!show) targetAlpha = 0f;
                    break;
                    
                case TransitionType.Scale:
                    if (!show)
                    {
                        targetScale = Vector3.zero;
                        targetAlpha = 0f;
                    }
                    else
                    {
                        startScale = Vector3.zero;
                        startAlpha = 0f;
                    }
                    break;
                    
                case TransitionType.SlideLeft:
                    if (show)
                    {
                        startPos = new Vector2(Screen.width, 0);
                        startAlpha = 1f;
                    }
                    else
                    {
                        targetPos = new Vector2(-Screen.width, 0);
                    }
                    break;
                    
                case TransitionType.SlideRight:
                    if (show)
                    {
                        startPos = new Vector2(-Screen.width, 0);
                        startAlpha = 1f;
                    }
                    else
                    {
                        targetPos = new Vector2(Screen.width, 0);
                    }
                    break;
                    
                case TransitionType.SlideUp:
                    if (show)
                    {
                        startPos = new Vector2(0, -Screen.height);
                        startAlpha = 1f;
                    }
                    else
                    {
                        targetPos = new Vector2(0, Screen.height);
                    }
                    break;
                    
                case TransitionType.SlideDown:
                    if (show)
                    {
                        startPos = new Vector2(0, Screen.height);
                        startAlpha = 1f;
                    }
                    else
                    {
                        targetPos = new Vector2(0, -Screen.height);
                    }
                    break;
            }
            
            // Set start values
            rectTransform.anchoredPosition = startPos;
            rectTransform.localScale = startScale;
            canvasGroup.alpha = startAlpha;
            
            if (show)
            {
                canvasGroup.interactable = true;
                canvasGroup.blocksRaycasts = true;
            }
            
            // Animate
            while (elapsed < transitionDuration)
            {
                elapsed += Time.deltaTime;
                float t = transitionCurve.Evaluate(elapsed / transitionDuration);
                
                rectTransform.anchoredPosition = Vector2.Lerp(startPos, targetPos, t);
                rectTransform.localScale = Vector3.Lerp(startScale, targetScale, t);
                canvasGroup.alpha = Mathf.Lerp(startAlpha, targetAlpha, t);
                
                yield return null;
            }
            
            // Set final values
            rectTransform.anchoredPosition = targetPos;
            rectTransform.localScale = targetScale;
            canvasGroup.alpha = targetAlpha;
            
            if (!show)
            {
                canvasGroup.interactable = false;
                canvasGroup.blocksRaycasts = false;
            }
        }
        
        /// <summary>
        /// Called when screen is shown
        /// </summary>
        protected virtual void OnShown() { }
        
        /// <summary>
        /// Called when screen starts hiding
        /// </summary>
        protected virtual void OnHiding() { }
    }
}'''
    
    def generate_menu_system(self) -> str:
        """
        Generate MenuSystem
        
        Features:
        - Main menu
        - Pause menu
        - Settings menu
        - Menu navigation
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using UnityEngine.SceneManagement;

namespace Game.UI
{
    /// <summary>
    /// Menu system for game menus
    /// </summary>
    public class MenuSystem : MonoBehaviour
    {
        [Header("Menu Screens")]
        [SerializeField] private UIScreen mainMenuScreen;
        [SerializeField] private UIScreen pauseMenuScreen;
        [SerializeField] private UIScreen settingsMenuScreen;
        
        [Header("Main Menu Buttons")]
        [SerializeField] private Button playButton;
        [SerializeField] private Button settingsButton;
        [SerializeField] private Button quitButton;
        
        [Header("Pause Menu Buttons")]
        [SerializeField] private Button resumeButton;
        [SerializeField] private Button pauseSettingsButton;
        [SerializeField] private Button mainMenuButton;
        
        [Header("Settings")]
        [SerializeField] private string gameSceneName = "GameScene";
        [SerializeField] private bool pauseTimeOnPause = true;
        
        private bool isPaused = false;
        
        private void Start()
        {
            SetupButtons();
        }
        
        private void Update()
        {
            // ESC to toggle pause
            if (Input.GetKeyDown(KeyCode.Escape))
            {
                if (isPaused)
                {
                    Resume();
                }
                else
                {
                    Pause();
                }
            }
        }
        
        private void SetupButtons()
        {
            // Main menu buttons
            if (playButton != null)
                playButton.onClick.AddListener(Play);
            if (settingsButton != null)
                settingsButton.onClick.AddListener(OpenSettings);
            if (quitButton != null)
                quitButton.onClick.AddListener(Quit);
            
            // Pause menu buttons
            if (resumeButton != null)
                resumeButton.onClick.AddListener(Resume);
            if (pauseSettingsButton != null)
                pauseSettingsButton.onClick.AddListener(OpenSettings);
            if (mainMenuButton != null)
                mainMenuButton.onClick.AddListener(ReturnToMainMenu);
        }
        
        /// <summary>
        /// Start game
        /// </summary>
        public void Play()
        {
            SceneManager.LoadScene(gameSceneName);
        }
        
        /// <summary>
        /// Pause game
        /// </summary>
        public void Pause()
        {
            if (isPaused)
                return;
            
            isPaused = true;
            
            if (pauseTimeOnPause)
                Time.timeScale = 0f;
            
            if (pauseMenuScreen != null)
            {
                UIManager.Instance.OpenScreen(pauseMenuScreen.ScreenName);
            }
        }
        
        /// <summary>
        /// Resume game
        /// </summary>
        public void Resume()
        {
            if (!isPaused)
                return;
            
            isPaused = false;
            
            if (pauseTimeOnPause)
                Time.timeScale = 1f;
            
            UIManager.Instance.CloseScreen();
        }
        
        /// <summary>
        /// Open settings
        /// </summary>
        public void OpenSettings()
        {
            if (settingsMenuScreen != null)
            {
                UIManager.Instance.OpenScreen(settingsMenuScreen.ScreenName);
            }
        }
        
        /// <summary>
        /// Return to main menu
        /// </summary>
        public void ReturnToMainMenu()
        {
            if (pauseTimeOnPause)
                Time.timeScale = 1f;
            
            isPaused = false;
            
            SceneManager.LoadScene("MainMenu");
        }
        
        /// <summary>
        /// Quit game
        /// </summary>
        public void Quit()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
        
        /// <summary>
        /// Check if paused
        /// </summary>
        public bool IsPaused()
        {
            return isPaused;
        }
    }
}'''
    
    def generate_all_ui_management_systems(self) -> dict:
        """Generate all UI management systems"""
        
        return {
            "UIManager.cs": self.generate_ui_manager(),
            "UIScreen.cs": self.generate_ui_screen(),
            "MenuSystem.cs": self.generate_menu_system()
        }


if __name__ == "__main__":
    generator = UIManagementGenerator()
    
    print("Unity UI Intelligence - UI Management & Menu Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. UIManager - Screen stack management")
    print("  2. UIScreen - Base screen with transitions")
    print("  3. MenuSystem - Menu navigation system")
    print("\n" + "=" * 60)
