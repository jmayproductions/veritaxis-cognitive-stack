using System;
using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using UnityEngine.TestTools;

#if UNITY_EDITOR
namespace UnityTesting.PlayMode
{
    /// <summary>
    /// Framework for testing Unity UI in play mode.
    /// Provides utilities for simulating UI interactions and verifying UI state.
    /// Usage:
    ///   yield return UITester.ClickButton(myButton);
    ///   UITester.AssertButtonInteractable(myButton, true);
    /// </summary>
    public static class UITester
    {
        private static EventSystem eventSystem;
        
        /// <summary>
        /// Ensure EventSystem exists for UI testing.
        /// </summary>
        public static void EnsureEventSystem()
        {
            eventSystem = UnityEngine.Object.FindObjectOfType<EventSystem>();
            
            if (eventSystem == null)
            {
                var go = new GameObject("TestEventSystem");
                eventSystem = go.AddComponent<EventSystem>();
                go.AddComponent<StandaloneInputModule>();
                Debug.Log("[UITester] Created EventSystem for UI testing");
            }
        }
        
        /// <summary>
        /// Simulate a button click.
        /// </summary>
        public static IEnumerator ClickButton(Button button)
        {
            Assert.IsNotNull(button, "Button is null");
            Assert.IsTrue(button.interactable, "Button is not interactable");
            
            EnsureEventSystem();
            
            Debug.Log($"[UITester] Clicking button: {button.name}");
            button.onClick.Invoke();
            
            yield return null;
        }
        
        /// <summary>
        /// Simulate a toggle click.
        /// </summary>
        public static IEnumerator ClickToggle(Toggle toggle)
        {
            Assert.IsNotNull(toggle, "Toggle is null");
            Assert.IsTrue(toggle.interactable, "Toggle is not interactable");
            
            EnsureEventSystem();
            
            bool originalState = toggle.isOn;
            Debug.Log($"[UITester] Clicking toggle: {toggle.name} (from {originalState} to {!originalState})");
            
            toggle.isOn = !originalState;
            yield return null;
        }
        
        /// <summary>
        /// Simulate slider value change.
        /// </summary>
        public static IEnumerator SetSliderValue(Slider slider, float value)
        {
            Assert.IsNotNull(slider, "Slider is null");
            Assert.IsTrue(slider.interactable, "Slider is not interactable");
            
            EnsureEventSystem();
            
            Debug.Log($"[UITester] Setting slider value: {slider.name} = {value}");
            slider.value = value;
            
            yield return null;
        }
        
        /// <summary>
        /// Simulate input field text entry.
        /// </summary>
        public static IEnumerator EnterText(InputField inputField, string text)
        {
            Assert.IsNotNull(inputField, "InputField is null");
            Assert.IsTrue(inputField.interactable, "InputField is not interactable");
            
            EnsureEventSystem();
            
            Debug.Log($"[UITester] Entering text in {inputField.name}: '{text}'");
            inputField.text = text;
            inputField.onEndEdit.Invoke(text);
            
            yield return null;
        }
        
        /// <summary>
        /// Simulate dropdown selection.
        /// </summary>
        public static IEnumerator SelectDropdownOption(Dropdown dropdown, int optionIndex)
        {
            Assert.IsNotNull(dropdown, "Dropdown is null");
            Assert.IsTrue(dropdown.interactable, "Dropdown is not interactable");
            Assert.That(optionIndex, Is.InRange(0, dropdown.options.Count - 1), "Option index out of range");
            
            EnsureEventSystem();
            
            Debug.Log($"[UITester] Selecting dropdown option: {dropdown.name} index {optionIndex}");
            dropdown.value = optionIndex;
            
            yield return null;
        }
        
        /// <summary>
        /// Wait for a UI element to appear.
        /// </summary>
        public static IEnumerator WaitForUIElement<T>(Func<T> findElement, float timeout = 5f) where T : Component
        {
            float elapsed = 0f;
            T element = null;
            
            while (element == null && elapsed < timeout)
            {
                element = findElement();
                if (element == null)
                {
                    yield return null;
                    elapsed += Time.deltaTime;
                }
            }
            
            Assert.IsNotNull(element, $"UI element of type {typeof(T).Name} not found within {timeout} seconds");
        }
        
