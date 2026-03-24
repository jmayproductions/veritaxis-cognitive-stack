"""
Performance Test Generator
Generates performance testing and profiling framework for Unity
"""

class PerformanceTestGenerator:
    """Generates comprehensive performance testing infrastructure for Unity projects"""
    
    def __init__(self):
        self.namespace = "UnityTesting.Performance"
    
    def generate_performance_benchmark(self) -> str:
        """
        Generates performance benchmarking framework with metrics collection
        """
        return '''using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using Debug = UnityEngine.Debug;

#if UNITY_EDITOR
namespace UnityTesting.Performance
{
    /// <summary>
    /// Framework for benchmarking performance and collecting metrics.
    /// Provides utilities for measuring execution time, memory, and frame rate.
    /// Usage:
    ///   var benchmark = new PerformanceBenchmark("MyOperation");
    ///   benchmark.Measure(() => MyExpensiveOperation());
    ///   benchmark.AssertPerformance(maxMs: 16.0f);
    /// </summary>
    public class PerformanceBenchmark
    {
        public string Name { get; private set; }
        public List<PerformanceMetrics> Measurements { get; private set; }
        
        private Stopwatch stopwatch;
        private long startMemory;
        private int startFrameCount;
        
        public PerformanceBenchmark(string name)
        {
            Name = name;
            Measurements = new List<PerformanceMetrics>();
            stopwatch = new Stopwatch();
        }
        
        /// <summary>
        /// Measure a synchronous operation.
        /// </summary>
        public PerformanceMetrics Measure(Action operation, int iterations = 1)
        {
            if (operation == null)
            {
                throw new ArgumentNullException(nameof(operation));
            }
            
            // Warm up
            operation();
            GC.Collect();
            GC.WaitForPendingFinalizers();
            
            startMemory = GC.GetTotalMemory(false);
            startFrameCount = Time.frameCount;
            
            stopwatch.Restart();
            
            for (int i = 0; i < iterations; i++)
            {
                operation();
            }
            
            stopwatch.Stop();
            
            long endMemory = GC.GetTotalMemory(false);
            int endFrameCount = Time.frameCount;
            
            var metrics = new PerformanceMetrics
            {
                Name = Name,
                ExecutionTimeMs = stopwatch.Elapsed.TotalMilliseconds / iterations,
                MemoryAllocatedBytes = Math.Max(0, endMemory - startMemory),
                FrameCount = endFrameCount - startFrameCount,
                Iterations = iterations
            };
            
            Measurements.Add(metrics);
            
            Debug.Log($"[PerformanceBenchmark] {Name}:\n" +
                      $"  Time: {metrics.ExecutionTimeMs:F3}ms\n" +
                      $"  Memory: {metrics.MemoryAllocatedKB:F2}KB\n" +
                      $"  Frames: {metrics.FrameCount}");
            
            return metrics;
        }
        
        /// <summary>
        /// Measure an async operation (coroutine).
        /// </summary>
        public IEnumerator MeasureAsync(Func<IEnumerator> operation, Action<PerformanceMetrics> onComplete = null)
        {
            if (operation == null)
            {
                throw new ArgumentNullException(nameof(operation));
            }
            
            GC.Collect();
            GC.WaitForPendingFinalizers();
            yield return null;
            
            startMemory = GC.GetTotalMemory(false);
            startFrameCount = Time.frameCount;
            float startTime = Time.realtimeSinceStartup;
            
            yield return operation();
            
            float endTime = Time.realtimeSinceStartup;
            long endMemory = GC.GetTotalMemory(false);
            int endFrameCount = Time.frameCount;
            
            var metrics = new PerformanceMetrics
            {
                Name = Name,
                ExecutionTimeMs = (endTime - startTime) * 1000f,
                MemoryAllocatedBytes = Math.Max(0, endMemory - startMemory),
                FrameCount = endFrameCount - startFrameCount,
                Iterations = 1
            };
            
            Measurements.Add(metrics);
            
            Debug.Log($"[PerformanceBenchmark] {Name} (Async):\n" +
                      $"  Time: {metrics.ExecutionTimeMs:F3}ms\n" +
                      $"  Memory: {metrics.MemoryAllocatedKB:F2}KB\n" +
                      $"  Frames: {metrics.FrameCount}");
            
            onComplete?.Invoke(metrics);
        }
        
        /// <summary>
        /// Assert that performance meets requirements.
        /// </summary>
        public void AssertPerformance(float? maxMs = null, long? maxMemoryKB = null, int? maxFrames = null)
        {
            if (Measurements.Count == 0)
            {
                Assert.Fail($"No measurements recorded for {Name}");
                return;
            }
            
            var latest = Measurements[Measurements.Count - 1];
            
            if (maxMs.HasValue)
            {
                Assert.That(latest.ExecutionTimeMs, Is.LessThan(maxMs.Value),
                    $"Execution time {latest.ExecutionTimeMs:F3}ms exceeds maximum {maxMs.Value}ms");
            }
            
            if (maxMemoryKB.HasValue)
            {
                Assert.That(latest.MemoryAllocatedKB, Is.LessThan(maxMemoryKB.Value),
                    $"Memory allocation {latest.MemoryAllocatedKB:F2}KB exceeds maximum {maxMemoryKB.Value}KB");
            }
            
            if (maxFrames.HasValue)
            {
                Assert.That(latest.FrameCount, Is.LessThanOrEqualTo(maxFrames.Value),
                    $"Frame count {latest.FrameCount} exceeds maximum {maxFrames.Value}");
            }
        }
        
        /// <summary>
        /// Get average metrics across all measurements.
        /// </summary>
        public PerformanceMetrics GetAverage()
        {
            if (Measurements.Count == 0)
            {
                return new PerformanceMetrics { Name = Name };
            }
            
            double totalTime = 0;
            long totalMemory = 0;
            int totalFrames = 0;
            
            foreach (var m in Measurements)
            {
                totalTime += m.ExecutionTimeMs;
                totalMemory += m.MemoryAllocatedBytes;
                totalFrames += m.FrameCount;
            }
            
            int count = Measurements.Count;
            return new PerformanceMetrics
            {
                Name = $"{Name} (Average)",
                ExecutionTimeMs = totalTime / count,
                MemoryAllocatedBytes = totalMemory / count,
                FrameCount = totalFrames / count,
                Iterations = count
            };
        }
        
        /// <summary>
        /// Compare with a baseline benchmark.
        /// </summary>
        public void CompareToBaseline(PerformanceMetrics baseline, float tolerancePercent = 10f)
        {
            if (Measurements.Count == 0)
            {
                Assert.Fail($"No measurements recorded for {Name}");
                return;
            }
            
            var latest = Measurements[Measurements.Count - 1];
            float timeIncrease = ((float)latest.ExecutionTimeMs / (float)baseline.ExecutionTimeMs - 1f) * 100f;
            
            Assert.That(timeIncrease, Is.LessThan(tolerancePercent),
                $"Performance regression: {timeIncrease:F1}% slower than baseline (tolerance: {tolerancePercent}%)");
        }
    }
    
    /// <summary>
    /// Performance metrics data structure.
    /// </summary>
    public class PerformanceMetrics
    {
        public string Name;
        public double ExecutionTimeMs;
        public long MemoryAllocatedBytes;
        public int FrameCount;
        public int Iterations;
        
        public float MemoryAllocatedKB => MemoryAllocatedBytes / 1024f;
        public float MemoryAllocatedMB => MemoryAllocatedKB / 1024f;
        
        public override string ToString()
        {
            return $"{Name}: {ExecutionTimeMs:F3}ms, {MemoryAllocatedKB:F2}KB, {FrameCount} frames";
        }
    }
}
#endif
'''
    
    def generate_stress_test(self) -> str:
        """
        Generates stress testing framework for load and stability testing
        """
        return '''using System;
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
            
            Debug.Log($"[StressTest] {Name} Complete:\n" +
                      $"  Operations: {operationsCompleted}/{operationCount}\n" +
                      $"  Duration: {totalTime:F2}s\n" +
                      $"  FPS Min/Avg/Max: {minFrameRate:F1}/{metrics.AverageFrameRate:F1}/{maxFrameRate:F1}\n" +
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
            
            Debug.Log($"[StressTest] Memory stress test complete:\n" +
                      $"  Allocations: {allocationsCompleted}/{allocationCount}\n" +
                      $"  Memory increase: {(endMemory - startMemory) / 1024f / 1024f:F2}MB\n" +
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
'''
    
    def generate_profiler_integration(self) -> str:
        """
        Generates Unity Profiler integration for automated profiling in tests
        """
        return '''using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Profiling;

#if UNITY_EDITOR
using UnityEditor;
using UnityEditor.Profiling;

namespace UnityTesting.Performance
{
    /// <summary>
    /// Integration with Unity Profiler for automated performance analysis.
    /// Provides utilities for capturing and analyzing profiler data in tests.
    /// Usage:
    ///   ProfilerIntegration.BeginSample("MyOperation");
    ///   MyExpensiveOperation();
    ///   ProfilerIntegration.EndSample();
    ///   var stats = ProfilerIntegration.GetStats("MyOperation");
    /// </summary>
    public static class ProfilerIntegration
    {
        private static Dictionary<string, List<ProfilerSample>> samples = new Dictionary<string, List<ProfilerSample>>();
        private static Stack<string> sampleStack = new Stack<string>();
        private static Dictionary<string, long> sampleStartTimes = new Dictionary<string, long>();
        
        /// <summary>
        /// Begin a profiler sample.
        /// </summary>
        public static void BeginSample(string sampleName)
        {
            Profiler.BeginSample(sampleName);
            sampleStack.Push(sampleName);
            sampleStartTimes[sampleName] = Profiler.GetMonoUsedSizeLong();
        }
        
        /// <summary>
        /// End the current profiler sample.
        /// </summary>
        public static void EndSample()
        {
            if (sampleStack.Count == 0)
            {
                Debug.LogWarning("[ProfilerIntegration] EndSample called without matching BeginSample");
                return;
            }
            
            string sampleName = sampleStack.Pop();
            long endMemory = Profiler.GetMonoUsedSizeLong();
            long startMemory = sampleStartTimes.ContainsKey(sampleName) ? sampleStartTimes[sampleName] : 0;
            
            var sample = new ProfilerSample
            {
                Name = sampleName,
                MemoryUsedBytes = endMemory - startMemory,
                Timestamp = Time.realtimeSinceStartup
            };
            
            if (!samples.ContainsKey(sampleName))
            {
                samples[sampleName] = new List<ProfilerSample>();
            }
            samples[sampleName].Add(sample);
            
            Profiler.EndSample();
        }
        
        /// <summary>
        /// Execute an operation with automatic profiling.
        /// </summary>
        public static void ProfileOperation(string sampleName, Action operation)
        {
            BeginSample(sampleName);
            try
            {
                operation();
            }
            finally
            {
                EndSample();
            }
        }
        
        /// <summary>
        /// Get profiler statistics for a sample.
        /// </summary>
        public static ProfilerStats GetStats(string sampleName)
        {
            if (!samples.ContainsKey(sampleName) || samples[sampleName].Count == 0)
            {
                return new ProfilerStats { Name = sampleName };
            }
            
            var sampleList = samples[sampleName];
            long totalMemory = 0;
            
            foreach (var sample in sampleList)
            {
                totalMemory += sample.MemoryUsedBytes;
            }
            
            return new ProfilerStats
            {
                Name = sampleName,
                SampleCount = sampleList.Count,
                AverageMemoryBytes = totalMemory / sampleList.Count,
                TotalMemoryBytes = totalMemory
            };
        }
        
        /// <summary>
        /// Clear all profiler samples.
        /// </summary>
        public static void ClearSamples()
        {
            samples.Clear();
            sampleStack.Clear();
            sampleStartTimes.Clear();
            Debug.Log("[ProfilerIntegration] All samples cleared");
        }
        
        /// <summary>
        /// Get current memory usage.
        /// </summary>
        public static long GetCurrentMemoryUsage()
        {
            return Profiler.GetMonoUsedSizeLong();
        }
        
        /// <summary>
        /// Get total allocated memory.
        /// </summary>
        public static long GetTotalAllocatedMemory()
        {
            return Profiler.GetTotalAllocatedMemoryLong();
        }
        
        /// <summary>
        /// Get total reserved memory.
        /// </summary>
        public static long GetTotalReservedMemory()
        {
            return Profiler.GetTotalReservedMemoryLong();
        }
        
        /// <summary>
        /// Check if profiler is enabled.
        /// </summary>
        public static bool IsProfilerEnabled()
        {
            return Profiler.enabled;
        }
        
        /// <summary>
        /// Enable deep profiling.
        /// Warning: This can significantly impact performance.
        /// </summary>
        public static void EnableDeepProfiling(bool enable)
        {
            Profiler.enableBinaryLog = enable;
            Debug.Log($"[ProfilerIntegration] Deep profiling {(enable ? "enabled" : "disabled")}");
        }
        
        /// <summary>
        /// Get profiler recorder for a specific statistic.
        /// </summary>
        public static ProfilerRecorder GetRecorder(string statName)
        {
            return ProfilerRecorder.StartNew(ProfilerCategory.Scripts, statName);
        }
        
        /// <summary>
        /// Log current memory statistics.
        /// </summary>
        public static void LogMemoryStats()
        {
            Debug.Log($"[ProfilerIntegration] Memory Statistics:\n" +
                      $"  Mono Used: {Profiler.GetMonoUsedSizeLong() / 1024f / 1024f:F2}MB\n" +
                      $"  Total Allocated: {Profiler.GetTotalAllocatedMemoryLong() / 1024f / 1024f:F2}MB\n" +
                      $"  Total Reserved: {Profiler.GetTotalReservedMemoryLong() / 1024f / 1024f:F2}MB\n" +
                      $"  GC Allocated: {GC.GetTotalMemory(false) / 1024f / 1024f:F2}MB");
        }
        
        /// <summary>
        /// Generate profiler report.
        /// </summary>
        public static string GenerateReport()
        {
            System.Text.StringBuilder report = new System.Text.StringBuilder();
            report.AppendLine("=== Profiler Report ===");
            report.AppendLine();
            
            foreach (var kvp in samples)
            {
                var stats = GetStats(kvp.Key);
                report.AppendLine($"Sample: {stats.Name}");
                report.AppendLine($"  Count: {stats.SampleCount}");
                report.AppendLine($"  Avg Memory: {stats.AverageMemoryKB:F2}KB");
                report.AppendLine($"  Total Memory: {stats.TotalMemoryKB:F2}KB");
                report.AppendLine();
            }
            
            return report.ToString();
        }
    }
    
    /// <summary>
    /// Profiler sample data structure.
    /// </summary>
    public class ProfilerSample
    {
        public string Name;
        public long MemoryUsedBytes;
        public float Timestamp;
    }
    
    /// <summary>
    /// Profiler statistics data structure.
    /// </summary>
    public class ProfilerStats
    {
        public string Name;
        public int SampleCount;
        public long AverageMemoryBytes;
        public long TotalMemoryBytes;
        
        public float AverageMemoryKB => AverageMemoryBytes / 1024f;
        public float TotalMemoryKB => TotalMemoryBytes / 1024f;
    }
}
#endif
'''
    
    def generate(self, output_dir: str) -> dict:
        """Generate all performance test systems"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        files = {
            'PerformanceBenchmark.cs': self.generate_performance_benchmark(),
            'StressTest.cs': self.generate_stress_test(),
            'ProfilerIntegration.cs': self.generate_profiler_integration()
        }
        
        for filename, content in files.items():
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
        
        return files
