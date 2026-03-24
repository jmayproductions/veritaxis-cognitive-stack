using UnityEngine;
#if CINEMACHINE_INSTALLED
using Cinemachine;
#endif

/// <summary>
/// Cinemachine Camera Shake System
/// </summary>
public class CinemachineShake : MonoBehaviour
{
    public static CinemachineShake Instance { get; private set; }
    
    #if CINEMACHINE_INSTALLED
    [Header("References")]
    public CinemachineVirtualCamera virtualCamera;
    private CinemachineBasicMultiChannelPerlin noise;
    #endif
    
    [Header("Shake Settings")]
    public float shakeIntensity = 1f;
    public float shakeTime = 0.3f;
    
    private float shakeTimer;
    private float initialIntensity;
    
    void Awake()
    {
        if (Instance == null)
            Instance = this;
        else
            Destroy(gameObject);
    }
    
    void Start()
    {
        #if CINEMACHINE_INSTALLED
        if (virtualCamera == null)
        {
            virtualCamera = GetComponent<CinemachineVirtualCamera>();
        }
        
        if (virtualCamera != null)
        {
            noise = virtualCamera.GetCinemachineComponent<CinemachineBasicMultiChannelPerlin>();
            if (noise != null)
            {
                initialIntensity = noise.m_AmplitudeGain;
                noise.m_AmplitudeGain = 0f;
            }
        }
        #endif
    }
    
    void Update()
    {
        if (shakeTimer > 0)
        {
            shakeTimer -= Time.deltaTime;
            
            #if CINEMACHINE_INSTALLED
            if (noise != null)
            {
                noise.m_AmplitudeGain = Mathf.Lerp(shakeIntensity, 0f, 1f - (shakeTimer / shakeTime));
            }
            #endif
            
            if (shakeTimer <= 0)
            {
                StopShake();
            }
        }
    }
    
    public void Shake(float intensity, float duration)
    {
        shakeIntensity = intensity;
        shakeTime = duration;
        shakeTimer = duration;
        
        #if CINEMACHINE_INSTALLED
        if (noise != null)
        {
            noise.m_AmplitudeGain = intensity;
        }
        #endif
    }
    
    public void Shake()
    {
        Shake(shakeIntensity, shakeTime);
    }
    
    public void StopShake()
    {
        shakeTimer = 0;
        
        #if CINEMACHINE_INSTALLED
        if (noise != null)
        {
            noise.m_AmplitudeGain = 0f;
        }
        #endif
    }
    
    public void ImpulseShake(Vector3 velocity)
    {
        #if CINEMACHINE_INSTALLED
        // Use impulse source for physics-based shake
        CinemachineImpulseSource impulse = GetComponent<CinemachineImpulseSource>();
        if (impulse != null)
        {
            impulse.GenerateImpulse(velocity);
        }
        #endif
    }
}
