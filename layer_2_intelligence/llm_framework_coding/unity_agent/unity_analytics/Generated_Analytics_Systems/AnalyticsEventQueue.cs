using UnityEngine;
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
}