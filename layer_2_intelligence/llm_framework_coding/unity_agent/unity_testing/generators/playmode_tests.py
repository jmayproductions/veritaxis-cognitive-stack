"""
PlayMode Test Generator
Generates play mode test framework for runtime gameplay and UI testing
"""

class PlayModeTestGenerator:
    """Generates comprehensive play mode testing infrastructure for Unity projects"""
    
    def __init__(self):
        self.namespace = "UnityTesting.PlayMode"
    
    def generate_playmode_runner(self) -> str:
        """
        Generates a play mode test runner with gameplay simulation support
        """
        return '''using System;
using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

#if UNITY_EDITOR
namespace UnityTesting.PlayMode
{
    /// <summary>
    /// Base class for play mode tests with runtime simulation support.
    /// Provides lifecycle management, time control, and input simulation.
    /// Usage:
    ///   [UnityTest]
    ///   public IEnumerator TestPlayerMovement()
    ///   {
    ///       yield return PlayModeRunner.SimulateFrames(10);
    ///       // Test gameplay behavior
    ///   }
    /// </summary>
    public abstract class PlayModeRunner
    {
        protected float originalTimeScale;
        protected float originalFixedDeltaTime;
        
        /// <summary>
        /// Setup before each play mode test.
        /// </summary>
        [SetUp]
        public virtual void SetupPlayMode()
        {
            originalTimeScale = Time.timeScale;
            originalFixedDeltaTime = Time.fixedDeltaTime;
            
            Time.timeScale = 1f;
            Physics.autoSimulation = true;
            Physics2D.simulationMode = SimulationMode2D.FixedUpdate;
            
            Debug.Log("[PlayModeRunner] Play mode test setup complete");
        }
        
        /// <summary>
        /// Teardown after each play mode test.
        /// </summary>
        [TearDown]
        public virtual void TeardownPlayMode()
        {
            Time.timeScale = originalTimeScale;
            Time.fixedDeltaTime = originalFixedDeltaTime;
            
            Debug.Log("[PlayModeRunner] Play mode test teardown complete");
        }
        
        /// <summary>
        /// Simulate a specific number of frames.
        /// </summary>
        protected IEnumerator SimulateFrames(int frameCount)
        {
            for (int i = 0; i < frameCount; i++)
            {
                yield return null;
            }
        }
        
        /// <summary>
        /// Simulate real-time seconds.
        /// </summary>
        protected IEnumerator SimulateSeconds(float seconds)
        {
            float elapsed = 0f;
            while (elapsed < seconds)
            {
                yield return null;
                elapsed += Time.deltaTime;
            }
        }
        
        /// <summary>
        /// Simulate physics updates.
        /// </summary>
        protected IEnumerator SimulatePhysicsUpdates(int updateCount)
        {
            for (int i = 0; i < updateCount; i++)
            {
                yield return new WaitForFixedUpdate();
            }
        }
        
        /// <summary>
        /// Set time scale for fast-forwarding or slow-motion testing.
        /// </summary>
        protected void SetTimeScale(float scale)
        {
            Time.timeScale = scale;
            Debug.Log($"[PlayModeRunner] Time scale set to {scale}");
        }
        
        /// <summary>
        /// Wait until a condition is true or timeout.
        /// </summary>
        protected IEnumerator WaitForCondition(Func<bool> condition, float timeout = 5f)
        {
            float elapsed = 0f;
            while (!condition() && elapsed < timeout)
            {
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            if (!condition())
            {
                Assert.Fail($"Condition not met within {timeout} seconds");
            }
        }
        
        /// <summary>
        /// Wait for end of frame.
        /// </summary>
        protected IEnumerator WaitForEndOfFrame()
        {
            yield return new WaitForEndOfFrame();
        }
        
        /// <summary>
        /// Simulate button press (hold for duration).
        /// </summary>
        protected IEnumerator SimulateButtonPress(string buttonName, float holdDuration = 0.1f)
        {
            Debug.Log($"[PlayModeRunner] Simulating button press: {buttonName}");
            
            // In a real implementation, you'd inject input here
            // This is a simplified version
            yield return SimulateSeconds(holdDuration);
        }
        
        /// <summary>
        /// Simulate axis input over time.
        /// </summary>
        protected IEnumerator SimulateAxisInput(string axisName, float value, float duration)
        {
            Debug.Log($"[PlayModeRunner] Simulating axis input: {axisName} = {value}");
            
            float elapsed = 0f;
            while (elapsed < duration)
            {
                // In a real implementation, you'd inject input here
                yield return null;
                elapsed += Time.deltaTime;
            }
        }
        
        /// <summary>
        /// Assert that gameplay state matches expected state.
        /// </summary>
        protected void AssertGameState(Func<bool> stateCheck, string message = "Game state is invalid")
        {
            Assert.IsTrue(stateCheck(), message);
        }
    }
}
#endif
'''
    
    def generate_gameplay_tester(self) -> str:
        """
        Generates gameplay testing utilities for testing game mechanics
        """
        return '''using System;
using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

#if UNITY_EDITOR
namespace UnityTesting.PlayMode
{
    /// <summary>
    /// Utilities for testing gameplay mechanics and interactions.
    /// Provides helpers for common gameplay testing scenarios.
    /// Usage:
    ///   yield return GameplayTester.TestPlayerAction(player, 
    ///       p => p.Jump(), 
    ///       p => p.IsGrounded == false);
    /// </summary>
    public static class GameplayTester
    {
        /// <summary>
        /// Test a player action and verify its effect.
        /// </summary>
        public static IEnumerator TestPlayerAction<T>(
            T player,
            Action<T> action,
            Func<T, bool> expectedResult,
            float timeout = 2f) where T : Component
        {
            Assert.IsNotNull(player, "Player is null");
            
            // Execute action
            action(player);
            
            // Wait for result
            float elapsed = 0f;
            while (!expectedResult(player) && elapsed < timeout)
            {
                yield return null;
                elapsed += Time.deltaTime;
            }
            
            Assert.IsTrue(expectedResult(player), "Player action did not produce expected result");
        }
        
        /// <summary>
        /// Test collision between two GameObjects.
        /// </summary>
        public static IEnumerator TestCollision(
            GameObject obj1,
            GameObject obj2,
            Action<GameObject, GameObject> onCollision,
            float timeout = 3f)
        {
            Assert.IsNotNull(obj1, "Object 1 is null");
            Assert.IsNotNull(obj2, "Object 2 is null");
            
            bool collisionDetected = false;
            
            // Add collision detector
            var detector = obj1.AddComponent<CollisionDetector>();
            detector.OnCollisionDetectedCallback = (other) =>
            {
                if (other.gameObject == obj2)
                {
                    collisionDetected = true;
                    onCollision?.Invoke(obj1, obj2);
                }
            };
            
            // Wait for collision
            float elapsed = 0f;
            while (!collisionDetected && elapsed < timeout)
            {
                yield return new WaitForFixedUpdate();
                elapsed += Time.fixedDeltaTime;
            }
            
            UnityEngine.Object.DestroyImmediate(detector);
            
            Assert.IsTrue(collisionDetected, $"Collision not detected within {timeout} seconds");
        }
        
        /// <summary>
        /// Test trigger interaction.
        /// </summary>
        public static IEnumerator TestTrigger(
            GameObject obj1,
            GameObject obj2,
            Action<GameObject, GameObject> onTrigger,
            float timeout = 3f)
        {
            Assert.IsNotNull(obj1, "Object 1 is null");
            Assert.IsNotNull(obj2, "Object 2 is null");
            
            bool triggerDetected = false;
            
            // Add trigger detector
            var detector = obj1.AddComponent<TriggerDetector>();
            detector.OnTriggerDetectedCallback = (other) =>
            {
                if (other.gameObject == obj2)
                {
                    triggerDetected = true;
                    onTrigger?.Invoke(obj1, obj2);
                }
            };
            
            // Wait for trigger
            float elapsed = 0f;
            while (!triggerDetected && elapsed < timeout)
            {
                yield return new WaitForFixedUpdate();
                elapsed += Time.fixedDeltaTime;
            }
            
            UnityEngine.Object.DestroyImmediate(detector);
            
            Assert.IsTrue(triggerDetected, $"Trigger not detected within {timeout} seconds");
        }
        
        /// <summary>
        /// Test damage system interaction.
        /// </summary>
        public static void TestDamage(GameObject target, float damageAmount, float expectedHealth)
        {
            Assert.IsNotNull(target, "Target is null");
            
            // Assuming a common Health interface or component
            // This is a generic example
            Debug.Log($"[GameplayTester] Testing damage on {target.name}: {damageAmount} damage");
            
            // In real implementation, you'd call the damage method and verify health
            Assert.That(expectedHealth, Is.GreaterThanOrEqualTo(0), "Health should not be negative");
        }
        
        /// <summary>
        /// Test pickup collection.
        /// </summary>
        public static IEnumerator TestPickup(
            GameObject player,
            GameObject pickup,
            Func<bool> pickupCollected,
            float timeout = 3f)
        {
            Assert.IsNotNull(player, "Player is null");
            Assert.IsNotNull(pickup, "Pickup is null");
            
            // Move player to pickup position
            player.transform.position = pickup.transform.position;
            
            // Wait for pickup
            float elapsed = 0f;
            while (!pickupCollected() && elapsed < timeout)
            {
                yield return null;
                elapsed += Time.deltaTime;
            }
            
            Assert.IsTrue(pickupCollected(), "Pickup was not collected");
        }
        
        /// <summary>
        /// Test respawn system.
        /// </summary>
        public static IEnumerator TestRespawn(
            GameObject player,
            Action killPlayer,
            Func<bool> isRespawned,
            float timeout = 5f)
        {
            Assert.IsNotNull(player, "Player is null");
            
            Vector3 originalPosition = player.transform.position;
            
            // Kill player
            killPlayer();
            
            // Wait for respawn
            float elapsed = 0f;
            while (!isRespawned() && elapsed < timeout)
            {
                yield return null;
                elapsed += Time.deltaTime;
            }
            
            Assert.IsTrue(isRespawned(), "Player did not respawn");
        }
        
        /// <summary>
        /// Test animation state transitions.
        /// </summary>
        public static IEnumerator TestAnimationState(
            Animator animator,
            string expectedState,
            float timeout = 2f)
        {
            Assert.IsNotNull(animator, "Animator is null");
            
            float elapsed = 0f;
            bool stateReached = false;
            
            while (!stateReached && elapsed < timeout)
            {
                AnimatorStateInfo stateInfo = animator.GetCurrentAnimatorStateInfo(0);
                if (stateInfo.IsName(expectedState))
                {
                    stateReached = true;
                }
                
                yield return null;
                elapsed += Time.deltaTime;
            }
            
            Assert.IsTrue(stateReached, $"Animation did not reach state '{expectedState}' within {timeout} seconds");
        }
        
        // Helper components for collision/trigger detection
        private class CollisionDetector : MonoBehaviour
        {
            public Action<Collision> OnCollisionDetectedCallback;
            
            private void OnCollisionEnter(Collision collision)
            {
                OnCollisionDetectedCallback?.Invoke(collision);
            }
        }
        
        private class TriggerDetector : MonoBehaviour
        {
            public Action<Collider> OnTriggerDetectedCallback;
            
            private void OnTriggerEnter(Collider other)
            {
                OnTriggerDetectedCallback?.Invoke(other);
            }
        }
    }
}
#endif
'''
    
    def generate_ui_tester(self) -> str:
        """
        Generates UI testing framework for testing Unity UI in play mode
        """
        return '''using System;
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
'''
    
    def generate(self, output_dir: str) -> dict:
        """Generate all play mode test systems"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        files = {
            'PlayModeRunner.cs': self.generate_playmode_runner(),
            'GameplayTester.cs': self.generate_gameplay_tester(),
            'UITester.cs': self.generate_ui_tester()
        }
        
        for filename, content in files.items():
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
        
        return files
