using UnityEngine;
using System;
using System.Collections.Generic;

/// <summary>
/// Observer pattern implementation with Unity events
/// </summary>
public class GameEventSystem : MonoBehaviour
{
    public static GameEventSystem Instance { get; private set; }
    
    private Dictionary<string, Action<object>> events = new Dictionary<string, Action<object>>();
    
    void Awake()
    {
        if (Instance == null)
            Instance = this;
        else
            Destroy(gameObject);
    }
    
    public void Subscribe(string eventName, Action<object> listener)
    {
        if (events.ContainsKey(eventName))
        {
            events[eventName] += listener;
        }
        else
        {
            events[eventName] = listener;
        }
    }
    
    public void Unsubscribe(string eventName, Action<object> listener)
    {
        if (events.ContainsKey(eventName))
        {
            events[eventName] -= listener;
        }
    }
    
    public void TriggerEvent(string eventName, object data = null)
    {
        if (events.ContainsKey(eventName))
        {
            events[eventName]?.Invoke(data);
        }
    }
}

/// <summary>
/// Generic typed event system
/// </summary>
public class TypedEventSystem
{
    private static Dictionary<Type, Delegate> eventDictionary = new Dictionary<Type, Delegate>();
    
    public static void Subscribe<T>(Action<T> listener)
    {
        Type eventType = typeof(T);
        
        if (eventDictionary.ContainsKey(eventType))
        {
            eventDictionary[eventType] = (Action<T>)eventDictionary[eventType] + listener;
        }
        else
        {
            eventDictionary[eventType] = listener;
        }
    }
    
    public static void Unsubscribe<T>(Action<T> listener)
    {
        Type eventType = typeof(T);
        
        if (eventDictionary.ContainsKey(eventType))
        {
            eventDictionary[eventType] = (Action<T>)eventDictionary[eventType] - listener;
        }
    }
    
    public static void Publish<T>(T eventData)
    {
        Type eventType = typeof(T);
        
        if (eventDictionary.ContainsKey(eventType))
        {
            ((Action<T>)eventDictionary[eventType])?.Invoke(eventData);
        }
    }
}

/// <summary>
/// Example: Game Events
/// </summary>
public class PlayerDiedEvent
{
    public string playerName;
    public Vector3 deathPosition;
}

public class ScoreChangedEvent
{
    public int newScore;
    public int delta;
}

public class PlayerController : MonoBehaviour
{
    void Start()
    {
        TypedEventSystem.Subscribe<PlayerDiedEvent>(OnPlayerDied);
        TypedEventSystem.Subscribe<ScoreChangedEvent>(OnScoreChanged);
    }
    
    void OnDestroy()
    {
        TypedEventSystem.Unsubscribe<PlayerDiedEvent>(OnPlayerDied);
        TypedEventSystem.Unsubscribe<ScoreChangedEvent>(OnScoreChanged);
    }
    
    void OnPlayerDied(PlayerDiedEvent evt)
    {
        Debug.Log($"Player {evt.playerName} died at {evt.deathPosition}");
    }
    
    void OnScoreChanged(ScoreChangedEvent evt)
    {
        Debug.Log($"Score changed: {evt.newScore} ({evt.delta:+0;-0})");
    }
}