        /// <summary>
        /// Wait for a UI panel to be active.
        /// </summary>
        public static IEnumerator WaitForPanel(GameObject panel, bool activeState, float timeout = 5f)
        {
            Assert.IsNotNull(panel, "Panel is null");
            
            float elapsed = 0f;
            while (panel.activeSelf != activeState && elapsed < timeout)
            {
                yield return null;
                elapsed += Time.deltaTime;
            }
            
            Assert.AreEqual(activeState, panel.activeSelf, 
                $"Panel '{panel.name}' did not reach active state {activeState} within {timeout} seconds");
        }
        
        /// <summary>
        /// Assert that a button is interactable.
        /// </summary>
        public static void AssertButtonInteractable(Button button, bool expected)
        {
            Assert.IsNotNull(button, "Button is null");
            Assert.AreEqual(expected, button.interactable, 
                $"Button '{button.name}' interactable state should be {expected}");
        }
        
        /// <summary>
        /// Assert that a toggle is checked.
        /// </summary>
        public static void AssertToggleChecked(Toggle toggle, bool expected)
        {
            Assert.IsNotNull(toggle, "Toggle is null");
            Assert.AreEqual(expected, toggle.isOn, 
                $"Toggle '{toggle.name}' checked state should be {expected}");
        }
        
        /// <summary>
        /// Assert that a text element contains specific text.
        /// </summary>
        public static void AssertTextEquals(Text text, string expected)
        {
            Assert.IsNotNull(text, "Text component is null");
            Assert.AreEqual(expected, text.text, 
                $"Text '{text.name}' should contain '{expected}' but contains '{text.text}'");
        }
        
        /// <summary>
        /// Assert that a text element contains substring.
        /// </summary>
        public static void AssertTextContains(Text text, string substring)
        {
            Assert.IsNotNull(text, "Text component is null");
            Assert.IsTrue(text.text.Contains(substring), 
                $"Text '{text.name}' should contain '{substring}' but contains '{text.text}'");
        }
        
        /// <summary>
        /// Assert that an image has a specific sprite.
        /// </summary>
        public static void AssertImageSprite(Image image, Sprite expectedSprite)
        {
            Assert.IsNotNull(image, "Image is null");
            Assert.AreEqual(expectedSprite, image.sprite, 
                $"Image '{image.name}' should have sprite '{expectedSprite?.name}'");
        }
        
        /// <summary>
        /// Assert that a slider has a specific value.
        /// </summary>
        public static void AssertSliderValue(Slider slider, float expectedValue, float tolerance = 0.01f)
        {
            Assert.IsNotNull(slider, "Slider is null");
            Assert.That(Mathf.Abs(slider.value - expectedValue), Is.LessThan(tolerance),
                $"Slider '{slider.name}' should have value {expectedValue} but has {slider.value}");
        }
        
        /// <summary>
        /// Assert that a UI element is visible.
        /// </summary>
        public static void AssertUIVisible(GameObject uiElement)
        {
            Assert.IsNotNull(uiElement, "UI element is null");
            Assert.IsTrue(uiElement.activeInHierarchy, $"UI element '{uiElement.name}' should be visible");
        }
        
        /// <summary>
        /// Assert that a UI element is hidden.
        /// </summary>
        public static void AssertUIHidden(GameObject uiElement)
        {
            Assert.IsNotNull(uiElement, "UI element is null");
            Assert.IsFalse(uiElement.activeInHierarchy, $"UI element '{uiElement.name}' should be hidden");
        }
        
        /// <summary>
        /// Assert that a Canvas is rendered in the correct mode.
        /// </summary>
        public static void AssertCanvasRenderMode(Canvas canvas, RenderMode expectedMode)
        {
            Assert.IsNotNull(canvas, "Canvas is null");
            Assert.AreEqual(expectedMode, canvas.renderMode,
                $"Canvas '{canvas.name}' should be in {expectedMode} mode but is in {canvas.renderMode} mode");
        }
    }
}
#endif
