using UnityEngine;
using System;
using System.Collections.Generic;

/// <summary>
/// Service Locator pattern for Unity
/// </summary>
public class ServiceLocator
{
    private static ServiceLocator instance;
    private Dictionary<Type, object> services = new Dictionary<Type, object>();
    
    public static ServiceLocator Instance
    {
        get
        {
            if (instance == null)
                instance = new ServiceLocator();
            return instance;
        }
    }
    
    public void RegisterService<T>(T service)
    {
        Type type = typeof(T);
        
        if (services.ContainsKey(type))
        {
            Debug.LogWarning($"Service {type.Name} already registered. Replacing...");
            services[type] = service;
        }
        else
        {
            services.Add(type, service);
            Debug.Log($"Service {type.Name} registered");
        }
    }
    
    public T GetService<T>()
    {
        Type type = typeof(T);
        
        if (services.ContainsKey(type))
        {
            return (T)services[type];
        }
        
        Debug.LogError($"Service {type.Name} not found!");
        return default(T);
    }
    
    public bool HasService<T>()
    {
        return services.ContainsKey(typeof(T));
    }
    
    public void UnregisterService<T>()
    {
        Type type = typeof(T);
        
        if (services.ContainsKey(type))
        {
            services.Remove(type);
            Debug.Log($"Service {type.Name} unregistered");
        }
    }
    
    public void Clear()
    {
        services.Clear();
    }
}

/// <summary>
/// Example Services
/// </summary>
public interface IAudioService
{
    void PlaySound(string soundName);
}

public class AudioService : IAudioService
{
    public void PlaySound(string soundName)
    {
        Debug.Log($"Playing sound: {soundName}");
    }
}

public interface IAnalyticsService
{
    void TrackEvent(string eventName);
}

public class AnalyticsService : IAnalyticsService
{
    public void TrackEvent(string eventName)
    {
        Debug.Log($"Tracking event: {eventName}");
    }
}

/// <summary>
/// Example Usage
/// </summary>
public class ServiceLocatorExample : MonoBehaviour
{
    void Start()
    {
        // Register services
        ServiceLocator.Instance.RegisterService<IAudioService>(new AudioService());
        ServiceLocator.Instance.RegisterService<IAnalyticsService>(new AnalyticsService());
        
        // Use services
        var audio = ServiceLocator.Instance.GetService<IAudioService>();
        audio.PlaySound("Explosion");
        
        var analytics = ServiceLocator.Instance.GetService<IAnalyticsService>();
        analytics.TrackEvent("GameStarted");
    }
}
