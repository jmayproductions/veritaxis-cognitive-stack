using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Unity 6 Animation Curve Library
/// Centralized curve management system
/// </summary>
public class AnimationCurveLibrary : MonoBehaviour
{
    public static AnimationCurveLibrary Instance { get; private set; }
    
    [System.Serializable]
    public class CurvePreset
    {
        public string name;
        public AnimationCurve curve;
    }
    
    [Header("Curve Presets")]
    public List<CurvePreset> curvePresets = new List<CurvePreset>();
    
    private Dictionary<string, AnimationCurve> curveLibrary;
    
    void Awake()
    {
        if (Instance == null)
            Instance = this;
        else
            Destroy(gameObject);
        
        InitializeLibrary();
    }
    
    void InitializeLibrary()
    {
        curveLibrary = new Dictionary<string, AnimationCurve>();
        
        foreach (var preset in curvePresets)
        {
            curveLibrary[preset.name] = preset.curve;
        }
        
        // Add default curves
        AddDefaultCurves();
        
        Debug.Log($"Animation Curve Library initialized with {curveLibrary.Count} curves");
    }
    
    void AddDefaultCurves()
    {
        // Linear
        if (!curveLibrary.ContainsKey("Linear"))
        {
            curveLibrary["Linear"] = AnimationCurve.Linear(0, 0, 1, 1);
        }
        
        // EaseInOut
        if (!curveLibrary.ContainsKey("EaseInOut"))
        {
            curveLibrary["EaseInOut"] = AnimationCurve.EaseInOut(0, 0, 1, 1);
        }
        
        // Bounce
        if (!curveLibrary.ContainsKey("Bounce"))
        {
            AnimationCurve bounce = new AnimationCurve(
                new Keyframe(0, 0),
                new Keyframe(0.5f, 1.2f),
                new Keyframe(0.75f, 0.9f),
                new Keyframe(1, 1)
            );
            curveLibrary["Bounce"] = bounce;
        }
        
        // ElasticOut
        if (!curveLibrary.ContainsKey("ElasticOut"))
        {
            AnimationCurve elastic = new AnimationCurve();
            for (float t = 0; t <= 1; t += 0.1f)
            {
                float value = Mathf.Pow(2, -10 * t) * Mathf.Sin((t - 0.1f) * 5 * Mathf.PI) + 1;
                elastic.AddKey(t, value);
            }
            curveLibrary["ElasticOut"] = elastic;
        }
    }
    
    public AnimationCurve GetCurve(string name)
    {
        if (curveLibrary.ContainsKey(name))
        {
            return curveLibrary[name];
        }
        
        Debug.LogWarning($"Curve '{name}' not found. Returning linear.");
        return AnimationCurve.Linear(0, 0, 1, 1);
    }
    
    public void AddCurve(string name, AnimationCurve curve)
    {
        if (curveLibrary.ContainsKey(name))
        {
            Debug.LogWarning($"Curve '{name}' already exists. Replacing...");
        }
        
        curveLibrary[name] = curve;
        Debug.Log($"Curve '{name}' added to library");
    }
    
    public float Evaluate(string curveName, float time)
    {
        AnimationCurve curve = GetCurve(curveName);
        return curve.Evaluate(time);
    }
    
    public List<string> GetAllCurveNames()
    {
        return new List<string>(curveLibrary.Keys);
    }
}
