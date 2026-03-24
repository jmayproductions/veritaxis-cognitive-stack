using System;
using System.Collections;
using System.Collections.Generic;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

#if UNITY_EDITOR
namespace UnityTesting.Performance
{
    /// <summary>
    /// Framework for stress testing and load testing Unity systems.
    /// Provides utilities for testing system behavior under extreme conditions.
    /// Usage:
    ///   var stressTest = new StressTest("SpawnSystem");
    ///   yield return stressTest.StressTest(() => SpawnEnemy(), 1000, 10f);
    ///   stressTest.AssertStable();
    /// </summary>
    public class StressTest
    {
        public string Name { get; private set; }
        public List<StressMetrics> Results { get; private set; }
        
        private float minFrameRate = float.MaxValue;
        private float maxFrameRate = 0f;
        private int totalFrames = 0;
        private float totalTime = 0f;
        private bool stabilityFailure = false;
        
        public StressTest(string name)
        {
            Name = name;
            Results = new List<StressMetrics>();
        }
        
        /// <summary>
        /// Perform stress test by repeatedly executing an operation.
        /// </summary>
        public IEnumerator StressTestOperation(
            Action operation,
            int operationCount,
            float duration = 10f,
            float targetFrameRate = 30f)
        {
            Debug.Log($"[StressTest] Starting stress test: {Name}");
            Debug.Log($"  Operations: {operationCount}");
            Debug.Log($"  Duration: {duration}s");
            Debug.Log($"  Target FPS: {targetFrameRate}");
            
            stabilityFailure = false;
            float startTime = Time.realtimeSinceStartup;
            float lastFrameTime = startTime;
            int operationsCompleted = 0;
            
            // Execute operations
            int operationsPerFrame = Mathf.Max(1, operationCount / (int)(duration * targetFrameRate));
            
            while (operationsCompleted < operationCount && Time.realtimeSinceStartup - startTime < duration)
            {
                // Execute batch of operations
                for (int i = 0; i < operationsPerFrame && operationsCompleted < operationCount; i++)
                {
                    try
                    {
                        operation();
                        operationsCompleted++;
                    }
                    catch (Exception ex)
                    {
                        Debug.LogError($"[StressTest] Operation failed: {ex.Message}");
                        stabilityFailure = true;
                    }
                }
                
                // Measure frame rate
                float currentTime = Time.realtimeSinceStartup;
                float frameDelta = currentTime - lastFrameTime;
                float currentFPS = 1f / frameDelta;
                
                minFrameRate = Mathf.Min(minFrameRate, currentFPS);
                maxFrameRate = Mathf.Max(maxFrameRate, currentFPS);
                totalFrames++;
                
                lastFrameTime = currentTime;
                yield return null;
            }
            
            totalTime = Time.realtimeSinceStartup - startTime;
            
            var metrics = new StressMetrics
            {
                Name = Name,
                OperationsCompleted = operationsCompleted,
                TotalOperations = operationCount,
                Duration = totalTime,
                MinFrameRate = minFrameRate,
                MaxFrameRate = maxFrameRate,
                AverageFrameRate = totalFrames / totalTime,
                StabilityFailure = stabilityFailure
            };
            
            Results.Add(metrics);
            
            Debug.Log($"[StressTest] {Name} Complete:
" +
                      $"  Operations: {operationsCompleted}/{operationCount}
" +
                      $"  Duration: {totalTime:F2}s
" +
                      $"  FPS Min/Avg/Max: {minFrameRate:F1}/{metrics.AverageFrameRate:F1}/{maxFrameRate:F1}
" +
                      $"  Stable: {!stabilityFailure}");
        }
        
