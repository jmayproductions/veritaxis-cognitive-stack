using UnityEngine;
using System;
using System.Collections.Generic;
using System.Linq;

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Tracks user funnels and drop-off points
    /// Features: Multi-step funnels, conversion tracking, drop-off analysis
    /// Example: TrackFunnelStep("onboarding", "tutorial_start", 1);
    /// </summary>
    public class FunnelAnalytics : MonoBehaviour
    {
        [Header("Configuration")]
        [SerializeField] private bool enableFunnelTracking = true;

        [Header("Predefined Funnels")]
        [SerializeField] private List<FunnelDefinition> funnels = new List<FunnelDefinition>();

        private Dictionary<string, FunnelProgress> activeFunnels = new Dictionary<string, FunnelProgress>();
        private Dictionary<string, FunnelStatistics> funnelStats = new Dictionary<string, FunnelStatistics>();

        private void Start()
        {
            InitializeFunnels();
        }

        #region Initialization

        private void InitializeFunnels()
        {
            // Initialize predefined funnels
            foreach (var funnel in funnels)
            {
                if (!funnelStats.ContainsKey(funnel.funnelName))
                {
                    funnelStats[funnel.funnelName] = new FunnelStatistics
                    {
                        funnelName = funnel.funnelName,
                        totalSteps = funnel.steps.Count
                    };
                }
            }

            // Define common funnels programmatically
            DefineFunnel("onboarding", new List<string> 
            { 
                "game_start", 
                "tutorial_start", 
                "tutorial_complete", 
                "first_level_start", 
                "first_level_complete" 
            });

            DefineFunnel("purchase", new List<string> 
            { 
                "store_opened", 
                "product_viewed", 
                "purchase_initiated", 
                "purchase_completed" 
            });

            DefineFunnel("level", new List<string> 
            { 
                "level_start", 
                "level_halfway", 
                "level_boss", 
                "level_complete" 
            });
        }

        /// <summary>
        /// Define a new funnel
        /// </summary>
        public void DefineFunnel(string funnelName, List<string> steps)
        {
            var funnel = new FunnelDefinition
            {
                funnelName = funnelName,
                steps = steps
            };

            funnels.Add(funnel);
            funnelStats[funnelName] = new FunnelStatistics
            {
                funnelName = funnelName,
                totalSteps = steps.Count
            };
        }

        #endregion

        #region Funnel Tracking

        /// <summary>
        /// Track a funnel step
        /// Example: TrackFunnelStep("onboarding", "tutorial_start", 1);
        /// </summary>
        public void TrackFunnelStep(string funnelName, string stepName, int stepNumber)
        {
            if (!enableFunnelTracking) return;

            // Get or create funnel progress
            if (!activeFunnels.ContainsKey(funnelName))
            {
                activeFunnels[funnelName] = new FunnelProgress
                {
                    funnelName = funnelName,
                    startTime = DateTime.UtcNow
                };
            }

            var progress = activeFunnels[funnelName];

            // Check if this is the next expected step
            if (stepNumber != progress.currentStep + 1)
            {
                Debug.LogWarning($"[FunnelAnalytics] Out of order step: {stepName} (expected step {progress.currentStep + 1}, got {stepNumber})");
            }

            // Record step
            progress.currentStep = stepNumber;
            progress.lastStepTime = DateTime.UtcNow;
            progress.completedSteps.Add(stepName);

            // Update statistics
            UpdateFunnelStatistics(funnelName, stepNumber);

            // Track event
            var eventParams = new Dictionary<string, object>
            {
                { "funnel_name", funnelName },
                { "step_name", stepName },
                { "step_number", stepNumber },
                { "time_since_start", (DateTime.UtcNow - progress.startTime).TotalSeconds }
            };

            AnalyticsManager.Instance?.TrackEvent($"funnel_step_{funnelName}", eventParams);

            // Check if funnel is complete
            var funnelDef = funnels.FirstOrDefault(f => f.funnelName == funnelName);
            if (funnelDef != null && stepNumber >= funnelDef.steps.Count)
            {
                CompleteFunnel(funnelName);
            }
        }

        /// <summary>
        /// Track funnel completion
        /// </summary>
        private void CompleteFunnel(string funnelName)
        {
            if (!activeFunnels.ContainsKey(funnelName)) return;

            var progress = activeFunnels[funnelName];
            float totalTime = (float)(DateTime.UtcNow - progress.startTime).TotalSeconds;

            // Update statistics
            if (funnelStats.ContainsKey(funnelName))
            {
                funnelStats[funnelName].completions++;
            }

            // Track completion event
            AnalyticsManager.Instance?.TrackEvent($"funnel_completed_{funnelName}", new Dictionary<string, object>
            {
                { "funnel_name", funnelName },
                { "total_time_seconds", totalTime },
                { "steps_completed", progress.completedSteps.Count }
            });

            // Remove from active funnels
            activeFunnels.Remove(funnelName);

            Debug.Log($"[FunnelAnalytics] Funnel completed: {funnelName} in {totalTime:F1}s");
        }

        /// <summary>
        /// Track funnel abandonment
        /// </summary>
        public void AbandonFunnel(string funnelName, string reason = "")
        {
            if (!enableFunnelTracking || !activeFunnels.ContainsKey(funnelName)) return;

            var progress = activeFunnels[funnelName];

            // Update statistics
            if (funnelStats.ContainsKey(funnelName))
            {
                funnelStats[funnelName].abandonments++;
                funnelStats[funnelName].RecordDropOff(progress.currentStep);
            }

            // Track abandonment
            AnalyticsManager.Instance?.TrackEvent($"funnel_abandoned_{funnelName}", new Dictionary<string, object>
            {
                { "funnel_name", funnelName },
                { "step_reached", progress.currentStep },
                { "reason", reason }
            });

            activeFunnels.Remove(funnelName);
        }

        #endregion

        #region Specific Funnels

        /// <summary>
        /// Track onboarding funnel
        /// </summary>
        public void TrackOnboarding(string step)
        {
            var steps = new Dictionary<string, int>
            {
                { "game_start", 1 },
                { "tutorial_start", 2 },
                { "tutorial_complete", 3 },
                { "first_level_start", 4 },
                { "first_level_complete", 5 }
            };

            if (steps.ContainsKey(step))
            {
                TrackFunnelStep("onboarding", step, steps[step]);
            }
        }

        /// <summary>
        /// Track purchase funnel
        /// </summary>
        public void TrackPurchaseFunnel(string step)
        {
            var steps = new Dictionary<string, int>
            {
                { "store_opened", 1 },
                { "product_viewed", 2 },
                { "purchase_initiated", 3 },
                { "purchase_completed", 4 }
            };

            if (steps.ContainsKey(step))
            {
                TrackFunnelStep("purchase", step, steps[step]);
            }
        }

        /// <summary>
        /// Track level funnel
        /// </summary>
        public void TrackLevelFunnel(string step, int levelNumber)
        {
            var steps = new Dictionary<string, int>
            {
                { "level_start", 1 },
                { "level_halfway", 2 },
                { "level_boss", 3 },
                { "level_complete", 4 }
            };

            if (steps.ContainsKey(step))
            {
                string funnelName = $"level_{levelNumber}";
                TrackFunnelStep(funnelName, step, steps[step]);
            }
        }

        #endregion

        #region Statistics and Analysis

        private void UpdateFunnelStatistics(string funnelName, int stepNumber)
        {
            if (!funnelStats.ContainsKey(funnelName)) return;

            var stats = funnelStats[funnelName];
            stats.RecordStepReached(stepNumber);
        }

        /// <summary>
        /// Get funnel statistics
        /// </summary>
        public FunnelStatistics GetFunnelStatistics(string funnelName)
        {
            return funnelStats.ContainsKey(funnelName) ? funnelStats[funnelName] : null;
        }

        /// <summary>
        /// Get conversion rate for a funnel
        /// </summary>
        public float GetConversionRate(string funnelName)
        {
            if (!funnelStats.ContainsKey(funnelName)) return 0f;

            var stats = funnelStats[funnelName];
            int starts = stats.GetStepCount(1);
            
            return starts > 0 ? (float)stats.completions / starts * 100f : 0f;
        }

        /// <summary>
        /// Get drop-off rate at specific step
        /// </summary>
        public float GetDropOffRate(string funnelName, int stepNumber)
        {
            if (!funnelStats.ContainsKey(funnelName)) return 0f;

            var stats = funnelStats[funnelName];
            return stats.GetDropOffRate(stepNumber);
        }

        /// <summary>
        /// Report funnel summary
        /// </summary>
        public void ReportFunnelSummary(string funnelName)
        {
            if (!funnelStats.ContainsKey(funnelName)) return;

            var stats = funnelStats[funnelName];
            float conversionRate = GetConversionRate(funnelName);

            AnalyticsManager.Instance?.TrackEvent("funnel_summary", new Dictionary<string, object>
            {
                { "funnel_name", funnelName },
                { "total_starts", stats.GetStepCount(1) },
                { "completions", stats.completions },
                { "abandonments", stats.abandonments },
                { "conversion_rate", conversionRate }
            });

            Debug.Log($"[FunnelAnalytics] {funnelName}: {conversionRate:F1}% conversion rate");
        }

        #endregion

        #region Data Classes

        [Serializable]
        public class FunnelDefinition
        {
            public string funnelName;
            public List<string> steps = new List<string>();
        }

        [Serializable]
        private class FunnelProgress
        {
            public string funnelName;
            public int currentStep = 0;
            public DateTime startTime;
            public DateTime lastStepTime;
            public List<string> completedSteps = new List<string>();
        }

        [Serializable]
        public class FunnelStatistics
        {
            public string funnelName;
            public int totalSteps;
            public int completions = 0;
            public int abandonments = 0;
            private Dictionary<int, int> stepCounts = new Dictionary<int, int>();
            private Dictionary<int, int> dropOffs = new Dictionary<int, int>();

            public void RecordStepReached(int stepNumber)
            {
                if (!stepCounts.ContainsKey(stepNumber))
                {
                    stepCounts[stepNumber] = 0;
                }
                stepCounts[stepNumber]++;
            }

            public void RecordDropOff(int stepNumber)
            {
                if (!dropOffs.ContainsKey(stepNumber))
                {
                    dropOffs[stepNumber] = 0;
                }
                dropOffs[stepNumber]++;
            }

            public int GetStepCount(int stepNumber)
            {
                return stepCounts.ContainsKey(stepNumber) ? stepCounts[stepNumber] : 0;
            }

            public float GetDropOffRate(int stepNumber)
            {
                int reached = GetStepCount(stepNumber);
                int dropped = dropOffs.ContainsKey(stepNumber) ? dropOffs[stepNumber] : 0;
                
                return reached > 0 ? (float)dropped / reached * 100f : 0f;
            }

            public float GetStepConversionRate(int fromStep, int toStep)
            {
                int from = GetStepCount(fromStep);
                int to = GetStepCount(toStep);
                
                return from > 0 ? (float)to / from * 100f : 0f;
            }
        }

        #endregion
    }
}