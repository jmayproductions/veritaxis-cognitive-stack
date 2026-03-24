"""
Event Logger Generator
Generates event logging and queuing systems for Unity analytics.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class EventLoggerGenerator:
    """Generates event logging systems."""
    
    def __init__(self):
        self.systems = {
            'EventLogger': self.generate_event_logger,
            'AnalyticsEventQueue': self.generate_analytics_event_queue,
            'EventValidator': self.generate_event_validator
        }
    
    def generate_all(self, output_dir: Path) -> list:
        """Generate all event logger systems."""
        generated = []
        for name, generator_func in self.systems.items():
            content = generator_func()
            file_path = output_dir / f"{name}.cs"
            file_path.write_text(content, encoding='utf-8')
            generated.append(file_path)
        return generated
    
    def generate_event_logger(self) -> str:
        """Generate event logger for file/console output."""
        return '''using UnityEngine;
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
                    return FormatAsCSV(evt, '\t');
                
                default:
                    return FormatAsJSON(evt);
            }
        }

        private string FormatAsJSON(LoggedEvent evt)
        {
            StringBuilder sb = new StringBuilder();
            sb.Append("{");
            sb.Append($"\\"timestamp\\":\\"{evt.timestamp:o}\\",");
            sb.Append($"\\"sessionId\\":\\"{evt.sessionId}\\",");
            sb.Append($"\\"eventName\\":\\"{evt.eventName}\\"");

            if (evt.parameters.Count > 0)
            {
                sb.Append(",\\"parameters\\":{");
                var paramList = evt.parameters.Select(kvp => 
                {
                    string value = kvp.Value is string ? $"\\"{kvp.Value}\\"" : kvp.Value.ToString();
                    return $"\\"{kvp.Key}\\":{value}";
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
                char delimiter = logFormat == LogFormat.TSV ? '\t' : ',';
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
            if (field.Contains(",") || field.Contains("\"") || field.Contains("\n"))
            {
                return $"\"{field.Replace("\"", "\"\"")}\"";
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
}'''

    def generate_analytics_event_queue(self) -> str:
        """Generate event queue with retry logic and offline support."""
        return '''using UnityEngine;
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Event queue for batching and offline support
    /// Features: Retry logic, exponential backoff, batch sending, offline persistence
    /// Automatically queues events when offline and sends when connection restored
    /// </summary>
    public class AnalyticsEventQueue : MonoBehaviour
    {
        [Header("Configuration")]
        [SerializeField] private bool enableQueue = true;
        [SerializeField] private int maxQueueSize = 1000;
        [SerializeField] private int batchSize = 10;
        [SerializeField] private float sendInterval = 30f; // seconds

        [Header("Retry Settings")]
        [SerializeField] private bool enableRetry = true;
        [SerializeField] private int maxRetries = 3;
        [SerializeField] private float initialRetryDelay = 1f;
        [SerializeField] private float maxRetryDelay = 60f;
        [SerializeField] private bool useExponentialBackoff = true;

        [Header("Offline Support")]
        [SerializeField] private bool persistQueueToDisk = true;
        [SerializeField] private string queueFilePath = "analytics_queue.json";

        private Queue<QueuedEvent> eventQueue = new Queue<QueuedEvent>();
        private bool isSending = false;
        private bool isOnline = true;
        private Coroutine sendCoroutine;
        private object queueLock = new object();

        private void Start()
        {
            if (enableQueue)
            {
                LoadQueueFromDisk();
                sendCoroutine = StartCoroutine(SendQueuePeriodically());
                
                // Monitor connection status
                StartCoroutine(MonitorConnectionStatus());
            }
        }

        private void OnApplicationPause(bool pauseStatus)
        {
            if (pauseStatus && persistQueueToDisk)
            {
                SaveQueueToDisk();
            }
        }

        private void OnApplicationQuit()
        {
            if (persistQueueToDisk)
            {
                SaveQueueToDisk();
            }
        }

        #region Queue Management

        /// <summary>
        /// Enqueue an event for sending
        /// </summary>
        public void EnqueueEvent(string eventName, Dictionary<string, object> parameters)
        {
            if (!enableQueue) return;

            lock (queueLock)
            {
                // Check queue size limit
                if (eventQueue.Count >= maxQueueSize)
                {
                    Debug.LogWarning($"[EventQueue] Queue full ({maxQueueSize}), dropping oldest event");
                    eventQueue.Dequeue();
                }

                var queuedEvent = new QueuedEvent
                {
                    eventName = eventName,
                    parameters = parameters,
                    timestamp = DateTime.UtcNow,
                    retryCount = 0
                };

                eventQueue.Enqueue(queuedEvent);

                // Try to send immediately if online and not currently sending
                if (isOnline && !isSending && eventQueue.Count >= batchSize)
                {
                    StartCoroutine(SendBatch());
                }
            }
        }

        /// <summary>
        /// Get current queue size
        /// </summary>
        public int GetQueueSize()
        {
            lock (queueLock)
            {
                return eventQueue.Count;
            }
        }

        /// <summary>
        /// Clear the queue
        /// </summary>
        public void ClearQueue()
        {
            lock (queueLock)
            {
                eventQueue.Clear();
                Debug.Log("[EventQueue] Queue cleared");
            }
        }

        #endregion

        #region Sending

        private IEnumerator SendQueuePeriodically()
        {
            while (enableQueue)
            {
                yield return new WaitForSeconds(sendInterval);

                if (isOnline && eventQueue.Count > 0)
                {
                    yield return StartCoroutine(SendBatch());
                }
            }
        }

        private IEnumerator SendBatch()
        {
            if (isSending) yield break;
            
            isSending = true;

            List<QueuedEvent> batch = new List<QueuedEvent>();

            lock (queueLock)
            {
                int count = Mathf.Min(batchSize, eventQueue.Count);
                for (int i = 0; i < count; i++)
                {
                    batch.Add(eventQueue.Dequeue());
                }
            }

            if (batch.Count == 0)
            {
                isSending = false;
                yield break;
            }

            Debug.Log($"[EventQueue] Sending batch of {batch.Count} events");

            // Try to send batch
            bool success = false;
            foreach (var evt in batch)
            {
                success = yield return StartCoroutine(SendEvent(evt));

                if (!success && enableRetry)
                {
                    yield return StartCoroutine(RetryEvent(evt));
                }
            }

            isSending = false;
        }

        private IEnumerator SendEvent(QueuedEvent evt)
        {
            // Simulate network request
            // In production, this would send to your analytics backend
            yield return new WaitForSeconds(0.1f);

            // Simulate success/failure
            bool success = UnityEngine.Random.value > 0.1f; // 90% success rate

            if (success)
            {
                Debug.Log($"[EventQueue] Sent event: {evt.eventName}");
                
                // Track via AnalyticsManager
                if (AnalyticsManager.Instance != null)
                {
                    AnalyticsManager.Instance.TrackEvent(evt.eventName, evt.parameters);
                }
            }
            else
            {
                Debug.LogWarning($"[EventQueue] Failed to send event: {evt.eventName}");
            }

            yield return success;
        }

        private IEnumerator RetryEvent(QueuedEvent evt)
        {
            evt.retryCount++;

            if (evt.retryCount >= maxRetries)
            {
                Debug.LogError($"[EventQueue] Max retries reached for event: {evt.eventName}");
                yield break;
            }

            // Calculate retry delay
            float delay = CalculateRetryDelay(evt.retryCount);
            Debug.Log($"[EventQueue] Retrying event {evt.eventName} in {delay}s (attempt {evt.retryCount})");

            yield return new WaitForSeconds(delay);

            // Try sending again
            bool success = false;
            yield return success = StartCoroutine(SendEvent(evt));

            if (!success)
            {
                // Re-queue for another retry
                lock (queueLock)
                {
                    eventQueue.Enqueue(evt);
                }
            }
        }

        private float CalculateRetryDelay(int retryCount)
        {
            if (!useExponentialBackoff)
            {
                return initialRetryDelay;
            }

            float delay = initialRetryDelay * Mathf.Pow(2, retryCount - 1);
            return Mathf.Min(delay, maxRetryDelay);
        }

        #endregion

        #region Connection Monitoring

        private IEnumerator MonitorConnectionStatus()
        {
            while (true)
            {
                yield return new WaitForSeconds(5f);

                bool wasOnline = isOnline;
                isOnline = Application.internetReachability != NetworkReachability.NotReachable;

                if (!wasOnline && isOnline)
                {
                    Debug.Log("[EventQueue] Connection restored, processing queue");
                    if (eventQueue.Count > 0)
                    {
                        StartCoroutine(SendBatch());
                    }
                }
                else if (wasOnline && !isOnline)
                {
                    Debug.Log("[EventQueue] Connection lost, events will be queued");
                }
            }
        }

        #endregion

        #region Persistence

        private void SaveQueueToDisk()
        {
            if (!persistQueueToDisk || eventQueue.Count == 0) return;

            try
            {
                string filePath = System.IO.Path.Combine(Application.persistentDataPath, queueFilePath);
                
                var data = new QueueData
                {
                    events = eventQueue.ToList()
                };

                string json = JsonUtility.ToJson(data, true);
                System.IO.File.WriteAllText(filePath, json);

                Debug.Log($"[EventQueue] Saved {eventQueue.Count} events to disk");
            }
            catch (Exception ex)
            {
                Debug.LogError($"[EventQueue] Error saving queue to disk: {ex.Message}");
            }
        }

        private void LoadQueueFromDisk()
        {
            if (!persistQueueToDisk) return;

            try
            {
                string filePath = System.IO.Path.Combine(Application.persistentDataPath, queueFilePath);
                
                if (System.IO.File.Exists(filePath))
                {
                    string json = System.IO.File.ReadAllText(filePath);
                    var data = JsonUtility.FromJson<QueueData>(json);

                    if (data != null && data.events != null)
                    {
                        foreach (var evt in data.events)
                        {
                            eventQueue.Enqueue(evt);
                        }

                        Debug.Log($"[EventQueue] Loaded {eventQueue.Count} events from disk");

                        // Delete the file after loading
                        System.IO.File.Delete(filePath);
                    }
                }
            }
            catch (Exception ex)
            {
                Debug.LogError($"[EventQueue] Error loading queue from disk: {ex.Message}");
            }
        }

        #endregion

        #region Data Classes

        [Serializable]
        private class QueuedEvent
        {
            public string eventName;
            public Dictionary<string, object> parameters;
            public DateTime timestamp;
            public int retryCount;
        }

        [Serializable]
        private class QueueData
        {
            public List<QueuedEvent> events;
        }

        #endregion

        #region Debug

        /// <summary>
        /// Get queue statistics for debugging
        /// </summary>
        public string GetQueueStats()
        {
            lock (queueLock)
            {
                return $"Queue Size: {eventQueue.Count}/{maxQueueSize}, Online: {isOnline}, Sending: {isSending}";
            }
        }

        #endregion
    }
}'''

    def generate_event_validator(self) -> str:
        """Generate event validation system."""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Validates events before tracking to ensure data quality
    /// Features: Schema validation, sanitization, field limits, PII detection
    /// Example: ValidateEvent("level_start", parameters) returns validation result
    /// </summary>
    public class EventValidator : MonoBehaviour
    {
        [Header("Validation Rules")]
        [SerializeField] private bool enableValidation = true;
        [SerializeField] private bool strictMode = false;
        [SerializeField] private int maxEventNameLength = 100;
        [SerializeField] private int maxParameterCount = 25;
        [SerializeField] private int maxParameterKeyLength = 40;
        [SerializeField] private int maxStringValueLength = 500;

        [Header("Sanitization")]
        [SerializeField] private bool autoSanitize = true;
        [SerializeField] private bool detectPII = true;
        [SerializeField] private bool blockPII = true;

        [Header("Schema Enforcement")]
        [SerializeField] private bool enforceSchema = false;
        [SerializeField] private List<EventSchema> eventSchemas = new List<EventSchema>();

        private Dictionary<string, EventSchema> schemaDict = new Dictionary<string, EventSchema>();
        private HashSet<string> warnedEvents = new HashSet<string>();

        // PII detection patterns
        private static readonly Regex EmailRegex = new Regex(@"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", RegexOptions.Compiled);
        private static readonly Regex PhoneRegex = new Regex(@"(\+\d{1,3}[- ]?)?\d{10,}", RegexOptions.Compiled);
        private static readonly Regex CreditCardRegex = new Regex(@"\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b", RegexOptions.Compiled);
        private static readonly Regex SSNRegex = new Regex(@"\b\d{3}-\d{2}-\d{4}\b", RegexOptions.Compiled);

        private void Start()
        {
            // Build schema dictionary
            foreach (var schema in eventSchemas)
            {
                schemaDict[schema.eventName] = schema;
            }
        }

        #region Validation

        /// <summary>
        /// Validate an event before tracking
        /// </summary>
        public ValidationResult ValidateEvent(string eventName, Dictionary<string, object> parameters)
        {
            if (!enableValidation)
            {
                return new ValidationResult { isValid = true };
            }

            var result = new ValidationResult { isValid = true };

            // Validate event name
            if (!ValidateEventName(eventName, result))
            {
                return result;
            }

            // Validate parameters
            if (parameters != null)
            {
                if (!ValidateParameterCount(parameters, result))
                {
                    return result;
                }

                if (!ValidateParameterKeys(parameters, result))
                {
                    return result;
                }

                if (!ValidateParameterValues(parameters, result))
                {
                    return result;
                }

                // Check for PII
                if (detectPII && DetectPII(parameters, result))
                {
                    if (blockPII)
                    {
                        result.isValid = false;
                        return result;
                    }
                }

                // Validate against schema if enforced
                if (enforceSchema && schemaDict.ContainsKey(eventName))
                {
                    if (!ValidateAgainstSchema(eventName, parameters, result))
                    {
                        return result;
                    }
                }
            }

            return result;
        }

        private bool ValidateEventName(string eventName, ValidationResult result)
        {
            if (string.IsNullOrWhiteSpace(eventName))
            {
                result.isValid = false;
                result.errors.Add("Event name cannot be null or empty");
                return false;
            }

            if (eventName.Length > maxEventNameLength)
            {
                result.isValid = false;
                result.errors.Add($"Event name exceeds maximum length of {maxEventNameLength}");
                return false;
            }

            // Check for valid characters (alphanumeric, underscore, hyphen)
            if (!Regex.IsMatch(eventName, @"^[a-zA-Z0-9_-]+$"))
            {
                if (strictMode)
                {
                    result.isValid = false;
                    result.errors.Add("Event name contains invalid characters");
                    return false;
                }
                else
                {
                    result.warnings.Add("Event name should only contain alphanumeric characters, underscores, and hyphens");
                }
            }

            return true;
        }

        private bool ValidateParameterCount(Dictionary<string, object> parameters, ValidationResult result)
        {
            if (parameters.Count > maxParameterCount)
            {
                result.isValid = false;
                result.errors.Add($"Parameter count ({parameters.Count}) exceeds maximum of {maxParameterCount}");
                return false;
            }

            return true;
        }

        private bool ValidateParameterKeys(Dictionary<string, object> parameters, ValidationResult result)
        {
            foreach (var key in parameters.Keys)
            {
                if (string.IsNullOrWhiteSpace(key))
                {
                    result.isValid = false;
                    result.errors.Add("Parameter key cannot be null or empty");
                    return false;
                }

                if (key.Length > maxParameterKeyLength)
                {
                    result.isValid = false;
                    result.errors.Add($"Parameter key '{key}' exceeds maximum length of {maxParameterKeyLength}");
                    return false;
                }

                // Check for valid characters
                if (!Regex.IsMatch(key, @"^[a-zA-Z0-9_]+$"))
                {
                    if (strictMode)
                    {
                        result.isValid = false;
                        result.errors.Add($"Parameter key '{key}' contains invalid characters");
                        return false;
                    }
                    else
                    {
                        result.warnings.Add($"Parameter key '{key}' should only contain alphanumeric characters and underscores");
                    }
                }
            }

            return true;
        }

        private bool ValidateParameterValues(Dictionary<string, object> parameters, ValidationResult result)
        {
            foreach (var kvp in parameters)
            {
                if (kvp.Value == null)
                {
                    result.warnings.Add($"Parameter '{kvp.Key}' has null value");
                    continue;
                }

                // Check string length
                if (kvp.Value is string strValue)
                {
                    if (strValue.Length > maxStringValueLength)
                    {
                        if (strictMode)
                        {
                            result.isValid = false;
                            result.errors.Add($"String value for '{kvp.Key}' exceeds maximum length of {maxStringValueLength}");
                            return false;
                        }
                        else
                        {
                            result.warnings.Add($"String value for '{kvp.Key}' exceeds recommended length");
                        }
                    }
                }

                // Check for supported types
                if (!IsSupportedType(kvp.Value))
                {
                    result.warnings.Add($"Parameter '{kvp.Key}' has unsupported type: {kvp.Value.GetType().Name}");
                }
            }

            return true;
        }

        private bool ValidateAgainstSchema(string eventName, Dictionary<string, object> parameters, ValidationResult result)
        {
            var schema = schemaDict[eventName];

            // Check required parameters
            foreach (var requiredParam in schema.requiredParameters)
            {
                if (!parameters.ContainsKey(requiredParam))
                {
                    result.isValid = false;
                    result.errors.Add($"Required parameter '{requiredParam}' is missing for event '{eventName}'");
                    return false;
                }
            }

            // Check parameter types
            foreach (var kvp in parameters)
            {
                if (schema.parameterTypes.TryGetValue(kvp.Key, out Type expectedType))
                {
                    if (kvp.Value != null && kvp.Value.GetType() != expectedType)
                    {
                        result.warnings.Add($"Parameter '{kvp.Key}' has incorrect type. Expected {expectedType.Name}, got {kvp.Value.GetType().Name}");
                    }
                }
            }

            return true;
        }

        #endregion

        #region PII Detection

        private bool DetectPII(Dictionary<string, object> parameters, ValidationResult result)
        {
            bool foundPII = false;

            foreach (var kvp in parameters)
            {
                if (kvp.Value is string strValue)
                {
                    if (EmailRegex.IsMatch(strValue))
                    {
                        result.piiDetected.Add($"Email address in '{kvp.Key}'");
                        foundPII = true;
                    }

                    if (PhoneRegex.IsMatch(strValue))
                    {
                        result.piiDetected.Add($"Phone number in '{kvp.Key}'");
                        foundPII = true;
                    }

                    if (CreditCardRegex.IsMatch(strValue))
                    {
                        result.piiDetected.Add($"Credit card number in '{kvp.Key}'");
                        foundPII = true;
                    }

                    if (SSNRegex.IsMatch(strValue))
                    {
                        result.piiDetected.Add($"SSN in '{kvp.Key}'");
                        foundPII = true;
                    }
                }
            }

            if (foundPII)
            {
                result.errors.Add("Personally Identifiable Information (PII) detected");
            }

            return foundPII;
        }

        #endregion

        #region Sanitization

        /// <summary>
        /// Sanitize event parameters
        /// </summary>
        public Dictionary<string, object> SanitizeParameters(Dictionary<string, object> parameters)
        {
            if (!autoSanitize || parameters == null)
            {
                return parameters;
            }

            var sanitized = new Dictionary<string, object>();

            foreach (var kvp in parameters)
            {
                string key = SanitizeKey(kvp.Key);
                object value = SanitizeValue(kvp.Value);

                sanitized[key] = value;
            }

            return sanitized;
        }

        private string SanitizeKey(string key)
        {
            // Remove invalid characters
            key = Regex.Replace(key, @"[^a-zA-Z0-9_]", "_");
            
            // Truncate if too long
            if (key.Length > maxParameterKeyLength)
            {
                key = key.Substring(0, maxParameterKeyLength);
            }

            return key;
        }

        private object SanitizeValue(object value)
        {
            if (value is string strValue)
            {
                // Truncate long strings
                if (strValue.Length > maxStringValueLength)
                {
                    strValue = strValue.Substring(0, maxStringValueLength);
                }

                // Remove PII if detected
                if (detectPII)
                {
                    strValue = EmailRegex.Replace(strValue, "[EMAIL]");
                    strValue = PhoneRegex.Replace(strValue, "[PHONE]");
                    strValue = CreditCardRegex.Replace(strValue, "[CARD]");
                    strValue = SSNRegex.Replace(strValue, "[SSN]");
                }

                return strValue;
            }

            return value;
        }

        #endregion

        #region Schema Definition

        /// <summary>
        /// Add an event schema for validation
        /// </summary>
        public void AddEventSchema(string eventName, List<string> requiredParams, Dictionary<string, Type> paramTypes = null)
        {
            var schema = new EventSchema
            {
                eventName = eventName,
                requiredParameters = requiredParams,
                parameterTypes = paramTypes ?? new Dictionary<string, Type>()
            };

            schemaDict[eventName] = schema;
        }

        #endregion

        #region Utility

        private bool IsSupportedType(object value)
        {
            return value is string || 
                   value is int || 
                   value is long || 
                   value is float || 
                   value is double || 
                   value is bool;
        }

        #endregion

        #region Data Classes

        public class ValidationResult
        {
            public bool isValid = true;
            public List<string> errors = new List<string>();
            public List<string> warnings = new List<string>();
            public List<string> piiDetected = new List<string>();

            public void LogResults(string eventName)
            {
                if (!isValid)
                {
                    Debug.LogError($"[Validator] Event '{eventName}' validation failed:\n{string.Join("\n", errors)}");
                }

                if (warnings.Count > 0)
                {
                    Debug.LogWarning($"[Validator] Event '{eventName}' warnings:\n{string.Join("\n", warnings)}");
                }

                if (piiDetected.Count > 0)
                {
                    Debug.LogError($"[Validator] PII detected in event '{eventName}':\n{string.Join("\n", piiDetected)}");
                }
            }
        }

        [Serializable]
        public class EventSchema
        {
            public string eventName;
            public List<string> requiredParameters = new List<string>();
            public Dictionary<string, Type> parameterTypes = new Dictionary<string, Type>();
        }

        #endregion
    }
}'''
