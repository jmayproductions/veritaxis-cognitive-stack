using UnityEngine;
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
