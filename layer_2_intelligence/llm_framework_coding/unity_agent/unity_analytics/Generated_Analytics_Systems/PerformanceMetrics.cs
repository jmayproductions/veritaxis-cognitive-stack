using UnityEngine;
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine.Profiling;

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Tracks performance metrics: FPS, memory usage, load times
    /// Automatically monitors and reports performance issues
    /// Example: Tracks FPS drops, memory spikes, long load times
    /// </summary>
    public class PerformanceMetrics : MonoBehaviour
    {
        [Header("Configuration")]
        [SerializeField] private bool enableTracking = true;
        [SerializeField] private float trackingInterval = 10f; // seconds
        [SerializeField] private bool trackFPS = true;
        [SerializeField] private bool trackMemory = true;
        [SerializeField] private bool trackLoadTimes = true;

        [Header("FPS Thresholds")]
        [SerializeField] private int targetFPS = 60;
        [SerializeField] private int lowFPSThreshold = 30;
        [SerializeField] private int criticalFPSThreshold = 15;

        [Header("Memory Thresholds (MB)")]
        [SerializeField] private long warningMemoryMB = 1024;
        [SerializeField] private long criticalMemoryMB = 2048;

        private float fpsSum = 0f;
        private int fpsCount = 0;
        private float minFPS = float.MaxValue;
        private float maxFPS = 0f;

        private Dictionary<string, DateTime> loadTimeTrackers = new Dictionary<string, DateTime>();
        private List<float> fpsHistory = new List<float>();
        private const int FPS_HISTORY_SIZE = 300;

        private void Start()
        {
            if (enableTracking)
            {
                StartCoroutine(TrackPerformance());
            }
        }

        #region FPS Tracking

        private IEnumerator TrackPerformance()
        {
            while (enableTracking)
            {
                if (trackFPS)
                {
                    TrackFPS();
                }

                if (trackMemory)
                {
                    TrackMemory();
                }

                yield return new WaitForSeconds(trackingInterval);

                // Report aggregated metrics
                ReportPerformanceMetrics();
            }
        }

        private void TrackFPS()
        {
            float currentFPS = 1f / Time.unscaledDeltaTime;

            fpsSum += currentFPS;
            fpsCount++;
            minFPS = Mathf.Min(minFPS, currentFPS);
            maxFPS = Mathf.Max(maxFPS, currentFPS);

            // Keep FPS history
            fpsHistory.Add(currentFPS);
            if (fpsHistory.Count > FPS_HISTORY_SIZE)
            {
                fpsHistory.RemoveAt(0);
            }

            // Check for performance issues
            if (currentFPS < criticalFPSThreshold)
            {
                ReportPerformanceIssue("critical_fps", new Dictionary<string, object>
                {
                    { "fps", currentFPS },
                    { "threshold", criticalFPSThreshold }
                });
            }
            else if (currentFPS < lowFPSThreshold)
            {
                ReportPerformanceIssue("low_fps", new Dictionary<string, object>
                {
                    { "fps", currentFPS },
                    { "threshold", lowFPSThreshold }
                });
            }
        }

        /// <summary>
        /// Get current FPS
        /// </summary>
        public float GetCurrentFPS()
        {
            return 1f / Time.unscaledDeltaTime;
        }

        /// <summary>
        /// Get average FPS over tracking period
        /// </summary>
        public float GetAverageFPS()
        {
            return fpsCount > 0 ? fpsSum / fpsCount : 0f;
        }

        /// <summary>
        /// Get FPS statistics
        /// </summary>
        public FPSStatistics GetFPSStatistics()
        {
            return new FPSStatistics
            {
                currentFPS = GetCurrentFPS(),
                averageFPS = GetAverageFPS(),
                minFPS = minFPS != float.MaxValue ? minFPS : 0f,
                maxFPS = maxFPS,
                fpsStability = CalculateFPSStability()
            };
        }

        private float CalculateFPSStability()
        {
            if (fpsHistory.Count < 2) return 1f;

            float mean = 0f;
            foreach (var fps in fpsHistory)
            {
                mean += fps;
            }
            mean /= fpsHistory.Count;

            float variance = 0f;
            foreach (var fps in fpsHistory)
            {
                variance += Mathf.Pow(fps - mean, 2);
            }
            variance /= fpsHistory.Count;

            float stdDev = Mathf.Sqrt(variance);
            
            // Return stability score (0-1, higher is more stable)
            return Mathf.Clamp01(1f - (stdDev / mean));
        }

        #endregion

        #region Memory Tracking

        private void TrackMemory()
        {
            long totalMemory = Profiler.GetTotalReservedMemoryLong();
            long usedMemory = Profiler.GetTotalAllocatedMemoryLong();
            long monoMemory = Profiler.GetMonoUsedSizeLong();

            long totalMB = totalMemory / (1024 * 1024);
            long usedMB = usedMemory / (1024 * 1024);
            long monoMB = monoMemory / (1024 * 1024);

            // Check for memory warnings
            if (usedMB > criticalMemoryMB)
            {
                ReportPerformanceIssue("critical_memory", new Dictionary<string, object>
                {
                    { "used_mb", usedMB },
                    { "total_mb", totalMB },
                    { "threshold", criticalMemoryMB }
                });
            }
            else if (usedMB > warningMemoryMB)
            {
                ReportPerformanceIssue("high_memory", new Dictionary<string, object>
                {
                    { "used_mb", usedMB },
                    { "total_mb", totalMB },
                    { "threshold", warningMemoryMB }
                });
            }
        }

        /// <summary>
        /// Get memory statistics
        /// </summary>
        public MemoryStatistics GetMemoryStatistics()
        {
            return new MemoryStatistics
            {
                totalReservedMB = Profiler.GetTotalReservedMemoryLong() / (1024 * 1024),
                totalAllocatedMB = Profiler.GetTotalAllocatedMemoryLong() / (1024 * 1024),
                monoUsedMB = Profiler.GetMonoUsedSizeLong() / (1024 * 1024),
                monoHeapMB = Profiler.GetMonoHeapSizeLong() / (1024 * 1024)
            };
        }

        #endregion

        #region Load Time Tracking

        /// <summary>
        /// Start tracking load time for an operation
        /// </summary>
        public void StartLoadTimeTracking(string operationName)
        {
            if (!trackLoadTimes) return;
            
            loadTimeTrackers[operationName] = DateTime.UtcNow;
        }

        /// <summary>
        /// End tracking and report load time
        /// </summary>
        public float EndLoadTimeTracking(string operationName)
        {
            if (!trackLoadTimes || !loadTimeTrackers.ContainsKey(operationName))
                return 0f;

            var duration = (float)(DateTime.UtcNow - loadTimeTrackers[operationName]).TotalSeconds;
            loadTimeTrackers.Remove(operationName);

            // Report load time
            AnalyticsManager.Instance?.TrackEvent("load_time", new Dictionary<string, object>
            {
                { "operation", operationName },
                { "duration_seconds", duration }
            });

            return duration;
        }

        /// <summary>
        /// Track scene load time
        /// </summary>
        public void TrackSceneLoadTime(string sceneName, float loadTime)
        {
            if (!trackLoadTimes) return;

            AnalyticsManager.Instance?.TrackEvent("scene_load_time", new Dictionary<string, object>
            {
                { "scene_name", sceneName },
                { "load_time", loadTime }
            });

            // Check for slow loads
            if (loadTime > 10f)
            {
                ReportPerformanceIssue("slow_scene_load", new Dictionary<string, object>
                {
                    { "scene_name", sceneName },
                    { "load_time", loadTime }
                });
            }
        }

        /// <summary>
        /// Track asset load time
        /// </summary>
        public void TrackAssetLoadTime(string assetName, string assetType, float loadTime)
        {
            if (!trackLoadTimes) return;

            AnalyticsManager.Instance?.TrackEvent("asset_load_time", new Dictionary<string, object>
            {
                { "asset_name", assetName },
                { "asset_type", assetType },
                { "load_time", loadTime }
            });
        }

        #endregion

        #region Device Information

        /// <summary>
        /// Get device performance profile
        /// </summary>
        public DeviceProfile GetDeviceProfile()
        {
            return new DeviceProfile
            {
                deviceModel = SystemInfo.deviceModel,
                deviceType = SystemInfo.deviceType.ToString(),
                operatingSystem = SystemInfo.operatingSystem,
                processorType = SystemInfo.processorType,
                processorCount = SystemInfo.processorCount,
                systemMemoryMB = SystemInfo.systemMemorySize,
                graphicsDeviceName = SystemInfo.graphicsDeviceName,
                graphicsMemoryMB = SystemInfo.graphicsMemorySize,
                graphicsDeviceType = SystemInfo.graphicsDeviceType.ToString(),
                maxTextureSize = SystemInfo.maxTextureSize,
                supportsComputeShaders = SystemInfo.supportsComputeShaders
            };
        }

        /// <summary>
        /// Report device profile once per session
        /// </summary>
        public void ReportDeviceProfile()
        {
            var profile = GetDeviceProfile();

            AnalyticsManager.Instance?.TrackEvent("device_profile", new Dictionary<string, object>
            {
                { "device_model", profile.deviceModel },
                { "device_type", profile.deviceType },
                { "os", profile.operatingSystem },
                { "processor", profile.processorType },
                { "processor_count", profile.processorCount },
                { "memory_mb", profile.systemMemoryMB },
                { "gpu", profile.graphicsDeviceName },
                { "gpu_memory_mb", profile.graphicsMemoryMB }
            });
        }

        #endregion

        #region Reporting

        private void ReportPerformanceMetrics()
        {
            var fpsStats = GetFPSStatistics();
            var memStats = GetMemoryStatistics();

            AnalyticsManager.Instance?.TrackEvent("performance_metrics", new Dictionary<string, object>
            {
                { "avg_fps", fpsStats.averageFPS },
                { "min_fps", fpsStats.minFPS },
                { "max_fps", fpsStats.maxFPS },
                { "fps_stability", fpsStats.fpsStability },
                { "memory_used_mb", memStats.totalAllocatedMB },
                { "memory_total_mb", memStats.totalReservedMB },
                { "mono_memory_mb", memStats.monoUsedMB }
            });

            // Reset FPS counters
            fpsSum = 0f;
            fpsCount = 0;
            minFPS = float.MaxValue;
            maxFPS = 0f;
        }

        private void ReportPerformanceIssue(string issueType, Dictionary<string, object> details)
        {
            Debug.LogWarning($"[PerformanceMetrics] Performance issue detected: {issueType}");

            details["issue_type"] = issueType;
            details["scene"] = UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;

            AnalyticsManager.Instance?.TrackEvent("performance_issue", details);
        }

        #endregion

        #region Data Classes

        public class FPSStatistics
        {
            public float currentFPS;
            public float averageFPS;
            public float minFPS;
            public float maxFPS;
            public float fpsStability; // 0-1, higher is more stable

            public override string ToString()
            {
                return $"FPS: {currentFPS:F0} (Avg: {averageFPS:F0}, Min: {minFPS:F0}, Max: {maxFPS:F0}, Stability: {fpsStability:F2})";
            }
        }

        public class MemoryStatistics
        {
            public long totalReservedMB;
            public long totalAllocatedMB;
            public long monoUsedMB;
            public long monoHeapMB;

            public override string ToString()
            {
                return $"Memory: {totalAllocatedMB}MB / {totalReservedMB}MB (Mono: {monoUsedMB}MB / {monoHeapMB}MB)";
            }
        }

        public class DeviceProfile
        {
            public string deviceModel;
            public string deviceType;
            public string operatingSystem;
            public string processorType;
            public int processorCount;
            public int systemMemoryMB;
            public string graphicsDeviceName;
            public int graphicsMemoryMB;
            public string graphicsDeviceType;
            public int maxTextureSize;
            public bool supportsComputeShaders;
        }

        #endregion
    }
}