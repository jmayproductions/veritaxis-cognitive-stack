"""
Cinemachine System Generators for Unity Cinematics
"""


class CinemachineSystemGenerator:
    """Generates Cinemachine camera systems"""
    
    @staticmethod
    def generate_cinemachine_controller():
        """Generate CinemachineController - Virtual camera management"""
        return """using UnityEngine;
#if CINEMACHINE_INSTALLED
using Cinemachine;
#endif

/// <summary>
/// Cinemachine Virtual Camera Controller
/// Manages multiple virtual cameras and transitions
/// </summary>
public class CinemachineController : MonoBehaviour
{
    [Header("Camera References")]
    #if CINEMACHINE_INSTALLED
    public CinemachineBrain brain;
    public CinemachineVirtualCamera[] virtualCameras;
    #endif
    
    [Header("Settings")]
    public int defaultCameraIndex = 0;
    public float defaultBlendTime = 1f;
    
    [Header("Priority Settings")]
    public int activePriority = 10;
    public int inactivePriority = 0;
    
    private int currentCameraIndex = 0;
    
    void Start()
    {
        #if CINEMACHINE_INSTALLED
        if (brain == null)
        {
            brain = Camera.main.GetComponent<CinemachineBrain>();
        }
        
        if (virtualCameras != null && virtualCameras.Length > 0)
        {
            SwitchToCamera(defaultCameraIndex);
        }
        #else
        Debug.LogWarning("Cinemachine not installed!");
        #endif
    }
    
    public void SwitchToCamera(int index)
    {
        #if CINEMACHINE_INSTALLED
        if (virtualCameras == null || virtualCameras.Length == 0)
            return;
        
        if (index < 0 || index >= virtualCameras.Length)
        {
            Debug.LogWarning($"Invalid camera index: {index}");
            return;
        }
        
        // Deactivate all cameras
        foreach (var cam in virtualCameras)
        {
            if (cam != null)
                cam.Priority = inactivePriority;
        }
        
        // Activate target camera
        virtualCameras[index].Priority = activePriority;
        currentCameraIndex = index;
        
        Debug.Log($"Switched to camera: {virtualCameras[index].name}");
        #endif
    }
    
    public void SwitchToCamera(string cameraName)
    {
        #if CINEMACHINE_INSTALLED
        for (int i = 0; i < virtualCameras.Length; i++)
        {
            if (virtualCameras[i].name == cameraName)
            {
                SwitchToCamera(i);
                return;
            }
        }
        
        Debug.LogWarning($"Camera not found: {cameraName}");
        #endif
    }
    
    public void NextCamera()
    {
        #if CINEMACHINE_INSTALLED
        int nextIndex = (currentCameraIndex + 1) % virtualCameras.Length;
        SwitchToCamera(nextIndex);
        #endif
    }
    
    public void PreviousCamera()
    {
        #if CINEMACHINE_INSTALLED
        int prevIndex = (currentCameraIndex - 1 + virtualCameras.Length) % virtualCameras.Length;
        SwitchToCamera(prevIndex);
        #endif
    }
    
    public void SetBlendTime(float time)
    {
        #if CINEMACHINE_INSTALLED
        if (brain != null)
        {
            brain.m_DefaultBlend.m_Time = time;
        }
        #endif
    }
    
    public void SetLookAt(Transform target)
    {
        #if CINEMACHINE_INSTALLED
        if (virtualCameras[currentCameraIndex] != null)
        {
            virtualCameras[currentCameraIndex].LookAt = target;
        }
        #endif
    }
    
    public void SetFollow(Transform target)
    {
        #if CINEMACHINE_INSTALLED
        if (virtualCameras[currentCameraIndex] != null)
        {
            virtualCameras[currentCameraIndex].Follow = target;
        }
        #endif
    }
}
"""
    
    @staticmethod
    def generate_cinemachine_shake():
        """Generate CinemachineShake - Camera shake system"""
        return """using UnityEngine;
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
"""
    
    @staticmethod
    def generate_cinemachine_dolly():
        """Generate CinemachineDolly - Dolly track system"""
        return """using UnityEngine;
#if CINEMACHINE_INSTALLED
using Cinemachine;
#endif

/// <summary>
/// Cinemachine Dolly Track Controller
/// Moves camera along a predefined path
/// </summary>
public class CinemachineDollyController : MonoBehaviour
{
    #if CINEMACHINE_INSTALLED
    [Header("References")]
    public CinemachineVirtualCamera virtualCamera;
    public CinemachinePath dollyPath;
    public CinemachineTrackedDolly dolly;
    #endif
    
    [Header("Movement Settings")]
    public float moveSpeed = 1f;
    public bool autoMove = false;
    public bool loop = true;
    
    [Header("Position")]
    [Range(0f, 1f)]
    public float pathPosition = 0f;
    
    private float currentPosition = 0f;
    
    void Start()
    {
        #if CINEMACHINE_INSTALLED
        if (virtualCamera == null)
        {
            virtualCamera = GetComponent<CinemachineVirtualCamera>();
        }
        
        if (virtualCamera != null)
        {
            dolly = virtualCamera.GetCinemachineComponent<CinemachineTrackedDolly>();
        }
        
        if (dolly != null)
        {
            currentPosition = pathPosition;
            SetDollyPosition(currentPosition);
        }
        #endif
    }
    
    void Update()
    {
        if (autoMove)
        {
            MoveDolly(moveSpeed * Time.deltaTime);
        }
    }
    
    public void MoveDolly(float delta)
    {
        #if CINEMACHINE_INSTALLED
        if (dolly == null || dollyPath == null)
            return;
        
        currentPosition += delta;
        
        if (loop)
        {
            if (currentPosition > 1f)
                currentPosition = 0f;
            else if (currentPosition < 0f)
                currentPosition = 1f;
        }
        else
        {
            currentPosition = Mathf.Clamp01(currentPosition);
        }
        
        SetDollyPosition(currentPosition);
        #endif
    }
    
    public void SetDollyPosition(float position)
    {
        #if CINEMACHINE_INSTALLED
        if (dolly == null || dollyPath == null)
            return;
        
        float pathLength = dollyPath.PathLength;
        dolly.m_PathPosition = position * pathLength;
        currentPosition = position;
        pathPosition = position;
        #endif
    }
    
    public void MoveToPosition(float targetPosition, float duration)
    {
        StopAllCoroutines();
        StartCoroutine(SmoothMoveTo(targetPosition, duration));
    }
    
    System.Collections.IEnumerator SmoothMoveTo(float target, float duration)
    {
        float startPosition = currentPosition;
        float elapsed = 0f;
        
        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float t = Mathf.Clamp01(elapsed / duration);
            float smoothT = Mathf.SmoothStep(0, 1, t);
            
            SetDollyPosition(Mathf.Lerp(startPosition, target, smoothT));
            
            yield return null;
        }
        
        SetDollyPosition(target);
    }
    
    public void SetAutoMove(bool enable)
    {
        autoMove = enable;
    }
}
"""
    
    @staticmethod
    def generate_all():
        """Generate all Cinemachine systems"""
        return {
            'CinemachineController.cs': CinemachineSystemGenerator.generate_cinemachine_controller(),
            'CinemachineShake.cs': CinemachineSystemGenerator.generate_cinemachine_shake(),
            'CinemachineDolly.cs': CinemachineSystemGenerator.generate_cinemachine_dolly(),
        }
