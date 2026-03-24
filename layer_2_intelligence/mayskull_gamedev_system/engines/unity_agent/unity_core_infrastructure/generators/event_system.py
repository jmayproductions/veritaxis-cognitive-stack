"""
Event System Generator
Generates event bus, event queue, and event logging systems for Unity
"""

class EventSystemGenerator:
    """Generates comprehensive event system infrastructure for Unity projects"""
    
    def __init__(self):
        self.namespace = "CoreInfrastructure.Events"
    
    def generate_event_bus(self) -> str:
        """
        Generates a type-safe global event bus system
        Supports subscribe, unsubscribe, publish with typed events
        """
        return '''using System;
using System.Collections.Generic;
using UnityEngine;

namespace CoreInfrastructure.Events
{
    /// <summary>
    /// Global event bus for decoupled communication between systems.
    /// Thread-safe, type-safe event publishing and subscription.
    /// Usage:
    ///   EventBus<PlayerDiedEvent>.Subscribe(OnPlayerDied);
    ///   EventBus<PlayerDiedEvent>.Publish(new PlayerDiedEvent(player));
    ///   EventBus<PlayerDiedEvent>.Unsubscribe(OnPlayerDied);
    /// </summary>
    public static class EventBus<T> where T : IEvent
    {
        private static readonly HashSet<Action<T>> subscribers = new HashSet<Action<T>>();
        private static readonly object lockObject = new object();
        
        /// <summary>
        /// Subscribe to events of type T.
        /// </summary>
        /// <param name="handler">Callback invoked when event is published</param>
        public static void Subscribe(Action<T> handler)
        {
            if (handler == null)
            {
                Debug.LogError($"[EventBus] Attempted to subscribe null handler for {typeof(T).Name}");
                return;
            }
            
            lock (lockObject)
            {
                if (subscribers.Add(handler))
                {
                    Debug.Log($"[EventBus] Subscribed to {typeof(T).Name}. Total subscribers: {subscribers.Count}");
                }
            }
        }
        
        /// <summary>
        /// Unsubscribe from events of type T.
        /// </summary>
        /// <param name="handler">Handler to remove</param>
        public static void Unsubscribe(Action<T> handler)
        {
            if (handler == null) return;
            
            lock (lockObject)
            {
                if (subscribers.Remove(handler))
                {
                    Debug.Log($"[EventBus] Unsubscribed from {typeof(T).Name}. Remaining subscribers: {subscribers.Count}");
                }
            }
        }
        
        /// <summary>
        /// Publish an event to all subscribers.
        /// Exceptions in handlers are caught and logged.
        /// </summary>
        /// <param name="evt">Event data to publish</param>
        public static void Publish(T evt)
        {
            if (evt == null)
            {
                Debug.LogError($"[EventBus] Attempted to publish null event of type {typeof(T).Name}");
                return;
            }
            
            Action<T>[] handlersCopy;
            lock (lockObject)
            {
                if (subscribers.Count == 0) return;
                handlersCopy = new Action<T>[subscribers.Count];
                subscribers.CopyTo(handlersCopy);
            }
            
            foreach (var handler in handlersCopy)
            {
                try
                {
                    handler?.Invoke(evt);
                }
                catch (Exception ex)
                {
                    Debug.LogError($"[EventBus] Exception in {typeof(T).Name} handler: {ex.Message}\\n{ex.StackTrace}");
                }
            }
        }
        
        /// <summary>
        /// Clear all subscribers. Use with caution - typically for cleanup or testing.
        /// </summary>
        public static void Clear()
        {
            lock (lockObject)
            {
                int count = subscribers.Count;
                subscribers.Clear();
                Debug.LogWarning($"[EventBus] Cleared all {count} subscribers for {typeof(T).Name}");
            }
        }
        
        /// <summary>
        /// Get current subscriber count for monitoring/debugging.
        /// </summary>
        public static int SubscriberCount
        {
            get
            {
                lock (lockObject)
                {
                    return subscribers.Count;
                }
            }
        }
    }
    
    /// <summary>
    /// Base interface for all events. Use for type constraints.
    /// </summary>
    public interface IEvent
    {
        /// <summary>Timestamp when event was created</summary>
        DateTime Timestamp { get; }
    }
    
    /// <summary>
    /// Base class for events with automatic timestamp.
    /// </summary>
    public abstract class BaseEvent : IEvent
    {
        public DateTime Timestamp { get; private set; }
        
        protected BaseEvent()
        {
            Timestamp = DateTime.UtcNow;
        }
    }
    
    // Example event types for common scenarios
    
    /// <summary>
    /// Example: Player health changed event
    /// </summary>
    public class HealthChangedEvent : BaseEvent
    {
        public GameObject Entity { get; }
        public float OldHealth { get; }
        public float NewHealth { get; }
        public float MaxHealth { get; }
        public GameObject Source { get; }
        
        public HealthChangedEvent(GameObject entity, float oldHealth, float newHealth, float maxHealth, GameObject source = null)
        {
            Entity = entity;
            OldHealth = oldHealth;
            NewHealth = newHealth;
            MaxHealth = maxHealth;
            Source = source;
        }
    }
    
    /// <summary>
    /// Example: Game state changed event
    /// </summary>
    public class GameStateChangedEvent : BaseEvent
    {
        public enum State { MainMenu, Loading, Playing, Paused, GameOver }
        
        public State OldState { get; }
        public State NewState { get; }
        
        public GameStateChangedEvent(State oldState, State newState)
        {
            OldState = oldState;
            NewState = newState;
        }
    }
}'''
    
    def generate_event_queue(self) -> str:
        """
        Generates queued event processing system
        Supports batch processing, priority, and delayed events
        """
        return '''using System;
using System.Collections.Generic;
using UnityEngine;

namespace CoreInfrastructure.Events
{
    /// <summary>
    /// Queued event processing system for controlled event execution.
    /// Allows batch processing, priority ordering, and delayed events.
    /// Useful for performance-sensitive scenarios where immediate event processing is not desired.
    /// </summary>
    public class EventQueue : MonoBehaviour
    {
        private class QueuedEvent
        {
            public IEvent Event;
            public Action<IEvent> Handler;
            public int Priority;
            public float ExecuteAfterTime;
            
            public QueuedEvent(IEvent evt, Action<IEvent> handler, int priority = 0, float delay = 0f)
            {
                Event = evt;
                Handler = handler;
                Priority = priority;
                ExecuteAfterTime = Time.time + delay;
            }
        }
        
        private static EventQueue instance;
        public static EventQueue Instance
        {
            get
            {
                if (instance == null)
                {
                    var go = new GameObject("[EventQueue]");
                    instance = go.AddComponent<EventQueue>();
                    DontDestroyOnLoad(go);
                }
                return instance;
            }
        }
        
        private readonly List<QueuedEvent> eventQueue = new List<QueuedEvent>();
        private readonly object queueLock = new object();
        
        [Header("Processing Settings")]
        [Tooltip("Maximum events to process per frame (0 = unlimited)")]
        [SerializeField] private int maxEventsPerFrame = 10;
        
        [Tooltip("Process events every N frames (1 = every frame)")]
        [SerializeField] private int processEveryNFrames = 1;
        
        private int frameCounter = 0;
        
        [Header("Statistics")]
        [SerializeField] private int queuedEventCount = 0;
        [SerializeField] private int processedEventCount = 0;
        [SerializeField] private int droppedEventCount = 0;
        
        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }
            instance = this;
            DontDestroyOnLoad(gameObject);
        }
        
        private void Update()
        {
            frameCounter++;
            if (frameCounter % processEveryNFrames != 0) return;
            
            ProcessQueue();
        }
        
        /// <summary>
        /// Enqueue an event for later processing.
        /// </summary>
        /// <param name="evt">Event to queue</param>
        /// <param name="handler">Handler to invoke when processed</param>
        /// <param name="priority">Higher priority events are processed first (default: 0)</param>
        /// <param name="delay">Delay in seconds before event can be processed (default: 0)</param>
        public void Enqueue(IEvent evt, Action<IEvent> handler, int priority = 0, float delay = 0f)
        {
            if (evt == null || handler == null)
            {
                Debug.LogError("[EventQueue] Cannot enqueue null event or handler");
                droppedEventCount++;
                return;
            }
            
            lock (queueLock)
            {
                var queuedEvent = new QueuedEvent(evt, handler, priority, delay);
                eventQueue.Add(queuedEvent);
                queuedEventCount = eventQueue.Count;
            }
        }
        
        /// <summary>
        /// Enqueue a typed event with automatic handler lookup.
        /// </summary>
        public void Enqueue<T>(T evt, int priority = 0, float delay = 0f) where T : IEvent
        {
            Enqueue(evt, e => EventBus<T>.Publish((T)e), priority, delay);
        }
        
        /// <summary>
        /// Process queued events based on priority and timing.
        /// </summary>
        private void ProcessQueue()
        {
            if (eventQueue.Count == 0) return;
            
            List<QueuedEvent> eventsToProcess;
            lock (queueLock)
            {
                // Sort by priority (descending) then by execute time (ascending)
                eventQueue.Sort((a, b) =>
                {
                    int priorityCompare = b.Priority.CompareTo(a.Priority);
                    if (priorityCompare != 0) return priorityCompare;
                    return a.ExecuteAfterTime.CompareTo(b.ExecuteAfterTime);
                });
                
                // Get events ready to process
                float currentTime = Time.time;
                eventsToProcess = new List<QueuedEvent>();
                
                int processCount = maxEventsPerFrame > 0 ? maxEventsPerFrame : eventQueue.Count;
                
                for (int i = eventQueue.Count - 1; i >= 0 && eventsToProcess.Count < processCount; i--)
                {
                    if (eventQueue[i].ExecuteAfterTime <= currentTime)
                    {
                        eventsToProcess.Add(eventQueue[i]);
                        eventQueue.RemoveAt(i);
                    }
                }
                
                queuedEventCount = eventQueue.Count;
            }
            
            // Process events outside lock
            foreach (var queuedEvent in eventsToProcess)
            {
                try
                {
                    queuedEvent.Handler?.Invoke(queuedEvent.Event);
                    processedEventCount++;
                }
                catch (Exception ex)
                {
                    Debug.LogError($"[EventQueue] Exception processing event {queuedEvent.Event.GetType().Name}: {ex.Message}\\n{ex.StackTrace}");
                    droppedEventCount++;
                }
            }
        }
        
        /// <summary>
        /// Clear all queued events.
        /// </summary>
        public void Clear()
        {
            lock (queueLock)
            {
                int count = eventQueue.Count;
                eventQueue.Clear();
                queuedEventCount = 0;
                Debug.LogWarning($"[EventQueue] Cleared {count} queued events");
            }
        }
        
        /// <summary>
        /// Get current queue statistics.
        /// </summary>
        public (int queued, int processed, int dropped) GetStatistics()
        {
            return (queuedEventCount, processedEventCount, droppedEventCount);
        }
        
        private void OnDestroy()
        {
            if (instance == this)
            {
                instance = null;
            }
        }
    }
}'''
    
    def generate_event_logger(self) -> str:
        """
        Generates event debugging and replay system
        Records, replays, and filters events for debugging
        """
        return '''using System;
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
}'''
    
    def generate(self, output_dir: str) -> dict:
        """Generate all event system files"""
        import os
        
        results = {
            'EventBus': os.path.join(output_dir, 'EventBus.cs'),
            'EventQueue': os.path.join(output_dir, 'EventQueue.cs'),
            'EventLogger': os.path.join(output_dir, 'EventLogger.cs')
        }
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate EventBus
        with open(results['EventBus'], 'w', encoding='utf-8') as f:
            f.write(self.generate_event_bus())
        
        # Generate EventQueue
        with open(results['EventQueue'], 'w', encoding='utf-8') as f:
            f.write(self.generate_event_queue())
        
        # Generate EventLogger
        with open(results['EventLogger'], 'w', encoding='utf-8') as f:
            f.write(self.generate_event_logger())
        
        return results
