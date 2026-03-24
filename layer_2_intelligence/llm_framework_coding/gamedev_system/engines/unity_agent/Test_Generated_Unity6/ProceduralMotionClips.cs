using UnityEngine;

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
