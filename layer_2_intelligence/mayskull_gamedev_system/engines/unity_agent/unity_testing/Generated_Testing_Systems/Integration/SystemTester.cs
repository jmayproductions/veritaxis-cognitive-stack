using System;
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
