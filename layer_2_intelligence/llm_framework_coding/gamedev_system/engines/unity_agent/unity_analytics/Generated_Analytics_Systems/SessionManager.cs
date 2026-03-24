using UnityEngine;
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
}