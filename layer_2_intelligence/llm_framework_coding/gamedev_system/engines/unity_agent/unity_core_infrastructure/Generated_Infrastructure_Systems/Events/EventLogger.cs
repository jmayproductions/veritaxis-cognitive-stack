using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace CoreInfrastructure.Events
{
    /// <summary>
    /// Event logging and replay system for debugging and testing.
    /// Records all events, allows filtering, and can replay event sequences.
    /// Useful for debugging complex event chains and reproducing issues.
    /// </summary>
    public class EventLogger : MonoBehaviour
    {
        [Serializable]
        public class EventRecord
        {
            public string EventType;
            public DateTime Timestamp;
            public string EventData;
            public int FrameNumber;
            public float TimeInSession;
            
            public EventRecord(IEvent evt, int frame, float sessionTime)
            {
                EventType = evt.GetType().Name;
                Timestamp = evt.Timestamp;
                EventData = JsonUtility.ToJson(evt);
                FrameNumber = frame;
                TimeInSession = sessionTime;
            }
            
            public override string ToString()
            {
                return $"[Frame {FrameNumber}] {EventType} at {TimeInSession:F2}s";
            }
        }
        
        private static EventLogger instance;
        public static EventLogger Instance
        {
            get
            {
                if (instance == null)
                {
                    var go = new GameObject("[EventLogger]");
                    instance = go.AddComponent<EventLogger>();
                    DontDestroyOnLoad(go);
                }
                return instance;
            }
        }
        
        [Header("Logging Settings")]
        [Tooltip("Enable event recording")]
        [SerializeField] private bool recordEvents = true;
        
        [Tooltip("Maximum events to keep in memory (0 = unlimited)")]
        [SerializeField] private int maxRecordedEvents = 1000;
        
        [Tooltip("Log events to Unity console")]
        [SerializeField] private bool logToConsole = false;
        
        [Header("Filter Settings")]
        [SerializeField] private List<string> eventTypeFilter = new List<string>();
        [SerializeField] private bool filterIsWhitelist = true; // true = whitelist, false = blacklist
        
        private readonly List<EventRecord> eventHistory = new List<EventRecord>();
        private readonly object historyLock = new object();
        private float sessionStartTime;
        
        [Header("Statistics")]
        [SerializeField] private int totalEventsRecorded = 0;
        [SerializeField] private int eventsInMemory = 0;
        
        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }
            instance = this;
            DontDestroyOnLoad(gameObject);
            sessionStartTime = Time.time;
        }
        
        /// <summary>
        /// Record an event to the log.
        /// </summary>
        public void RecordEvent<T>(T evt) where T : IEvent
        {
            if (!recordEvents || evt == null) return;
            
            string eventType = typeof(T).Name;
            
            // Apply filter
            if (eventTypeFilter.Count > 0)
            {
                bool isInFilter = eventTypeFilter.Contains(eventType);
                bool shouldRecord = filterIsWhitelist ? isInFilter : !isInFilter;
                if (!shouldRecord) return;
            }
            
            var record = new EventRecord(evt, Time.frameCount, Time.time - sessionStartTime);
            
            lock (historyLock)
            {
                eventHistory.Add(record);
                totalEventsRecorded++;
                
                // Enforce max size
                if (maxRecordedEvents > 0 && eventHistory.Count > maxRecordedEvents)
                {
                    eventHistory.RemoveAt(0);
                }
                
                eventsInMemory = eventHistory.Count;
            }
            
            if (logToConsole)
            {
                Debug.Log($"[EventLogger] {record}");
            }
        }
        
        /// <summary>
        /// Subscribe to an event type and automatically record it.
        /// </summary>
        public void RecordEventType<T>() where T : IEvent
        {
            EventBus<T>.Subscribe(evt => RecordEvent(evt));
        }
        
        /// <summary>
        /// Get all recorded events, optionally filtered.
        /// </summary>
        public List<EventRecord> GetEvents(Func<EventRecord, bool> filter = null)
        {
            lock (historyLock)
            {
                if (filter == null)
                {
                    return new List<EventRecord>(eventHistory);
                }
                return eventHistory.Where(filter).ToList();
            }
        }
        
        /// <summary>
        /// Get events of a specific type.
        /// </summary>
        public List<EventRecord> GetEventsByType(string eventType)
        {
            return GetEvents(e => e.EventType == eventType);
        }
        
        /// <summary>
        /// Get events within a time range.
        /// </summary>
        public List<EventRecord> GetEventsByTimeRange(float startTime, float endTime)
        {
            return GetEvents(e => e.TimeInSession >= startTime && e.TimeInSession <= endTime);
        }
        
        /// <summary>
        /// Get events within a frame range.
        /// </summary>
        public List<EventRecord> GetEventsByFrameRange(int startFrame, int endFrame)
        {
            return GetEvents(e => e.FrameNumber >= startFrame && e.FrameNumber <= endFrame);
        }
        
        /// <summary>
        /// Clear all recorded events.
        /// </summary>
        public void Clear()
        {
            lock (historyLock)
            {
                int count = eventHistory.Count;
                eventHistory.Clear();
                eventsInMemory = 0;
                Debug.Log($"[EventLogger] Cleared {count} event records");
            }
        }
        
        /// <summary>
        /// Export events to JSON string for external analysis.
        /// </summary>
        public string ExportToJson()
        {
            lock (historyLock)
            {
                return JsonUtility.ToJson(new { events = eventHistory }, true);
            }
        }
        
        /// <summary>
        /// Print event history to console.
        /// </summary>
        public void PrintHistory(int maxEvents = 100)
        {
            var events = GetEvents();
            int count = Mathf.Min(maxEvents, events.Count);
            
            Debug.Log($"[EventLogger] Showing last {count} of {events.Count} events:");
            for (int i = events.Count - count; i < events.Count; i++)
            {
                Debug.Log(events[i]);
            }
        }
        
        /// <summary>
        /// Add event type to filter.
        /// </summary>
        public void AddToFilter(string eventType)
        {
            if (!eventTypeFilter.Contains(eventType))
            {
                eventTypeFilter.Add(eventType);
            }
        }
        
        /// <summary>
        /// Remove event type from filter.
        /// </summary>
        public void RemoveFromFilter(string eventType)
        {
            eventTypeFilter.Remove(eventType);
        }
        
        private void OnDestroy()
        {
            if (instance == this)
            {
                instance = null;
            }
        }
    }
}