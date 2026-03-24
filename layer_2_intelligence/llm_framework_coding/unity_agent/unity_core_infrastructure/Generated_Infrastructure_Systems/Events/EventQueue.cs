using System;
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
                    Debug.LogError($"[EventQueue] Exception processing event {queuedEvent.Event.GetType().Name}: {ex.Message}\n{ex.StackTrace}");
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
}