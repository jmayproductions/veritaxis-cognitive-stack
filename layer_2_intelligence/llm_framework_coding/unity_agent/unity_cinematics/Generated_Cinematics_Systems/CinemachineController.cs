using UnityEngine;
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
