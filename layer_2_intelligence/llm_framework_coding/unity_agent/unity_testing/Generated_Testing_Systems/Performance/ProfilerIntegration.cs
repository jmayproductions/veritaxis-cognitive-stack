using System;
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
            Debug.Log($"[ProfilerIntegration] Memory Statistics:
" +
                      $"  Mono Used: {Profiler.GetMonoUsedSizeLong() / 1024f / 1024f:F2}MB
" +
                      $"  Total Allocated: {Profiler.GetTotalAllocatedMemoryLong() / 1024f / 1024f:F2}MB
" +
                      $"  Total Reserved: {Profiler.GetTotalReservedMemoryLong() / 1024f / 1024f:F2}MB
" +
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
