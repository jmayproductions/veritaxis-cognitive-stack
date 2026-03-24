using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Camera switching system for multiple camera perspectives
/// Smoothly transitions between different cameras
/// </summary>
public class CameraSwitcher : MonoBehaviour
{
    [System.Serializable]
    public class CameraSetup
    {
        public string cameraName;
        public Camera camera;
        public int priority = 0;
    }

    [Header("Camera Setups")]
    public List<CameraSetup> cameras = new List<CameraSetup>();
    public float transitionDuration = 1f;

    [Header("Current")]
    public int currentCameraIndex = 0;

    private Camera currentCamera;
    private bool isTransitioning = false;

    private void Start()
    {
        // Disable all cameras except first
        for (int i = 0; i < cameras.Count; i++)
        {
            if (cameras[i].camera != null)
            {
                cameras[i].camera.enabled = (i == currentCameraIndex);
            }
        }

        if (cameras.Count > 0 && cameras[currentCameraIndex].camera != null)
        {
            currentCamera = cameras[currentCameraIndex].camera;
        }
    }

    /// <summary>
    /// Switch to camera by index
    /// </summary>
    public void SwitchToCamera(int index, bool instant = false)
    {
        if (index < 0 || index >= cameras.Count)
        {
            Debug.LogWarning($"Camera index {index} out of range");
            return;
        }

        if (index == currentCameraIndex) return;

        if (instant)
        {
            // Instant switch
            if (currentCamera != null)
            {
                currentCamera.enabled = false;
            }

            currentCameraIndex = index;
            currentCamera = cameras[currentCameraIndex].camera;
            currentCamera.enabled = true;
        }
        else
        {
            // Smooth transition
            if (!isTransitioning)
            {
                StartCoroutine(TransitionToCamera(index));
            }
        }
    }

    /// <summary>
    /// Switch to camera by name
    /// </summary>
    public void SwitchToCamera(string cameraName, bool instant = false)
    {
        int index = cameras.FindIndex(c => c.cameraName == cameraName);
        if (index >= 0)
        {
            SwitchToCamera(index, instant);
        }
        else
        {
            Debug.LogWarning($"Camera '{cameraName}' not found");
        }
    }

    /// <summary>
    /// Switch to next camera
    /// </summary>
    public void NextCamera()
    {
        int nextIndex = (currentCameraIndex + 1) % cameras.Count;
        SwitchToCamera(nextIndex);
    }

    /// <summary>
    /// Switch to previous camera
    /// </summary>
    public void PreviousCamera()
    {
        int prevIndex = (currentCameraIndex - 1 + cameras.Count) % cameras.Count;
        SwitchToCamera(prevIndex);
    }

    private System.Collections.IEnumerator TransitionToCamera(int targetIndex)
    {
        isTransitioning = true;

        Camera targetCamera = cameras[targetIndex].camera;
        targetCamera.enabled = true;

        // Fade out current, fade in target
        float elapsed = 0f;

        while (elapsed < transitionDuration)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / transitionDuration;

            // This is a placeholder - actual transition could use render textures
            yield return null;
        }

        // Disable old camera
        if (currentCamera != null)
        {
            currentCamera.enabled = false;
        }

        currentCameraIndex = targetIndex;
        currentCamera = targetCamera;

        isTransitioning = false;
    }

    /// <summary>
    /// Get camera by name
    /// </summary>
    public Camera GetCamera(string cameraName)
    {
        CameraSetup setup = cameras.Find(c => c.cameraName == cameraName);
        return setup?.camera;
    }
}
