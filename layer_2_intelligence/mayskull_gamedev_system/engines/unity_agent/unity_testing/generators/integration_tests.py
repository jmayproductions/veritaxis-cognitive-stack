"""
Integration Test Generator
Generates integration test framework for scene, component, and system testing
"""

class IntegrationTestGenerator:
    """Generates comprehensive integration testing infrastructure for Unity projects"""
    
    def __init__(self):
        self.namespace = "UnityTesting.Integration"
    
    def generate_scene_test_harness(self) -> str:
        """
        Generates a scene testing harness for loading and testing Unity scenes
        """
        return '''using System;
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
'''
    
    def generate_component_tester(self) -> str:
        """
        Generates a component testing framework for isolated component testing
        """
        return '''using System;
using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

#if UNITY_EDITOR
namespace UnityTesting.Integration
{
    /// <summary>
    /// Framework for testing Unity components in isolation.
    /// Provides utilities for setting up test environments for components.
    /// Usage:
    ///   var tester = new ComponentTester<PlayerController>();
    ///   tester.Setup();
    ///   var component = tester.Component;
    ///   // Test component behavior
    ///   tester.Teardown();
    /// </summary>
    public class ComponentTester<T> where T : Component
    {
        public GameObject TestGameObject { get; private set; }
        public T Component { get; private set; }
        private Action<GameObject> setupCallback;
        private Action teardownCallback;
        
        /// <summary>
        /// Configure setup callback to prepare the test environment.
        /// </summary>
        public ComponentTester<T> WithSetup(Action<GameObject> callback)
        {
            setupCallback = callback;
            return this;
        }
        
        /// <summary>
        /// Configure teardown callback to clean up after tests.
        /// </summary>
        public ComponentTester<T> WithTeardown(Action callback)
        {
            teardownCallback = callback;
            return this;
        }
        
        /// <summary>
        /// Setup the test environment and create the component.
        /// </summary>
        public void Setup()
        {
            TestGameObject = new GameObject($"Test_{typeof(T).Name}");
            Component = TestGameObject.AddComponent<T>();
            
            setupCallback?.Invoke(TestGameObject);
            
            Debug.Log($"[ComponentTester] Setup complete for {typeof(T).Name}");
        }
        
        /// <summary>
        /// Teardown and cleanup the test environment.
        /// </summary>
        public void Teardown()
        {
            teardownCallback?.Invoke();
            
            if (TestGameObject != null)
            {
                UnityEngine.Object.DestroyImmediate(TestGameObject);
            }
            
            Debug.Log($"[ComponentTester] Teardown complete for {typeof(T).Name}");
        }
        
        /// <summary>
        /// Add a required component dependency.
        /// </summary>
        public TDep AddDependency<TDep>() where TDep : Component
        {
            if (TestGameObject == null)
            {
                throw new InvalidOperationException("Must call Setup() first");
            }
            
            return TestGameObject.AddComponent<TDep>();
        }
        
        /// <summary>
        /// Wait for the component to reach a specific state.
        /// </summary>
        public IEnumerator WaitForState(Func<T, bool> statePredicate, float timeout = 5f)
        {
            float elapsed = 0f;
            
            while (!statePredicate(Component) && elapsed < timeout)
            {
                yield return null;
                elapsed += Time.deltaTime;
            }
            
            if (!statePredicate(Component))
            {
                Assert.Fail($"Component did not reach expected state within {timeout} seconds");
            }
        }
        
        /// <summary>
        /// Simulate multiple frames of updates.
        /// </summary>
        public IEnumerator SimulateFrames(int frameCount)
        {
            for (int i = 0; i < frameCount; i++)
            {
                yield return null;
            }
        }
        
        /// <summary>
        /// Assert that the component is in a valid state.
        /// </summary>
        public void AssertValidState(Func<T, bool> validationFunc, string message = "Component is not in valid state")
        {
            Assert.IsTrue(validationFunc(Component), message);
        }
    }
    
    /// <summary>
    /// Static helper for quick component testing scenarios.
    /// </summary>
    public static class ComponentTestHelper
    {
        /// <summary>
        /// Create and test a component in a single frame.
        /// </summary>
        public static void TestComponent<T>(Action<T> testAction) where T : Component
        {
            var tester = new ComponentTester<T>();
            try
            {
                tester.Setup();
                testAction(tester.Component);
            }
            finally
            {
                tester.Teardown();
            }
        }
        
        /// <summary>
        /// Create and test a component over multiple frames.
        /// </summary>
        public static IEnumerator TestComponentAsync<T>(Func<T, IEnumerator> testAction) where T : Component
        {
            var tester = new ComponentTester<T>();
            tester.Setup();
            
            try
            {
                yield return testAction(tester.Component);
            }
            finally
            {
                tester.Teardown();
            }
        }
        
        /// <summary>
        /// Test component with dependencies.
        /// </summary>
        public static void TestComponentWithDependencies<T>(
            Action<GameObject> setupDependencies,
            Action<T> testAction) where T : Component
        {
            var tester = new ComponentTester<T>()
                .WithSetup(setupDependencies);
            
            try
            {
                tester.Setup();
                testAction(tester.Component);
            }
            finally
            {
                tester.Teardown();
            }
        }
    }
}
#endif
'''
    
    def generate_system_tester(self) -> str:
        """
        Generates a system testing framework for multi-component system tests
        """
        return '''using System;
using System.Collections;
using System.Collections.Generic;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

#if UNITY_EDITOR
namespace UnityTesting.Integration
{
    /// <summary>
    /// Framework for testing systems composed of multiple interacting components.
    /// Provides orchestration and verification utilities for complex integration tests.
    /// Usage:
    ///   var tester = new SystemTester("PlayerCombatSystem");
    ///   tester.AddActor("Player", typeof(PlayerController), typeof(HealthComponent));
    ///   tester.AddActor("Enemy", typeof(AIController), typeof(HealthComponent));
    ///   tester.Setup();
    ///   // Test system interactions
    ///   tester.Teardown();
    /// </summary>
    public class SystemTester
    {
        public string SystemName { get; private set; }
        public Dictionary<string, GameObject> Actors { get; private set; }
        
        private List<ActorDefinition> actorDefinitions = new List<ActorDefinition>();
        private Action<SystemTester> setupCallback;
        private Action<SystemTester> teardownCallback;
        private GameObject systemRoot;
        
        private class ActorDefinition
        {
            public string Name;
            public Type[] ComponentTypes;
            public Action<GameObject> ConfigureCallback;
        }
        
        public SystemTester(string systemName)
        {
            SystemName = systemName;
            Actors = new Dictionary<string, GameObject>();
        }
        
        /// <summary>
        /// Add an actor (GameObject with components) to the system.
        /// </summary>
        public SystemTester AddActor(string name, params Type[] componentTypes)
        {
            actorDefinitions.Add(new ActorDefinition
            {
                Name = name,
                ComponentTypes = componentTypes
            });
            return this;
        }
        
        /// <summary>
        /// Add an actor with configuration callback.
        /// </summary>
        public SystemTester AddActor(string name, Action<GameObject> configure, params Type[] componentTypes)
        {
            actorDefinitions.Add(new ActorDefinition
            {
                Name = name,
                ComponentTypes = componentTypes,
                ConfigureCallback = configure
            });
            return this;
        }
        
        /// <summary>
        /// Configure system setup callback.
        /// </summary>
        public SystemTester WithSetup(Action<SystemTester> callback)
        {
            setupCallback = callback;
            return this;
        }
        
        /// <summary>
        /// Configure system teardown callback.
        /// </summary>
        public SystemTester WithTeardown(Action<SystemTester> callback)
        {
            teardownCallback = callback;
            return this;
        }
        
        /// <summary>
        /// Setup the system and create all actors.
        /// </summary>
        public void Setup()
        {
            systemRoot = new GameObject($"SystemTest_{SystemName}");
            
            foreach (var actorDef in actorDefinitions)
            {
                var actor = new GameObject(actorDef.Name);
                actor.transform.SetParent(systemRoot.transform);
                
                foreach (var componentType in actorDef.ComponentTypes)
                {
                    actor.AddComponent(componentType);
                }
                
                actorDef.ConfigureCallback?.Invoke(actor);
                Actors[actorDef.Name] = actor;
            }
            
            setupCallback?.Invoke(this);
            
            Debug.Log($"[SystemTester] Setup complete for {SystemName} with {Actors.Count} actors");
        }
        
        /// <summary>
        /// Teardown and cleanup the system.
        /// </summary>
        public void Teardown()
        {
            teardownCallback?.Invoke(this);
            
            if (systemRoot != null)
            {
                UnityEngine.Object.DestroyImmediate(systemRoot);
            }
            
            Actors.Clear();
            Debug.Log($"[SystemTester] Teardown complete for {SystemName}");
        }
        
        /// <summary>
        /// Get an actor by name.
        /// </summary>
        public GameObject GetActor(string name)
        {
            if (Actors.TryGetValue(name, out var actor))
            {
                return actor;
            }
            
            Debug.LogWarning($"[SystemTester] Actor '{name}' not found");
            return null;
        }
        
        /// <summary>
        /// Get a component from an actor.
        /// </summary>
        public T GetComponent<T>(string actorName) where T : Component
        {
            var actor = GetActor(actorName);
            if (actor != null)
            {
                return actor.GetComponent<T>();
            }
            return null;
        }
        
        /// <summary>
        /// Wait for a condition across the entire system.
        /// </summary>
        public IEnumerator WaitForSystemState(Func<SystemTester, bool> statePredicate, float timeout = 5f)
        {
            float elapsed = 0f;
            
            while (!statePredicate(this) && elapsed < timeout)
            {
                yield return null;
                elapsed += Time.deltaTime;
            }
            
            if (!statePredicate(this))
            {
                Assert.Fail($"System did not reach expected state within {timeout} seconds");
            }
        }
        
        /// <summary>
        /// Simulate an interaction between two actors.
        /// </summary>
        public void SimulateInteraction(string actor1, string actor2, Action<GameObject, GameObject> interactionFunc)
        {
            var a1 = GetActor(actor1);
            var a2 = GetActor(actor2);
            
            if (a1 == null || a2 == null)
            {
                Assert.Fail($"Cannot simulate interaction: actors not found");
                return;
            }
            
            interactionFunc(a1, a2);
            Debug.Log($"[SystemTester] Simulated interaction between {actor1} and {actor2}");
        }
        
        /// <summary>
        /// Assert that the system is in a valid state.
        /// </summary>
        public void AssertSystemValid(Func<SystemTester, bool> validationFunc, string message = "System is not valid")
        {
            Assert.IsTrue(validationFunc(this), message);
        }
        
        /// <summary>
        /// Assert that an actor exists and is active.
        /// </summary>
        public void AssertActorActive(string actorName)
        {
            var actor = GetActor(actorName);
            Assert.IsNotNull(actor, $"Actor '{actorName}' should exist");
            Assert.IsTrue(actor.activeSelf, $"Actor '{actorName}' should be active");
        }
        
        /// <summary>
        /// Assert that an actor has a specific component.
        /// </summary>
        public void AssertActorHasComponent<T>(string actorName) where T : Component
        {
            var actor = GetActor(actorName);
            Assert.IsNotNull(actor, $"Actor '{actorName}' should exist");
            var component = actor.GetComponent<T>();
            Assert.IsNotNull(component, $"Actor '{actorName}' should have component {typeof(T).Name}");
        }
    }
}
#endif
'''
    
    def generate(self, output_dir: str) -> dict:
        """Generate all integration test systems"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        files = {
            'SceneTestHarness.cs': self.generate_scene_test_harness(),
            'ComponentTester.cs': self.generate_component_tester(),
            'SystemTester.cs': self.generate_system_tester()
        }
        
        for filename, content in files.items():
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
        
        return files
