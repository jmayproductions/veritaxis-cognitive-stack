using System;
using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

#if UNITY_EDITOR
namespace UnityTesting.Integration
{
    /// <summary>
    /// Harness for loading and testing Unity scenes in integration tests.
    /// Provides scene lifecycle management and utilities for scene-based testing.
    /// Usage:
    ///   [UnityTest]
    ///   public IEnumerator TestGameplayScene()
    ///   {
    ///       yield return SceneTestHarness.LoadSceneAsync("GameplayScene");
    ///       // Test scene contents
    ///       yield return SceneTestHarness.UnloadSceneAsync("GameplayScene");
    ///   }
    /// </summary>
    public static class SceneTestHarness
    {
        private static Scene? currentTestScene;
        private static bool isLoading = false;
        
        /// <summary>
        /// Load a scene asynchronously for testing.
        /// </summary>
        public static IEnumerator LoadSceneAsync(string sceneName, LoadSceneMode mode = LoadSceneMode.Additive)
        {
            if (isLoading)
            {
                Debug.LogWarning($"[SceneTestHarness] Already loading a scene, waiting...");
                yield return new WaitUntil(() => !isLoading);
            }
            
            isLoading = true;
            Debug.Log($"[SceneTestHarness] Loading scene: {sceneName}");
            
            AsyncOperation asyncLoad = SceneManager.LoadSceneAsync(sceneName, mode);
            if (asyncLoad == null)
            {
                isLoading = false;
                Assert.Fail($"Failed to load scene: {sceneName}");
                yield break;
            }
            
            while (!asyncLoad.isDone)
            {
                yield return null;
            }
            
            currentTestScene = SceneManager.GetSceneByName(sceneName);
            if (!currentTestScene.Value.isLoaded)
            {
                isLoading = false;
                Assert.Fail($"Scene {sceneName} loaded but is not active");
                yield break;
            }
            
            SceneManager.SetActiveScene(currentTestScene.Value);
            isLoading = false;
            
            Debug.Log($"[SceneTestHarness] Scene loaded: {sceneName}");
            
            // Wait one frame for scene initialization
            yield return null;
        }
        
        /// <summary>
        /// Unload a scene asynchronously.
        /// </summary>
        public static IEnumerator UnloadSceneAsync(string sceneName)
        {
            Debug.Log($"[SceneTestHarness] Unloading scene: {sceneName}");
            
            Scene scene = SceneManager.GetSceneByName(sceneName);
            if (!scene.isLoaded)
            {
                Debug.LogWarning($"[SceneTestHarness] Scene {sceneName} is not loaded");
                yield break;
            }
            
            AsyncOperation asyncUnload = SceneManager.UnloadSceneAsync(scene);
            if (asyncUnload == null)
            {
                Debug.LogWarning($"[SceneTestHarness] Failed to unload scene: {sceneName}");
                yield break;
            }
            
            while (!asyncUnload.isDone)
            {
                yield return null;
            }
            
            if (currentTestScene.HasValue && currentTestScene.Value.name == sceneName)
            {
                currentTestScene = null;
            }
            
            Debug.Log($"[SceneTestHarness] Scene unloaded: {sceneName}");
            
            // Wait for garbage collection
            yield return Resources.UnloadUnusedAssets();
        }
        
        /// <summary>
        /// Find a GameObject in the current test scene.
        /// </summary>
        public static GameObject FindInScene(string objectName)
        {
            if (!currentTestScene.HasValue)
            {
                Debug.LogWarning("[SceneTestHarness] No active test scene");
                return null;
            }
            
            GameObject[] rootObjects = currentTestScene.Value.GetRootGameObjects();
            foreach (var root in rootObjects)
            {
                if (root.name == objectName)
                    return root;
                
                Transform found = root.transform.Find(objectName);
                if (found != null)
                    return found.gameObject;
            }
            
            return null;
        }
        
        /// <summary>
        /// Find all GameObjects with a specific component in the scene.
        /// </summary>
        public static T[] FindComponentsInScene<T>() where T : Component
        {
            if (!currentTestScene.HasValue)
            {
                Debug.LogWarning("[SceneTestHarness] No active test scene");
                return new T[0];
            }
            
            return UnityEngine.Object.FindObjectsOfType<T>();
        }
        
        /// <summary>
        /// Wait for a GameObject to appear in the scene.
        /// </summary>
        public static IEnumerator WaitForGameObject(string objectName, float timeout = 5f)
        {
            float elapsed = 0f;
            GameObject obj = null;
            
            while (obj == null && elapsed < timeout)
            {
                obj = FindInScene(objectName);
                if (obj == null)
                {
                    yield return null;
                    elapsed += Time.deltaTime;
                }
            }
            
            if (obj == null)
            {
                Assert.Fail($"GameObject '{objectName}' not found within {timeout} seconds");
            }
        }
        
        /// <summary>
        /// Assert that the scene contains a specific GameObject.
        /// </summary>
        public static void AssertSceneContains(string objectName)
        {
            GameObject obj = FindInScene(objectName);
            Assert.IsNotNull(obj, $"Scene should contain GameObject '{objectName}'");
        }
        
        /// <summary>
        /// Assert that the scene contains a GameObject with a specific component.
        /// </summary>
        public static void AssertSceneContainsComponent<T>() where T : Component
        {
            T[] components = FindComponentsInScene<T>();
            Assert.IsTrue(components.Length > 0, 
                $"Scene should contain at least one GameObject with component {typeof(T).Name}");
        }
    }
}
#endif
