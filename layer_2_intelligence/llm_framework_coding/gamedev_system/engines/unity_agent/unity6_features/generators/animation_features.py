"""
Unity 6 Animation Feature Generators
"""


class Unity6AnimationGenerator:
    """Generates Unity 6 animation features"""
    
    @staticmethod
    def generate_animation_rigging_constraints():
        """Generate AnimationRiggingConstraints - Unity 6 animation rigging"""
        return """using UnityEngine;
#if UNITY_6000_0_OR_NEWER
using UnityEngine.Animations.Rigging;
#endif

/// <summary>
/// Unity 6 Animation Rigging Constraints Manager
/// Enhanced procedural animation system
/// </summary>
public class AnimationRiggingManager : MonoBehaviour
{
    [Header("Rig Settings")]
    public bool enableRigging = true;
    
    #if UNITY_6000_0_OR_NEWER
    public RigBuilder rigBuilder;
    #endif
    
    [Header("IK Settings")]
    public Transform leftHandTarget;
    public Transform rightHandTarget;
    public Transform lookAtTarget;
    
    [Header("Weights")]
    [Range(0f, 1f)]
    public float ikWeight = 1f;
    [Range(0f, 1f)]
    public float lookAtWeight = 1f;
    
    void Start()
    {
        #if UNITY_6000_0_OR_NEWER
        if (enableRigging)
        {
            InitializeRigging();
        }
        #else
        Debug.LogWarning("Animation Rigging enhancements require Unity 6");
        #endif
    }
    
    void InitializeRigging()
    {
        #if UNITY_6000_0_OR_NEWER
        if (rigBuilder == null)
        {
            rigBuilder = GetComponent<RigBuilder>();
        }
        
        if (rigBuilder != null)
        {
            Debug.Log("Animation Rigging initialized with Unity 6 enhancements");
        }
        #endif
    }
    
    public void SetIKWeight(float weight)
    {
        ikWeight = Mathf.Clamp01(weight);
        
        #if UNITY_6000_0_OR_NEWER
        // Apply IK weight to rig constraints
        if (rigBuilder != null)
        {
            // Unity 6 improved IK performance
        }
        #endif
    }
    
    public void SetLookAtTarget(Transform target)
    {
        lookAtTarget = target;
        
        #if UNITY_6000_0_OR_NEWER
        // Update look-at constraint
        Debug.Log($"Look-at target set: {target.name}");
        #endif
    }
    
    public void SetHandTarget(Transform target, bool isLeftHand)
    {
        if (isLeftHand)
            leftHandTarget = target;
        else
            rightHandTarget = target;
        
        #if UNITY_6000_0_OR_NEWER
        Debug.Log($"{(isLeftHand ? "Left" : "Right")} hand target set: {target.name}");
        #endif
    }
    
    public void RebuildRig()
    {
        #if UNITY_6000_0_OR_NEWER
        if (rigBuilder != null)
        {
            rigBuilder.Build();
            Debug.Log("Rig rebuilt");
        }
        #endif
    }
}
"""
    
    @staticmethod
    def generate_procedural_motion_clips():
        """Generate ProceduralMotionClips - Unity 6 procedural animation"""
        return """using UnityEngine;

/// <summary>
/// Unity 6 Procedural Motion Clip Generator
/// Create animations programmatically
/// </summary>
public class ProceduralMotionGenerator : MonoBehaviour
{
    [Header("Motion Settings")]
    public bool enableProceduralMotion = true;
    public MotionType motionType = MotionType.Wave;
    
    [Header("Wave Motion")]
    public float waveAmplitude = 0.5f;
    public float waveFrequency = 1f;
    
    [Header("Rotation")]
    public Vector3 rotationSpeed = new Vector3(0, 45f, 0);
    
    [Header("Breathing")]
    public float breathingScale = 0.1f;
    public float breathingSpeed = 0.5f;
    
    public enum MotionType
    {
        Wave,
        Rotation,
        Breathing,
        Custom
    }
    
    private Vector3 initialPosition;
    private Vector3 initialScale;
    private float timeOffset;
    
    void Start()
    {
        initialPosition = transform.localPosition;
        initialScale = transform.localScale;
        timeOffset = Random.Range(0f, 100f);
        
        #if UNITY_6000_0_OR_NEWER
        Debug.Log("Procedural motion with Unity 6 enhancements");
        #endif
    }
    
    void Update()
    {
        if (!enableProceduralMotion) return;
        
        switch (motionType)
        {
            case MotionType.Wave:
                ApplyWaveMotion();
                break;
            case MotionType.Rotation:
                ApplyRotation();
                break;
            case MotionType.Breathing:
                ApplyBreathing();
                break;
            case MotionType.Custom:
                ApplyCustomMotion();
                break;
        }
    }
    
    void ApplyWaveMotion()
    {
        float wave = Mathf.Sin((Time.time + timeOffset) * waveFrequency) * waveAmplitude;
        transform.localPosition = initialPosition + Vector3.up * wave;
    }
    
    void ApplyRotation()
    {
        transform.Rotate(rotationSpeed * Time.deltaTime);
    }
    
    void ApplyBreathing()
    {
        float breathe = Mathf.Sin((Time.time + timeOffset) * breathingSpeed);
        float scale = 1f + (breathe * breathingScale);
        transform.localScale = initialScale * scale;
    }
    
    void ApplyCustomMotion()
    {
        // Implement custom procedural motion
        #if UNITY_6000_0_OR_NEWER
        // Use Unity 6 animation system improvements
        #endif
    }
    
    public void SetMotionType(MotionType type)
    {
        motionType = type;
    }
    
    public void SetWaveParameters(float amplitude, float frequency)
    {
        waveAmplitude = amplitude;
        waveFrequency = frequency;
    }
}
"""
    
    @staticmethod
    def generate_animation_curve_library():
        """Generate AnimationCurveLibrary - Unity 6 curve management"""
        return """using UnityEngine;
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
"""
    
    @staticmethod
    def generate_all():
        """Generate all Unity 6 animation features"""
        return {
            'AnimationRiggingConstraints.cs': Unity6AnimationGenerator.generate_animation_rigging_constraints(),
            'ProceduralMotionClips.cs': Unity6AnimationGenerator.generate_procedural_motion_clips(),
            'AnimationCurveLibrary.cs': Unity6AnimationGenerator.generate_animation_curve_library(),
        }
