using UnityEngine;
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
}