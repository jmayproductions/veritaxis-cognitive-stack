using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Timeline;
using System.Collections.Generic;

/// <summary>
/// Timeline Signal Receiver with event routing
/// </summary>
public class TimelineSignalReceiver : MonoBehaviour, INotificationReceiver
{
    [System.Serializable]
    public class SignalEvent
    {
        public string signalName;
        public UnityEngine.Events.UnityEvent onSignal;
    }
    
    [Header("Signal Events")]
    public List<SignalEvent> signalEvents = new List<SignalEvent>();
    
    [Header("Debug")]
    public bool logSignals = true;
    
    private Dictionary<string, UnityEngine.Events.UnityEvent> signalDictionary;
    
    void Awake()
    {
        InitializeSignalDictionary();
    }
    
    void InitializeSignalDictionary()
    {
        signalDictionary = new Dictionary<string, UnityEngine.Events.UnityEvent>();
        
        foreach (var signalEvent in signalEvents)
        {
            if (!signalDictionary.ContainsKey(signalEvent.signalName))
            {
                signalDictionary.Add(signalEvent.signalName, signalEvent.onSignal);
            }
        }
    }
    
    public void OnNotify(Playable origin, INotification notification, object context)
    {
        if (notification is SignalEmitter emitter)
        {
            ProcessSignal(emitter);
        }
    }
    
    void ProcessSignal(SignalEmitter emitter)
    {
        if (emitter.asset == null) return;
        
        string signalName = emitter.asset.name;
        
        if (logSignals)
        {
            Debug.Log($"Signal received: {signalName}");
        }
        
        if (signalDictionary.ContainsKey(signalName))
        {
            signalDictionary[signalName]?.Invoke();
        }
    }
    
    public void AddSignalListener(string signalName, UnityEngine.Events.UnityAction callback)
    {
        if (!signalDictionary.ContainsKey(signalName))
        {
            signalDictionary[signalName] = new UnityEngine.Events.UnityEvent();
        }
        
        signalDictionary[signalName].AddListener(callback);
    }
    
    public void RemoveSignalListener(string signalName, UnityEngine.Events.UnityAction callback)
    {
        if (signalDictionary.ContainsKey(signalName))
        {
            signalDictionary[signalName].RemoveListener(callback);
        }
    }
}