        /// <summary>
        /// Perform memory stress test.
        /// </summary>
        public IEnumerator StressTestMemory(
            Func<object> allocationFunc,
            int allocationCount,
            float duration = 10f)
        {
            Debug.Log($"[StressTest] Starting memory stress test: {Name}");
            
            long startMemory = GC.GetTotalMemory(false);
            List<object> allocations = new List<object>(allocationCount);
            
            float startTime = Time.realtimeSinceStartup;
            int allocationsCompleted = 0;
            
            while (allocationsCompleted < allocationCount && Time.realtimeSinceStartup - startTime < duration)
            {
                try
                {
                    object allocation = allocationFunc();
                    allocations.Add(allocation);
                    allocationsCompleted++;
                }
                catch (OutOfMemoryException)
                {
                    Debug.LogError("[StressTest] Out of memory!");
                    stabilityFailure = true;
                    break;
                }
                
                if (allocationsCompleted % 100 == 0)
                {
                    yield return null;
                }
            }
            
            long endMemory = GC.GetTotalMemory(false);
            float totalTime = Time.realtimeSinceStartup - startTime;
            
            Debug.Log($"[StressTest] Memory stress test complete:
" +
                      $"  Allocations: {allocationsCompleted}/{allocationCount}
" +
                      $"  Memory increase: {(endMemory - startMemory) / 1024f / 1024f:F2}MB
" +
                      $"  Duration: {totalTime:F2}s");
            
            // Cleanup
            allocations.Clear();
            yield return Resources.UnloadUnusedAssets();
            GC.Collect();
        }
        
        /// <summary>
        /// Perform concurrent operation stress test.
        /// </summary>
        public IEnumerator StressTestConcurrency(
            Action operation,
            int concurrentOperations,
            float duration = 10f)
        {
            Debug.Log($"[StressTest] Starting concurrency stress test: {Name}");
            Debug.Log($"  Concurrent operations: {concurrentOperations}");
            
            float startTime = Time.realtimeSinceStartup;
            
            while (Time.realtimeSinceStartup - startTime < duration)
            {
                // Execute all concurrent operations in one frame
                for (int i = 0; i < concurrentOperations; i++)
                {
                    try
                    {
                        operation();
                    }
                    catch (Exception ex)
                    {
                        Debug.LogError($"[StressTest] Concurrent operation failed: {ex.Message}");
                        stabilityFailure = true;
                    }
                }
                
                yield return null;
            }
            
            Debug.Log($"[StressTest] Concurrency stress test complete");
        }
        
        /// <summary>
        /// Assert that the stress test remained stable.
        /// </summary>
        public void AssertStable(float? minAllowedFPS = null)
        {
            if (Results.Count == 0)
            {
                Assert.Fail($"No stress test results for {Name}");
                return;
            }
            
            var latest = Results[Results.Count - 1];
            
            Assert.IsFalse(latest.StabilityFailure, "Stress test encountered stability failures");
            
            if (minAllowedFPS.HasValue)
            {
                Assert.That(latest.MinFrameRate, Is.GreaterThanOrEqualTo(minAllowedFPS.Value),
                    $"Minimum frame rate {latest.MinFrameRate:F1} fell below required {minAllowedFPS.Value}");
            }
        }
        
        /// <summary>
        /// Assert completion rate meets requirements.
        /// </summary>
        public void AssertCompletionRate(float minCompletionPercent = 100f)
        {
            if (Results.Count == 0)
            {
                Assert.Fail($"No stress test results for {Name}");
                return;
            }
            
            var latest = Results[Results.Count - 1];
            float completionPercent = (float)latest.OperationsCompleted / latest.TotalOperations * 100f;
            
            Assert.That(completionPercent, Is.GreaterThanOrEqualTo(minCompletionPercent),
                $"Completion rate {completionPercent:F1}% below required {minCompletionPercent}%");
        }
    }
    
    /// <summary>
    /// Stress test metrics data structure.
    /// </summary>
    public class StressMetrics
    {
        public string Name;
        public int OperationsCompleted;
        public int TotalOperations;
        public float Duration;
        public float MinFrameRate;
        public float MaxFrameRate;
        public float AverageFrameRate;
        public bool StabilityFailure;
        
        public float CompletionPercent => (float)OperationsCompleted / TotalOperations * 100f;
    }
}
#endif
