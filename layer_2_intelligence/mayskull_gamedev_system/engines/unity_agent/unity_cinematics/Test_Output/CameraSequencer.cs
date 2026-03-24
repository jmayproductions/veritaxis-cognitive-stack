using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Camera Sequencer for cinematic camera shots
/// </summary>
public class CameraSequencer : MonoBehaviour
{
    [System.Serializable]
    public class CameraShot
    {
        public string name;
        public Transform cameraTransform;
        public float duration = 3f;
        public AnimationCurve transitionCurve = AnimationCurve.EaseInOut(0, 0, 1, 1);
        public bool lookAtTarget = false;
        public Transform lookTarget;
    }
    
    [Header("Camera")]
    public Camera mainCamera;
    
    [Header("Shots")]
    public List<CameraShot> shots = new List<CameraShot>();
    
    [Header("Settings")]
    public bool autoPlay = false;
    public float transitionTime = 1f;
    
    private int currentShotIndex = 0;
    private bool isPlaying = false;
    private float shotTimer = 0f;
    private Vector3 startPosition;
    private Quaternion startRotation;
    private Vector3 targetPosition;
    private Quaternion targetRotation;
    private float transitionProgress = 0f;
    
    void Start()
    {
        if (mainCamera == null)
            mainCamera = Camera.main;
        
        if (autoPlay)
        {
            PlaySequence();
        }
    }
    
    void Update()
    {
        if (!isPlaying)
            return;
        
        // Transition to shot
        if (transitionProgress < 1f)
        {
            transitionProgress += Time.deltaTime / transitionTime;
            transitionProgress = Mathf.Clamp01(transitionProgress);
            
            CameraShot shot = shots[currentShotIndex];
            float curveValue = shot.transitionCurve.Evaluate(transitionProgress);
            
            mainCamera.transform.position = Vector3.Lerp(startPosition, targetPosition, curveValue);
            mainCamera.transform.rotation = Quaternion.Slerp(startRotation, targetRotation, curveValue);
        }
        else
        {
            // Hold shot
            shotTimer += Time.deltaTime;
            
            CameraShot shot = shots[currentShotIndex];
            
            if (shot.lookAtTarget && shot.lookTarget != null)
            {
                mainCamera.transform.LookAt(shot.lookTarget);
            }
            
            if (shotTimer >= shot.duration)
            {
                NextShot();
            }
        }
    }
    
    public void PlaySequence()
    {
        if (shots.Count == 0)
        {
            Debug.LogWarning("No camera shots configured!");
            return;
        }
        
        currentShotIndex = 0;
        isPlaying = true;
        
        StartShot(0);
    }
    
    void StartShot(int index)
    {
        if (index >= shots.Count)
        {
            CompleteSequence();
            return;
        }
        
        CameraShot shot = shots[index];
        
        startPosition = mainCamera.transform.position;
        startRotation = mainCamera.transform.rotation;
        targetPosition = shot.cameraTransform.position;
        targetRotation = shot.cameraTransform.rotation;
        
        transitionProgress = 0f;
        shotTimer = 0f;
        
        Debug.Log($"Starting camera shot: {shot.name}");
    }
    
    void NextShot()
    {
        currentShotIndex++;
        
        if (currentShotIndex < shots.Count)
        {
            StartShot(currentShotIndex);
        }
        else
        {
            CompleteSequence();
        }
    }
    
    void CompleteSequence()
    {
        isPlaying = false;
        Debug.Log("Camera sequence complete");
    }
    
    public void Stop()
    {
        isPlaying = false;
    }
    
    public void JumpToShot(int index)
    {
        if (index >= 0 && index < shots.Count)
        {
            currentShotIndex = index;
            StartShot(index);
        }
    }
}
