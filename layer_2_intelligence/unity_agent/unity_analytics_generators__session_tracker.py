"""
Session Tracker Generator
Generates session management and progression tracking systems.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class SessionTrackerGenerator:
    """Generates session tracking systems."""
    
    def __init__(self):
        self.systems = {
            'SessionManager': self.generate_session_manager,
            'ProgressionTracker': self.generate_progression_tracker,
            'FunnelAnalytics': self.generate_funnel_analytics
        }
    
    def generate_all(self, output_dir: Path) -> list:
        """Generate all session tracking systems."""
        generated = []
        for name, generator_func in self.systems.items():
            content = generator_func()
            file_path = output_dir / f"{name}.cs"
            file_path.write_text(content, encoding='utf-8')
            generated.append(file_path)
        return generated
    
    def generate_session_manager(self) -> str:
        """Generate session management system."""
        return '''using UnityEngine;
using System;
using System.Collections;

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Manages user sessions and session analytics
    /// Tracks: Session start/end, duration, session count, engagement
    /// Automatically tracks session lifecycle events
    /// </summary>
    public class SessionManager : MonoBehaviour
    {
        [Header("Configuration")]
        [SerializeField] private bool enableSessionTracking = true;
        [SerializeField] private float sessionTimeoutMinutes = 30f;
        [SerializeField] private bool trackHeartbeat = true;
        [SerializeField] private float heartbeatInterval = 60f; // seconds

        private DateTime sessionStartTime;
        private DateTime lastActivityTime;
        private string currentSessionId;
        private int sessionNumber = 0;
        private bool isSessionActive = false;

        private Coroutine heartbeatCoroutine;

        private void Start()
        {
            if (enableSessionTracking)
            {
                LoadSessionData();
                StartSession();
            }
        }

        private void OnApplicationPause(bool pauseStatus)
        {
            if (!enableSessionTracking) return;

            if (pauseStatus)
            {
                PauseSession();
            }
            else
            {
                ResumeSession();
            }
        }

        private void OnApplicationQuit()
        {
            EndSession();
        }

        #region Session Lifecycle

        /// <summary>
        /// Start a new session
        /// </summary>
        public void StartSession()
        {
            if (isSessionActive) return;

            sessionStartTime = DateTime.UtcNow;
            lastActivityTime = sessionStartTime;
            currentSessionId = Guid.NewGuid().ToString();
            sessionNumber++;
            isSessionActive = true;

            // Save session data
            PlayerPrefs.SetString("Session_CurrentId", currentSessionId);
            PlayerPrefs.SetInt("Session_Number", sessionNumber);
            PlayerPrefs.SetString("Session_StartTime", sessionStartTime.ToString("o"));
            PlayerPrefs.Save();

            // Track session start event
            AnalyticsManager.Instance?.TrackEvent("session_start", new Dictionary<string, object>
            {
                { "session_id", currentSessionId },
                { "session_number", sessionNumber },
                { "timestamp", sessionStartTime.ToString("o") }
            });

            // Set session as global property
            AnalyticsManager.Instance?.SetGlobalProperty("session_id", currentSessionId);
            AnalyticsManager.Instance?.SetGlobalProperty("session_number", sessionNumber);

            // Start heartbeat
            if (trackHeartbeat)
            {
                heartbeatCoroutine = StartCoroutine(SessionHeartbeat());
            }

            Debug.Log($"[SessionManager] Session started: {currentSessionId} (#{sessionNumber})");
        }

        /// <summary>
        /// End the current session
        /// </summary>
        public void EndSession()
        {
            if (!isSessionActive) return;

            float sessionDuration = GetSessionDuration();

            // Stop heartbeat
            if (heartbeatCoroutine != null)
            {
                StopCoroutine(heartbeatCoroutine);
                heartbeatCoroutine = null;
            }

            // Track session end event
            AnalyticsManager.Instance?.TrackEvent("session_end", new Dictionary<string, object>
            {
                { "session_id", currentSessionId },
                { "session_number", sessionNumber },
                { "duration_seconds", sessionDuration },
                { "duration_minutes", sessionDuration / 60f }
            });

            // Update session history
            UpdateSessionHistory(sessionDuration);

            isSessionActive = false;

            Debug.Log($"[SessionManager] Session ended: {currentSessionId}, Duration: {sessionDuration / 60f:F1} minutes");
        }

        /// <summary>
        /// Pause session (app goes to background)
        /// </summary>
        private void PauseSession()
        {
            if (!isSessionActive) return;

            float sessionDuration = GetSessionDuration();

            AnalyticsManager.Instance?.TrackEvent("session_paused", new Dictionary<string, object>
            {
                { "session_id", currentSessionId },
                { "duration_before_pause", sessionDuration }
            });

            // Stop heartbeat
            if (heartbeatCoroutine != null)
            {
                StopCoroutine(heartbeatCoroutine);
                heartbeatCoroutine = null;
            }
        }

        /// <summary>
        /// Resume session (app comes back from background)
        /// </summary>
        private void ResumeSession()
        {
            if (!isSessionActive) return;

            // Check if session timed out
            TimeSpan timeSincePause = DateTime.UtcNow - lastActivityTime;
            
            if (timeSincePause.TotalMinutes > sessionTimeoutMinutes)
            {
                // Session timed out, start new session
                EndSession();
                StartSession();
            }
            else
            {
                // Resume existing session
                lastActivityTime = DateTime.UtcNow;

                AnalyticsManager.Instance?.TrackEvent("session_resumed", new Dictionary<string, object>
                {
                    { "session_id", currentSessionId },
                    { "pause_duration_seconds", timeSincePause.TotalSeconds }
                });

                // Restart heartbeat
                if (trackHeartbeat)
                {
                    heartbeatCoroutine = StartCoroutine(SessionHeartbeat());
                }
            }
        }

        #endregion

        #region Session Monitoring

        /// <summary>
        /// Periodic heartbeat to track active engagement
        /// </summary>
        private IEnumerator SessionHeartbeat()
        {
            while (isSessionActive)
            {
                yield return new WaitForSeconds(heartbeatInterval);

                lastActivityTime = DateTime.UtcNow;
                float sessionDuration = GetSessionDuration();

                AnalyticsManager.Instance?.TrackEvent("session_heartbeat", new Dictionary<string, object>
                {
                    { "session_id", currentSessionId },
                    { "duration_seconds", sessionDuration }
                });
            }
        }

        /// <summary>
        /// Update last activity time (call on user interaction)
        /// </summary>
        public void UpdateActivity()
        {
            lastActivityTime = DateTime.UtcNow;
        }

        #endregion

        #region Session Data

        /// <summary>
        /// Get current session ID
        /// </summary>
        public string GetSessionId()
        {
            return currentSessionId;
        }

        /// <summary>
        /// Get current session number
        /// </summary>
        public int GetSessionNumber()
        {
            return sessionNumber;
        }

        /// <summary>
        /// Get current session duration in seconds
        /// </summary>
        public float GetSessionDuration()
        {
            if (!isSessionActive) return 0f;
            return (float)(DateTime.UtcNow - sessionStartTime).TotalSeconds;
        }

        /// <summary>
        /// Check if session is active
        /// </summary>
        public bool IsSessionActive()
        {
            return isSessionActive;
        }

        /// <summary>
        /// Get session statistics
        /// </summary>
        public SessionStatistics GetSessionStatistics()
        {
            return new SessionStatistics
            {
                currentSessionId = currentSessionId,
                sessionNumber = sessionNumber,
                currentSessionDuration = GetSessionDuration(),
                totalSessions = sessionNumber,
                totalPlayTime = GetTotalPlayTime(),
                averageSessionDuration = GetAverageSessionDuration()
            };
        }

        #endregion

        #region Session History

        private void UpdateSessionHistory(float duration)
        {
            // Update total play time
            float totalPlayTime = PlayerPrefs.GetFloat("Session_TotalPlayTime", 0f);
            totalPlayTime += duration;
            PlayerPrefs.SetFloat("Session_TotalPlayTime", totalPlayTime);

            // Update session count
            int totalSessions = PlayerPrefs.GetInt("Session_TotalCount", 0);
            totalSessions++;
            PlayerPrefs.SetInt("Session_TotalCount", totalSessions);

            // Track last session date
            PlayerPrefs.SetString("Session_LastDate", DateTime.UtcNow.ToString("o"));

            PlayerPrefs.Save();
        }

        private float GetTotalPlayTime()
        {
            return PlayerPrefs.GetFloat("Session_TotalPlayTime", 0f);
        }

        private float GetAverageSessionDuration()
        {
            float totalPlayTime = GetTotalPlayTime();
            int totalSessions = PlayerPrefs.GetInt("Session_TotalCount", 0);
            
            return totalSessions > 0 ? totalPlayTime / totalSessions : 0f;
        }

        private void LoadSessionData()
        {
            sessionNumber = PlayerPrefs.GetInt("Session_Number", 0);

            // Check if there's an incomplete session
            string lastSessionId = PlayerPrefs.GetString("Session_CurrentId", "");
            if (!string.IsNullOrEmpty(lastSessionId))
            {
                // Previous session didn't end properly
                Debug.Log("[SessionManager] Detected incomplete session from last run");
            }

            // Check for returning user
            string lastSessionDate = PlayerPrefs.GetString("Session_LastDate", "");
            if (!string.IsNullOrEmpty(lastSessionDate))
            {
                DateTime lastDate = DateTime.Parse(lastSessionDate);
                TimeSpan timeSinceLastSession = DateTime.UtcNow - lastDate;

                AnalyticsManager.Instance?.TrackEvent("returning_user", new Dictionary<string, object>
                {
                    { "days_since_last_session", timeSinceLastSession.TotalDays }
                });
            }
        }

        #endregion

        #region Data Classes

        [Serializable]
        public class SessionStatistics
        {
            public string currentSessionId;
            public int sessionNumber;
            public float currentSessionDuration;
            public int totalSessions;
            public float totalPlayTime;
            public float averageSessionDuration;

            public override string ToString()
            {
                return $"Session #{sessionNumber}, Duration: {currentSessionDuration / 60f:F1}m, " +
                       $"Total: {totalSessions} sessions, {totalPlayTime / 3600f:F1}h";
            }
        }

        #endregion
    }
}'''

    def generate_progression_tracker(self) -> str:
        """Generate progression tracking system."""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Tracks player progression through game content
    /// Features: Level progression, achievements, milestones, skill progression
    /// Example: TrackLevelProgress(5, 75.5f);
    /// </summary>
    public class ProgressionTracker : MonoBehaviour
    {
        [Header("Configuration")]
        [SerializeField] private bool enableProgression = true;

        [Header("Level Progression")]
        [SerializeField] private int maxLevel = 100;
        [SerializeField] private bool trackLevelMilestones = true;
        [SerializeField] private List<int> milestoneLevels = new List<int> { 5, 10, 25, 50, 100 };

        private int currentLevel = 1;
        private int currentExperience = 0;
        private Dictionary<string, bool> achievementsUnlocked = new Dictionary<string, bool>();
        private Dictionary<string, int> progressCounters = new Dictionary<string, int>();

        private void Start()
        {
            LoadProgressionData();
        }

        #region Level Progression

        /// <summary>
        /// Track level completion
        /// </summary>
        public void TrackLevelProgress(int levelNumber, float completionPercent, bool completed = false)
        {
            if (!enableProgression) return;

            var eventParams = new Dictionary<string, object>
            {
                { "level_number", levelNumber },
                { "completion_percent", completionPercent },
                { "completed", completed }
            };

            if (completed)
            {
                AnalyticsManager.Instance?.TrackEvent("level_completed", eventParams);
                
                // Check for level milestone
                if (trackLevelMilestones && milestoneLevels.Contains(levelNumber))
                {
                    TrackMilestone($"level_{levelNumber}_completed");
                }
            }
            else
            {
                AnalyticsManager.Instance?.TrackEvent("level_progress", eventParams);
            }
        }

        /// <summary>
        /// Track player level up
        /// </summary>
        public void TrackLevelUp(int newLevel, int experienceGained = 0)
        {
            if (!enableProgression) return;

            int previousLevel = currentLevel;
            currentLevel = newLevel;
            currentExperience += experienceGained;

            SaveProgressionData();

            AnalyticsManager.Instance?.TrackEvent("player_level_up", new Dictionary<string, object>
            {
                { "previous_level", previousLevel },
                { "new_level", newLevel },
                { "experience_gained", experienceGained },
                { "total_experience", currentExperience }
            });

            // Check for level milestones
            if (trackLevelMilestones && milestoneLevels.Contains(newLevel))
            {
                TrackMilestone($"reached_level_{newLevel}");
            }
        }

        /// <summary>
        /// Track experience gained
        /// </summary>
        public void TrackExperienceGained(int amount, string source = "")
        {
            if (!enableProgression) return;

            currentExperience += amount;
            SaveProgressionData();

            AnalyticsManager.Instance?.TrackEvent("experience_gained", new Dictionary<string, object>
            {
                { "amount", amount },
                { "source", source },
                { "total_experience", currentExperience }
            });
        }

        #endregion

        #region Achievement Tracking

        /// <summary>
        /// Track achievement unlocked
        /// </summary>
        public void TrackAchievementUnlocked(string achievementId, string achievementName)
        {
            if (!enableProgression) return;

            if (achievementsUnlocked.ContainsKey(achievementId))
            {
                Debug.LogWarning($"[ProgressionTracker] Achievement already unlocked: {achievementId}");
                return;
            }

            achievementsUnlocked[achievementId] = true;
            SaveProgressionData();

            AnalyticsManager.Instance?.TrackEvent("achievement_unlocked", new Dictionary<string, object>
            {
                { "achievement_id", achievementId },
                { "achievement_name", achievementName },
                { "total_achievements", achievementsUnlocked.Count }
            });

            Debug.Log($"[ProgressionTracker] Achievement unlocked: {achievementName}");
        }

        /// <summary>
        /// Track achievement progress
        /// </summary>
        public void TrackAchievementProgress(string achievementId, int currentProgress, int targetProgress)
        {
            if (!enableProgression) return;

            float progressPercent = (float)currentProgress / targetProgress * 100f;

            AnalyticsManager.Instance?.TrackEvent("achievement_progress", new Dictionary<string, object>
            {
                { "achievement_id", achievementId },
                { "current_progress", currentProgress },
                { "target_progress", targetProgress },
                { "progress_percent", progressPercent }
            });
        }

        /// <summary>
        /// Get total achievements unlocked
        /// </summary>
        public int GetAchievementCount()
        {
            return achievementsUnlocked.Count;
        }

        /// <summary>
        /// Check if achievement is unlocked
        /// </summary>
        public bool IsAchievementUnlocked(string achievementId)
        {
            return achievementsUnlocked.ContainsKey(achievementId);
        }

        #endregion

        #region Milestone Tracking

        /// <summary>
        /// Track a progression milestone
        /// </summary>
        public void TrackMilestone(string milestoneName, Dictionary<string, object> additionalData = null)
        {
            if (!enableProgression) return;

            var eventParams = new Dictionary<string, object>
            {
                { "milestone_name", milestoneName }
            };

            if (additionalData != null)
            {
                foreach (var kvp in additionalData)
                {
                    eventParams[kvp.Key] = kvp.Value;
                }
            }

            AnalyticsManager.Instance?.TrackEvent("milestone_reached", eventParams);

            Debug.Log($"[ProgressionTracker] Milestone reached: {milestoneName}");
        }

        #endregion

        #region Skill Progression

        /// <summary>
        /// Track skill level up
        /// </summary>
        public void TrackSkillLevelUp(string skillName, int newLevel)
        {
            if (!enableProgression) return;

            AnalyticsManager.Instance?.TrackEvent("skill_level_up", new Dictionary<string, object>
            {
                { "skill_name", skillName },
                { "new_level", newLevel }
            });
        }

        /// <summary>
        /// Track skill used
        /// </summary>
        public void TrackSkillUsed(string skillName, int skillLevel = 1)
        {
            if (!enableProgression) return;

            IncrementProgressCounter($"skill_{skillName}_used");

            AnalyticsManager.Instance?.TrackEvent("skill_used", new Dictionary<string, object>
            {
                { "skill_name", skillName },
                { "skill_level", skillLevel }
            });
        }

        #endregion

        #region Quest/Mission Progression

        /// <summary>
        /// Track quest started
        /// </summary>
        public void TrackQuestStarted(string questId, string questName, string questType = "main")
        {
            if (!enableProgression) return;

            AnalyticsManager.Instance?.TrackEvent("quest_started", new Dictionary<string, object>
            {
                { "quest_id", questId },
                { "quest_name", questName },
                { "quest_type", questType }
            });
        }

        /// <summary>
        /// Track quest completed
        /// </summary>
        public void TrackQuestCompleted(string questId, string questName, float completionTime, string questType = "main")
        {
            if (!enableProgression) return;

            IncrementProgressCounter($"quests_{questType}_completed");

            AnalyticsManager.Instance?.TrackEvent("quest_completed", new Dictionary<string, object>
            {
                { "quest_id", questId },
                { "quest_name", questName },
                { "quest_type", questType },
                { "completion_time", completionTime }
            });
        }

        /// <summary>
        /// Track quest objective completed
        /// </summary>
        public void TrackQuestObjective(string questId, string objectiveName, int currentProgress, int totalRequired)
        {
            if (!enableProgression) return;

            AnalyticsManager.Instance?.TrackEvent("quest_objective_progress", new Dictionary<string, object>
            {
                { "quest_id", questId },
                { "objective_name", objectiveName },
                { "current", currentProgress },
                { "required", totalRequired },
                { "progress_percent", (float)currentProgress / totalRequired * 100f }
            });
        }

        #endregion

        #region Story Progression

        /// <summary>
        /// Track story chapter completed
        /// </summary>
        public void TrackChapterCompleted(int chapterNumber, string chapterName)
        {
            if (!enableProgression) return;

            IncrementProgressCounter("chapters_completed");

            AnalyticsManager.Instance?.TrackEvent("chapter_completed", new Dictionary<string, object>
            {
                { "chapter_number", chapterNumber },
                { "chapter_name", chapterName }
            });

            TrackMilestone($"chapter_{chapterNumber}_completed");
        }

        /// <summary>
        /// Track cutscene/story moment
        /// </summary>
        public void TrackStoryMoment(string momentId, string momentName)
        {
            if (!enableProgression) return;

            AnalyticsManager.Instance?.TrackEvent("story_moment", new Dictionary<string, object>
            {
                { "moment_id", momentId },
                { "moment_name", momentName }
            });
        }

        #endregion

        #region Progress Counters

        /// <summary>
        /// Increment a progress counter
        /// </summary>
        public void IncrementProgressCounter(string counterName, int amount = 1)
        {
            if (!progressCounters.ContainsKey(counterName))
            {
                progressCounters[counterName] = 0;
            }

            progressCounters[counterName] += amount;
            SaveProgressionData();
        }

        /// <summary>
        /// Get progress counter value
        /// </summary>
        public int GetProgressCounter(string counterName)
        {
            return progressCounters.ContainsKey(counterName) ? progressCounters[counterName] : 0;
        }

        /// <summary>
        /// Get all progress counters
        /// </summary>
        public Dictionary<string, int> GetAllProgressCounters()
        {
            return new Dictionary<string, int>(progressCounters);
        }

        #endregion

        #region Engagement Metrics

        /// <summary>
        /// Calculate engagement score based on progression
        /// </summary>
        public float CalculateEngagementScore()
        {
            float score = 0f;

            // Level contribution (0-40 points)
            score += Mathf.Min((float)currentLevel / maxLevel * 40f, 40f);

            // Achievement contribution (0-30 points)
            score += Mathf.Min(achievementsUnlocked.Count * 2f, 30f);

            // Quest completion (0-30 points)
            int questsCompleted = GetProgressCounter("quests_main_completed");
            score += Mathf.Min(questsCompleted * 3f, 30f);

            return Mathf.Min(score, 100f);
        }

        /// <summary>
        /// Report progression summary
        /// </summary>
        public void ReportProgressionSummary()
        {
            float engagementScore = CalculateEngagementScore();

            AnalyticsManager.Instance?.TrackEvent("progression_summary", new Dictionary<string, object>
            {
                { "player_level", currentLevel },
                { "total_experience", currentExperience },
                { "achievements_unlocked", achievementsUnlocked.Count },
                { "engagement_score", engagementScore }
            });
        }

        #endregion

        #region Persistence

        private void SaveProgressionData()
        {
            PlayerPrefs.SetInt("Progression_Level", currentLevel);
            PlayerPrefs.SetInt("Progression_Experience", currentExperience);
            PlayerPrefs.SetInt("Progression_AchievementCount", achievementsUnlocked.Count);
            PlayerPrefs.Save();
        }

        private void LoadProgressionData()
        {
            currentLevel = PlayerPrefs.GetInt("Progression_Level", 1);
            currentExperience = PlayerPrefs.GetInt("Progression_Experience", 0);
        }

        #endregion
    }
}'''

    def generate_funnel_analytics(self) -> str:
        """Generate funnel analytics system."""
        return '''using UnityEngine;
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
}'''
