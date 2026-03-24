"""
Metrics System Generator
Generates metrics collection and performance tracking systems.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class MetricsSystemGenerator:
    """Generates metrics collection systems."""
    
    def __init__(self):
        self.systems = {
            'MetricsCollector': self.generate_metrics_collector,
            'PerformanceMetrics': self.generate_performance_metrics,
            'RevenueTracker': self.generate_revenue_tracker
        }
    
    def generate_all(self, output_dir: Path) -> list:
        """Generate all metrics systems."""
        generated = []
        for name, generator_func in self.systems.items():
            content = generator_func()
            file_path = output_dir / f"{name}.cs"
            file_path.write_text(content, encoding='utf-8')
            generated.append(file_path)
        return generated
    
    def generate_metrics_collector(self) -> str:
        """Generate gameplay metrics collector."""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
using System.Linq;

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Collects and aggregates gameplay metrics and KPIs
    /// Tracks: Custom metrics, KPIs, aggregations, statistical data
    /// Example: RecordMetric("damage_dealt", 150.5f);
    /// </summary>
    public class MetricsCollector : MonoBehaviour
    {
        [Header("Configuration")]
        [SerializeField] private bool enableMetrics = true;
        [SerializeField] private bool autoReportMetrics = true;
        [SerializeField] private float reportInterval = 300f; // 5 minutes

        [Header("Aggregation")]
        [SerializeField] private bool calculateStatistics = true;
        [SerializeField] private int maxMetricHistory = 1000;

        private Dictionary<string, MetricData> metrics = new Dictionary<string, MetricData>();
        private float nextReportTime;

        private void Start()
        {
            nextReportTime = Time.time + reportInterval;
        }

        private void Update()
        {
            if (autoReportMetrics && Time.time >= nextReportTime)
            {
                ReportAllMetrics();
                nextReportTime = Time.time + reportInterval;
            }
        }

        #region Metric Recording

        /// <summary>
        /// Record a numeric metric value
        /// </summary>
        public void RecordMetric(string metricName, float value, Dictionary<string, object> tags = null)
        {
            if (!enableMetrics) return;

            if (!metrics.ContainsKey(metricName))
            {
                metrics[metricName] = new MetricData { metricName = metricName };
            }

            var metric = metrics[metricName];
            metric.RecordValue(value);

            // Track as event
            var eventParams = new Dictionary<string, object>
            {
                { "metric_name", metricName },
                { "value", value }
            };

            if (tags != null)
            {
                foreach (var tag in tags)
                {
                    eventParams[tag.Key] = tag.Value;
                }
            }

            AnalyticsManager.Instance?.TrackEvent("metric_recorded", eventParams);
        }

        /// <summary>
        /// Increment a counter metric
        /// </summary>
        public void IncrementCounter(string counterName, int amount = 1)
        {
            RecordMetric(counterName, amount);
        }

        /// <summary>
        /// Record a timing metric in seconds
        /// </summary>
        public void RecordTiming(string timingName, float seconds, Dictionary<string, object> tags = null)
        {
            RecordMetric($"{timingName}_time", seconds, tags);
        }

        #endregion

        #region Gameplay Metrics

        /// <summary>
        /// Track player damage dealt
        /// </summary>
        public void RecordDamageDealt(float damage, string weaponType = "", string enemyType = "")
        {
            var tags = new Dictionary<string, object>();
            if (!string.IsNullOrEmpty(weaponType)) tags["weapon_type"] = weaponType;
            if (!string.IsNullOrEmpty(enemyType)) tags["enemy_type"] = enemyType;

            RecordMetric("damage_dealt", damage, tags);
        }

        /// <summary>
        /// Track player damage taken
        /// </summary>
        public void RecordDamageTaken(float damage, string damageSource = "")
        {
            var tags = new Dictionary<string, object>();
            if (!string.IsNullOrEmpty(damageSource)) tags["source"] = damageSource;

            RecordMetric("damage_taken", damage, tags);
        }

        /// <summary>
        /// Track resource collection
        /// </summary>
        public void RecordResourceCollected(string resourceType, int amount)
        {
            RecordMetric($"resource_{resourceType}_collected", amount);
        }

        /// <summary>
        /// Track resource spent
        /// </summary>
        public void RecordResourceSpent(string resourceType, int amount, string reason = "")
        {
            var tags = new Dictionary<string, object>();
            if (!string.IsNullOrEmpty(reason)) tags["reason"] = reason;

            RecordMetric($"resource_{resourceType}_spent", amount, tags);
        }

        /// <summary>
        /// Track distance traveled
        /// </summary>
        public void RecordDistanceTraveled(float distance, string movementType = "walk")
        {
            RecordMetric($"distance_{movementType}", distance);
        }

        /// <summary>
        /// Track jumps
        /// </summary>
        public void RecordJump()
        {
            IncrementCounter("jumps");
        }

        /// <summary>
        /// Track ability usage
        /// </summary>
        public void RecordAbilityUsed(string abilityName)
        {
            IncrementCounter($"ability_{abilityName}_used");
        }

        #endregion

        #region KPIs (Key Performance Indicators)

        /// <summary>
        /// Calculate session playtime KPI
        /// </summary>
        public void RecordSessionPlaytime(float minutes)
        {
            RecordMetric("session_playtime", minutes);
        }

        /// <summary>
        /// Calculate retention metrics
        /// </summary>
        public void RecordDaysSinceInstall(int days)
        {
            RecordMetric("days_since_install", days);
        }

        /// <summary>
        /// Track engagement score (custom calculation)
        /// </summary>
        public void RecordEngagementScore(float score)
        {
            RecordMetric("engagement_score", score);
        }

        /// <summary>
        /// Track completion rate for levels/missions
        /// </summary>
        public void RecordCompletionRate(string context, float rate)
        {
            RecordMetric($"{context}_completion_rate", rate);
        }

        /// <summary>
        /// Track conversion rate (e.g., tutorial to gameplay)
        /// </summary>
        public void RecordConversionRate(string funnelName, float rate)
        {
            RecordMetric($"{funnelName}_conversion", rate);
        }

        #endregion

        #region Aggregation and Statistics

        /// <summary>
        /// Get metric statistics
        /// </summary>
        public MetricStatistics GetStatistics(string metricName)
        {
            if (!metrics.ContainsKey(metricName))
                return null;

            var metric = metrics[metricName];
            return metric.CalculateStatistics();
        }

        /// <summary>
        /// Get all metrics as dictionary
        /// </summary>
        public Dictionary<string, MetricStatistics> GetAllStatistics()
        {
            var stats = new Dictionary<string, MetricStatistics>();

            foreach (var kvp in metrics)
            {
                stats[kvp.Key] = kvp.Value.CalculateStatistics();
            }

            return stats;
        }

        #endregion

        #region Reporting

        /// <summary>
        /// Report all metrics to analytics
        /// </summary>
        public void ReportAllMetrics()
        {
            if (!enableMetrics) return;

            Debug.Log($"[MetricsCollector] Reporting {metrics.Count} metrics");

            foreach (var kvp in metrics)
            {
                var stats = kvp.Value.CalculateStatistics();

                var eventParams = new Dictionary<string, object>
                {
                    { "metric_name", kvp.Key },
                    { "count", stats.count },
                    { "sum", stats.sum },
                    { "mean", stats.mean },
                    { "min", stats.min },
                    { "max", stats.max },
                    { "stddev", stats.standardDeviation }
                };

                AnalyticsManager.Instance?.TrackEvent("metric_summary", eventParams);
            }
        }

        /// <summary>
        /// Report a specific metric
        /// </summary>
        public void ReportMetric(string metricName)
        {
            if (!metrics.ContainsKey(metricName)) return;

            var stats = metrics[metricName].CalculateStatistics();

            var eventParams = new Dictionary<string, object>
            {
                { "metric_name", metricName },
                { "count", stats.count },
                { "sum", stats.sum },
                { "mean", stats.mean },
                { "min", stats.min },
                { "max", stats.max }
            };

            AnalyticsManager.Instance?.TrackEvent("metric_report", eventParams);
        }

        /// <summary>
        /// Clear all metrics
        /// </summary>
        public void ClearMetrics()
        {
            metrics.Clear();
            Debug.Log("[MetricsCollector] All metrics cleared");
        }

        /// <summary>
        /// Clear a specific metric
        /// </summary>
        public void ClearMetric(string metricName)
        {
            metrics.Remove(metricName);
        }

        #endregion

        #region Data Classes

        [Serializable]
        private class MetricData
        {
            public string metricName;
            public List<float> values = new List<float>();
            public float sum = 0f;
            public int count = 0;

            public void RecordValue(float value)
            {
                values.Add(value);
                sum += value;
                count++;

                // Limit history size
                if (values.Count > 1000)
                {
                    float removedValue = values[0];
                    values.RemoveAt(0);
                    sum -= removedValue;
                    count--;
                }
            }

            public MetricStatistics CalculateStatistics()
            {
                if (count == 0)
                {
                    return new MetricStatistics();
                }

                float mean = sum / count;
                float min = values.Min();
                float max = values.Max();

                // Calculate standard deviation
                float variance = 0f;
                foreach (var value in values)
                {
                    variance += Mathf.Pow(value - mean, 2);
                }
                variance /= count;
                float stdDev = Mathf.Sqrt(variance);

                return new MetricStatistics
                {
                    count = count,
                    sum = sum,
                    mean = mean,
                    min = min,
                    max = max,
                    standardDeviation = stdDev
                };
            }
        }

        public class MetricStatistics
        {
            public int count;
            public float sum;
            public float mean;
            public float min;
            public float max;
            public float standardDeviation;

            public override string ToString()
            {
                return $"Count: {count}, Mean: {mean:F2}, Min: {min:F2}, Max: {max:F2}, StdDev: {standardDeviation:F2}";
            }
        }

        #endregion
    }
}'''

    def generate_performance_metrics(self) -> str:
        """Generate performance metrics tracking system."""
        return '''using UnityEngine;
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
}'''

    def generate_revenue_tracker(self) -> str:
        """Generate revenue and monetization tracking system."""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Tracks in-app purchases and monetization
    /// Features: IAP tracking, revenue reporting, conversion funnels, LTV calculation
    /// Example: TrackPurchase("coin_pack_large", 9.99f, "USD");
    /// </summary>
    public class RevenueTracker : MonoBehaviour
    {
        [Header("Configuration")]
        [SerializeField] private bool enableRevenueTracking = true;
        [SerializeField] private string defaultCurrency = "USD";

        [Header("Store Configuration")]
        [SerializeField] private string storeType = ""; // "apple", "google", "steam", etc.

        private float totalRevenue = 0f;
        private int totalPurchases = 0;
        private Dictionary<string, ProductData> productStats = new Dictionary<string, ProductData>();
        private DateTime firstPurchaseTime;
        private bool hasFirstPurchase = false;

        private void Start()
        {
            LoadRevenueData();
        }

        #region Purchase Tracking

        /// <summary>
        /// Track a completed purchase
        /// Example: TrackPurchase("coin_pack_100", 0.99f, "USD", "shop_coins");
        /// </summary>
        public void TrackPurchase(string productId, float price, string currency = null, string location = "")
        {
            if (!enableRevenueTracking) return;

            if (currency == null) currency = defaultCurrency;

            // Record first purchase
            if (!hasFirstPurchase)
            {
                firstPurchaseTime = DateTime.UtcNow;
                hasFirstPurchase = true;

                AnalyticsManager.Instance?.TrackEvent("first_purchase", new Dictionary<string, object>
                {
                    { "product_id", productId },
                    { "price", price },
                    { "currency", currency },
                    { "location", location }
                });
            }

            // Update totals
            totalRevenue += price;
            totalPurchases++;

            // Update product stats
            if (!productStats.ContainsKey(productId))
            {
                productStats[productId] = new ProductData { productId = productId };
            }
            productStats[productId].RecordPurchase(price);

            // Track purchase event
            AnalyticsManager.Instance?.TrackEvent("purchase", new Dictionary<string, object>
            {
                { "product_id", productId },
                { "price", price },
                { "currency", currency },
                { "location", location },
                { "total_purchases", totalPurchases },
                { "total_revenue", totalRevenue }
            });

#if UNITY_ANALYTICS
            // Track with Unity Analytics
            var unityPurchase = new UnityEngine.Analytics.AnalyticsEventParam[]
            {
                new UnityEngine.Analytics.AnalyticsEventParam("productId", productId),
                new UnityEngine.Analytics.AnalyticsEventParam("amount", price),
                new UnityEngine.Analytics.AnalyticsEventParam("currency", currency)
            };
#endif

            SaveRevenueData();
            Debug.Log($"[RevenueTracker] Purchase tracked: {productId} for {price} {currency}");
        }

        /// <summary>
        /// Track purchase initiated (for funnel tracking)
        /// </summary>
        public void TrackPurchaseInitiated(string productId, float price, string currency = null)
        {
            if (!enableRevenueTracking) return;

            if (currency == null) currency = defaultCurrency;

            AnalyticsManager.Instance?.TrackEvent("purchase_initiated", new Dictionary<string, object>
            {
                { "product_id", productId },
                { "price", price },
                { "currency", currency }
            });
        }

        /// <summary>
        /// Track purchase failed
        /// </summary>
        public void TrackPurchaseFailed(string productId, string reason, float price = 0f)
        {
            if (!enableRevenueTracking) return;

            AnalyticsManager.Instance?.TrackEvent("purchase_failed", new Dictionary<string, object>
            {
                { "product_id", productId },
                { "price", price },
                { "reason", reason }
            });
        }

        /// <summary>
        /// Track purchase cancelled by user
        /// </summary>
        public void TrackPurchaseCancelled(string productId, float price = 0f)
        {
            if (!enableRevenueTracking) return;

            AnalyticsManager.Instance?.TrackEvent("purchase_cancelled", new Dictionary<string, object>
            {
                { "product_id", productId },
                { "price", price }
            });
        }

        #endregion

        #region Virtual Currency

        /// <summary>
        /// Track virtual currency earned
        /// </summary>
        public void TrackVirtualCurrencyEarned(string currencyType, int amount, string source)
        {
            if (!enableRevenueTracking) return;

            AnalyticsManager.Instance?.TrackEvent("virtual_currency_earned", new Dictionary<string, object>
            {
                { "currency_type", currencyType },
                { "amount", amount },
                { "source", source }
            });
        }

        /// <summary>
        /// Track virtual currency spent
        /// </summary>
        public void TrackVirtualCurrencySpent(string currencyType, int amount, string itemId, string itemType)
        {
            if (!enableRevenueTracking) return;

            AnalyticsManager.Instance?.TrackEvent("virtual_currency_spent", new Dictionary<string, object>
            {
                { "currency_type", currencyType },
                { "amount", amount },
                { "item_id", itemId },
                { "item_type", itemType }
            });
        }

        #endregion

        #region Ad Revenue

        /// <summary>
        /// Track ad impression
        /// </summary>
        public void TrackAdImpression(string adNetwork, string adType, string placement, float revenue = 0f)
        {
            if (!enableRevenueTracking) return;

            var eventParams = new Dictionary<string, object>
            {
                { "ad_network", adNetwork },
                { "ad_type", adType },
                { "placement", placement }
            };

            if (revenue > 0)
            {
                eventParams["revenue"] = revenue;
                totalRevenue += revenue;
            }

            AnalyticsManager.Instance?.TrackEvent("ad_impression", eventParams);
        }

        /// <summary>
        /// Track rewarded ad watched
        /// </summary>
        public void TrackRewardedAdWatched(string adNetwork, string placement, string rewardType, int rewardAmount)
        {
            if (!enableRevenueTracking) return;

            AnalyticsManager.Instance?.TrackEvent("rewarded_ad_watched", new Dictionary<string, object>
            {
                { "ad_network", adNetwork },
                { "placement", placement },
                { "reward_type", rewardType },
                { "reward_amount", rewardAmount }
            });
        }

        #endregion

        #region Subscription Tracking

        /// <summary>
        /// Track subscription started
        /// </summary>
        public void TrackSubscriptionStarted(string subscriptionId, float price, string period, string currency = null)
        {
            if (!enableRevenueTracking) return;

            if (currency == null) currency = defaultCurrency;

            AnalyticsManager.Instance?.TrackEvent("subscription_started", new Dictionary<string, object>
            {
                { "subscription_id", subscriptionId },
                { "price", price },
                { "period", period },
                { "currency", currency }
            });

            // Track as purchase
            TrackPurchase(subscriptionId, price, currency, "subscription");
        }

        /// <summary>
        /// Track subscription renewed
        /// </summary>
        public void TrackSubscriptionRenewed(string subscriptionId, float price, string currency = null)
        {
            if (!enableRevenueTracking) return;

            if (currency == null) currency = defaultCurrency;

            AnalyticsManager.Instance?.TrackEvent("subscription_renewed", new Dictionary<string, object>
            {
                { "subscription_id", subscriptionId },
                { "price", price },
                { "currency", currency }
            });

            TrackPurchase(subscriptionId, price, currency, "subscription_renewal");
        }

        /// <summary>
        /// Track subscription cancelled
        /// </summary>
        public void TrackSubscriptionCancelled(string subscriptionId, string reason = "")
        {
            if (!enableRevenueTracking) return;

            AnalyticsManager.Instance?.TrackEvent("subscription_cancelled", new Dictionary<string, object>
            {
                { "subscription_id", subscriptionId },
                { "reason", reason }
            });
        }

        #endregion

        #region Analytics and Reporting

        /// <summary>
        /// Get total revenue
        /// </summary>
        public float GetTotalRevenue()
        {
            return totalRevenue;
        }

        /// <summary>
        /// Get total purchases
        /// </summary>
        public int GetTotalPurchases()
        {
            return totalPurchases;
        }

        /// <summary>
        /// Get average revenue per purchase (ARPU)
        /// </summary>
        public float GetAverageRevenuePerPurchase()
        {
            return totalPurchases > 0 ? totalRevenue / totalPurchases : 0f;
        }

        /// <summary>
        /// Calculate estimated lifetime value (LTV)
        /// Simple calculation based on current revenue and days since install
        /// </summary>
        public float CalculateLTV(int daysSinceInstall)
        {
            if (daysSinceInstall <= 0) return 0f;

            // Simple LTV projection: current revenue / days * 365
            float dailyRevenue = totalRevenue / daysSinceInstall;
            return dailyRevenue * 365f;
        }

        /// <summary>
        /// Check if user is a paying user
        /// </summary>
        public bool IsPayingUser()
        {
            return totalPurchases > 0;
        }

        /// <summary>
        /// Get time to first purchase in days
        /// </summary>
        public float GetTimeToFirstPurchase()
        {
            if (!hasFirstPurchase) return -1f;

            var installDate = DateTime.Parse(PlayerPrefs.GetString("Analytics_InstallDate", DateTime.UtcNow.ToString()));
            return (float)(firstPurchaseTime - installDate).TotalDays;
        }

        /// <summary>
        /// Get product statistics
        /// </summary>
        public ProductData GetProductStats(string productId)
        {
            return productStats.ContainsKey(productId) ? productStats[productId] : null;
        }

        /// <summary>
        /// Report revenue summary
        /// </summary>
        public void ReportRevenueSummary()
        {
            AnalyticsManager.Instance?.TrackEvent("revenue_summary", new Dictionary<string, object>
            {
                { "total_revenue", totalRevenue },
                { "total_purchases", totalPurchases },
                { "arpu", GetAverageRevenuePerPurchase() },
                { "is_paying_user", IsPayingUser() }
            });
        }

        #endregion

        #region Persistence

        private void SaveRevenueData()
        {
            PlayerPrefs.SetFloat("Revenue_Total", totalRevenue);
            PlayerPrefs.SetInt("Revenue_Purchases", totalPurchases);
            
            if (hasFirstPurchase)
            {
                PlayerPrefs.SetString("Revenue_FirstPurchase", firstPurchaseTime.ToString("o"));
            }

            PlayerPrefs.Save();
        }

        private void LoadRevenueData()
        {
            totalRevenue = PlayerPrefs.GetFloat("Revenue_Total", 0f);
            totalPurchases = PlayerPrefs.GetInt("Revenue_Purchases", 0);

            string firstPurchaseStr = PlayerPrefs.GetString("Revenue_FirstPurchase", "");
            if (!string.IsNullOrEmpty(firstPurchaseStr))
            {
                firstPurchaseTime = DateTime.Parse(firstPurchaseStr);
                hasFirstPurchase = true;
            }
        }

        #endregion

        #region Data Classes

        [Serializable]
        public class ProductData
        {
            public string productId;
            public int purchaseCount = 0;
            public float totalRevenue = 0f;
            public DateTime lastPurchaseTime;

            public void RecordPurchase(float price)
            {
                purchaseCount++;
                totalRevenue += price;
                lastPurchaseTime = DateTime.UtcNow;
            }

            public float GetAveragePrice()
            {
                return purchaseCount > 0 ? totalRevenue / purchaseCount : 0f;
            }
        }

        #endregion
    }
}'''
