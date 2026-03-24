using System;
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
                    Debug.LogError($"[EventBus] Exception in {typeof(T).Name} handler: {ex.Message}\n{ex.StackTrace}");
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
}