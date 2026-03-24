using UnityEngine;
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Linq;

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Event logger for debugging and offline analysis
    /// Features: CSV/JSON export, filtering, search, local storage
    /// Example: LogEvent("player_action", new Dictionary<string, object> { {"action", "jump"} });
    /// </summary>
    public class EventLogger : MonoBehaviour
    {
        [Header("Configuration")]
        [SerializeField] private bool enableLogging = true;
        [SerializeField] private bool logToFile = true;
        [SerializeField] private bool logToConsole = false;
        [SerializeField] private LogFormat logFormat = LogFormat.JSON;

        [Header("File Settings")]
        [SerializeField] private string logDirectory = "Analytics_Logs";
        [SerializeField] private int maxLogFileSizeMB = 10;
        [SerializeField] private int maxLogFiles = 5;
        [SerializeField] private bool rotateLogFiles = true;

        [Header("Filtering")]
        [SerializeField] private bool enableEventFiltering = false;
        [SerializeField] private List<string> eventWhitelist = new List<string>();
        [SerializeField] private List<string> eventBlacklist = new List<string>();

        private string currentLogFilePath;
        private List<LoggedEvent> eventBuffer = new List<LoggedEvent>();
        private const int BUFFER_SIZE = 50;
        private object fileLock = new object();

        public enum LogFormat
        {
            JSON,
            CSV,
            TSV
        }

        private void Start()
        {
            if (enableLogging && logToFile)
            {
                InitializeLogFile();
            }
        }

        private void OnApplicationQuit()
        {
            FlushBuffer();
        }

        #region Initialization

        private void InitializeLogFile()
        {
            try
            {
                string logPath = Path.Combine(Application.persistentDataPath, logDirectory);
                
                if (!Directory.Exists(logPath))
                {
                    Directory.CreateDirectory(logPath);
                }

                // Rotate log files if needed
                if (rotateLogFiles)
                {
                    RotateLogFiles(logPath);
                }

                // Create new log file
                string timestamp = DateTime.UtcNow.ToString("yyyyMMdd_HHmmss");
                string extension = logFormat == LogFormat.JSON ? "json" : "csv";
                currentLogFilePath = Path.Combine(logPath, $"analytics_{timestamp}.{extension}");

                // Write header for CSV format
                if (logFormat == LogFormat.CSV || logFormat == LogFormat.TSV)
                {
                    WriteCSVHeader();
                }

                Debug.Log($"[EventLogger] Initialized log file: {currentLogFilePath}");
            }
            catch (Exception ex)
            {
                Debug.LogError($"[EventLogger] Failed to initialize log file: {ex.Message}");
                logToFile = false;
            }
        }

        private void RotateLogFiles(string logPath)
        {
            try
            {
                var files = Directory.GetFiles(logPath, "analytics_*.*")
                    .Select(f => new FileInfo(f))
                    .OrderByDescending(f => f.CreationTime)
                    .ToList();

                // Delete old files if exceeding max count
                if (files.Count >= maxLogFiles)
                {
                    for (int i = maxLogFiles - 1; i < files.Count; i++)
                    {
                        files[i].Delete();
                        Debug.Log($"[EventLogger] Deleted old log file: {files[i].Name}");
                    }
                }
            }
            catch (Exception ex)
            {
                Debug.LogError($"[EventLogger] Error rotating log files: {ex.Message}");
            }
        }

        #endregion

        #region Logging

        /// <summary>
        /// Log an analytics event
        /// </summary>
        public void LogEvent(string eventName, Dictionary<string, object> parameters = null)
        {
            if (!enableLogging) return;

            // Apply filters
            if (enableEventFiltering)
            {
                if (eventWhitelist.Count > 0 && !eventWhitelist.Contains(eventName))
                    return;
                
                if (eventBlacklist.Contains(eventName))
                    return;
            }

            var loggedEvent = new LoggedEvent
            {
                eventName = eventName,
                parameters = parameters ?? new Dictionary<string, object>(),
                timestamp = DateTime.UtcNow,
                sessionId = GetSessionId()
            };

            // Log to console if enabled
            if (logToConsole)
            {
                Debug.Log(FormatEventForConsole(loggedEvent));
            }

            // Add to buffer
            eventBuffer.Add(loggedEvent);

            // Flush buffer if full
            if (eventBuffer.Count >= BUFFER_SIZE)
            {
                FlushBuffer();
            }
        }

        /// <summary>
        /// Flush event buffer to file
        /// </summary>
        public void FlushBuffer()
        {
            if (!logToFile || eventBuffer.Count == 0) return;

            lock (fileLock)
            {
                try
                {
                    // Check file size and rotate if needed
                    if (rotateLogFiles && File.Exists(currentLogFilePath))
                    {
                        var fileInfo = new FileInfo(currentLogFilePath);
                        if (fileInfo.Length > maxLogFileSizeMB * 1024 * 1024)
                        {
                            InitializeLogFile();
                        }
                    }

                    // Write events to file
                    using (StreamWriter writer = new StreamWriter(currentLogFilePath, true, Encoding.UTF8))
                    {
                        foreach (var evt in eventBuffer)
                        {
                            string line = FormatEventForFile(evt);
                            writer.WriteLine(line);
                        }
                    }

                    Debug.Log($"[EventLogger] Flushed {eventBuffer.Count} events to log");
                    eventBuffer.Clear();
                }
                catch (Exception ex)
                {
                    Debug.LogError($"[EventLogger] Error flushing buffer: {ex.Message}");
                }
            }
        }

        #endregion

        #region Formatting

        private string FormatEventForConsole(LoggedEvent evt)
        {
            StringBuilder sb = new StringBuilder();
            sb.Append($"[Analytics] {evt.timestamp:HH:mm:ss} - {evt.eventName}");
            
            if (evt.parameters.Count > 0)
            {
                sb.Append(" { ");
                sb.Append(string.Join(", ", evt.parameters.Select(kvp => $"{kvp.Key}={kvp.Value}")));
                sb.Append(" }");
            }

            return sb.ToString();
        }

        private string FormatEventForFile(LoggedEvent evt)
        {
            switch (logFormat)
            {
                case LogFormat.JSON:
                    return FormatAsJSON(evt);
                
                case LogFormat.CSV:
                    return FormatAsCSV(evt, ',');
                
                case LogFormat.TSV:
                    return FormatAsCSV(evt, '	');
                
                default:
                    return FormatAsJSON(evt);
            }
        }

        private string FormatAsJSON(LoggedEvent evt)
        {
            StringBuilder sb = new StringBuilder();
            sb.Append("{");
            sb.Append($"\"timestamp\":\"{evt.timestamp:o}\",");
            sb.Append($"\"sessionId\":\"{evt.sessionId}\",");
            sb.Append($"\"eventName\":\"{evt.eventName}\"");

            if (evt.parameters.Count > 0)
            {
                sb.Append(",\"parameters\":{");
                var paramList = evt.parameters.Select(kvp => 
                {
                    string value = kvp.Value is string ? $"\"{kvp.Value}\"" : kvp.Value.ToString();
                    return $"\"{kvp.Key}\":{value}";
                });
                sb.Append(string.Join(",", paramList));
                sb.Append("}");
            }

            sb.Append("}");
            return sb.ToString();
        }

        private string FormatAsCSV(LoggedEvent evt, char delimiter)
        {
            List<string> fields = new List<string>
            {
                evt.timestamp.ToString("o"),
                evt.sessionId,
                EscapeCSVField(evt.eventName)
            };

            // Add parameter count and JSON-encoded parameters
            fields.Add(evt.parameters.Count.ToString());
            if (evt.parameters.Count > 0)
            {
                string paramsJson = FormatAsJSON(evt);
                fields.Add(EscapeCSVField(paramsJson));
            }
            else
            {
                fields.Add("");
            }

            return string.Join(delimiter.ToString(), fields);
        }

        private void WriteCSVHeader()
        {
            try
            {
                char delimiter = logFormat == LogFormat.TSV ? '	' : ',';
                string header = string.Join(delimiter.ToString(), 
                    new[] { "Timestamp", "SessionId", "EventName", "ParamCount", "Parameters" });
                
                File.WriteAllText(currentLogFilePath, header + Environment.NewLine, Encoding.UTF8);
            }
            catch (Exception ex)
            {
                Debug.LogError($"[EventLogger] Error writing CSV header: {ex.Message}");
            }
        }

        private string EscapeCSVField(string field)
        {
            if (field.Contains(",") || field.Contains(""") || field.Contains("
"))
            {
                return $""{field.Replace(""", """")}"";
            }
            return field;
        }

        #endregion

        #region Search and Query

        /// <summary>
        /// Search logged events (requires loading from file)
        /// </summary>
        public List<LoggedEvent> SearchEvents(string eventName = null, DateTime? fromTime = null, DateTime? toTime = null)
        {
            List<LoggedEvent> results = new List<LoggedEvent>();

            // Search current buffer
            results.AddRange(eventBuffer.Where(evt => 
                (eventName == null || evt.eventName == eventName) &&
                (!fromTime.HasValue || evt.timestamp >= fromTime.Value) &&
                (!toTime.HasValue || evt.timestamp <= toTime.Value)
            ));

            return results;
        }

        /// <summary>
        /// Get event count by type
        /// </summary>
        public Dictionary<string, int> GetEventCounts()
        {
            return eventBuffer.GroupBy(e => e.eventName)
                .ToDictionary(g => g.Key, g => g.Count());
        }

        #endregion

        #region Utility

        private string GetSessionId()
        {
            // Get or create session ID
            if (!PlayerPrefs.HasKey("Analytics_SessionId"))
            {
                PlayerPrefs.SetString("Analytics_SessionId", Guid.NewGuid().ToString());
                PlayerPrefs.Save();
            }
            return PlayerPrefs.GetString("Analytics_SessionId");
        }

        /// <summary>
        /// Export logs to a specific path
        /// </summary>
        public string ExportLogs(string exportPath = null)
        {
            FlushBuffer();

            if (exportPath == null)
            {
                exportPath = Path.Combine(Application.persistentDataPath, $"export_{DateTime.UtcNow:yyyyMMdd_HHmmss}.json");
            }

            try
            {
                if (File.Exists(currentLogFilePath))
                {
                    File.Copy(currentLogFilePath, exportPath, true);
                    Debug.Log($"[EventLogger] Exported logs to: {exportPath}");
                    return exportPath;
                }
            }
            catch (Exception ex)
            {
                Debug.LogError($"[EventLogger] Export failed: {ex.Message}");
            }

            return null;
        }

        /// <summary>
        /// Clear all logs
        /// </summary>
        public void ClearLogs()
        {
            eventBuffer.Clear();

            try
            {
                string logPath = Path.Combine(Application.persistentDataPath, logDirectory);
                if (Directory.Exists(logPath))
                {
                    Directory.Delete(logPath, true);
                }
                InitializeLogFile();
                Debug.Log("[EventLogger] Cleared all logs");
            }
            catch (Exception ex)
            {
                Debug.LogError($"[EventLogger] Error clearing logs: {ex.Message}");
            }
        }

        #endregion

        [Serializable]
        public class LoggedEvent
        {
            public string eventName;
            public Dictionary<string, object> parameters;
            public DateTime timestamp;
            public string sessionId;
        }
    }
}