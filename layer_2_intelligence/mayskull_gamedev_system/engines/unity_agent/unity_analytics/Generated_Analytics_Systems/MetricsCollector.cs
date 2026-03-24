using UnityEngine;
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
}