using System;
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
