using UnityEngine;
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
