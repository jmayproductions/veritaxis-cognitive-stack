"""
Camera System Generator - Module #185
Generates advanced camera systems with cinematic control
"""

class CameraSystemGenerator:
    """Generates Unity camera systems"""
    
    @staticmethod
    def generate_camera_controller():
        """Generate advanced camera controller"""
        return '''using UnityEngine;
using System.Collections;
using System.Collections.Generic;

/// <summary>
/// Advanced camera controller with follow, orbit, and cinematic features
/// Supports multiple camera modes and smooth transitions
/// </summary>
public class CameraController : MonoBehaviour
{
    public enum CameraMode
    {
        Free,
        Follow,
        Orbit,
        FirstPerson,
        ThirdPerson,
        TopDown,
        Cinematic
    }

    [Header("Camera Mode")]
    public CameraMode currentMode = CameraMode.ThirdPerson;
    public Transform target;

    [Header("Follow Settings")]
    public Vector3 followOffset = new Vector3(0, 2, -5);
    public float followSmoothing = 5f;
    public bool lookAtTarget = true;

    [Header("Orbit Settings")]
    public float orbitDistance = 5f;
    public float orbitSpeed = 100f;
    public float orbitHeight = 2f;
    public Vector2 pitchLimits = new Vector2(-30f, 60f);

    [Header("First Person")]
    public float mouseSensitivity = 2f;
    public Vector2 lookLimits = new Vector2(-80f, 80f);

    [Header("Collision")]
    public bool detectCollision = true;
    public LayerMask collisionMask = -1;
    public float collisionRadius = 0.3f;

    private float orbitAngle = 0f;
    private float orbitPitch = 0f;
    private float firstPersonPitch = 0f;
    private float firstPersonYaw = 0f;
    private Camera cam;

    private void Awake()
    {
        cam = GetComponent<Camera>();
        if (cam == null)
        {
            cam = gameObject.AddComponent<Camera>();
        }
    }

    private void Start()
    {
        if (currentMode == CameraMode.FirstPerson && target != null)
        {
            transform.position = target.position;
        }
    }

    private void LateUpdate()
    {
        if (target == null && (currentMode == CameraMode.Follow || currentMode == CameraMode.Orbit || 
            currentMode == CameraMode.FirstPerson || currentMode == CameraMode.ThirdPerson))
        {
            return;
        }

        switch (currentMode)
        {
            case CameraMode.Follow:
                UpdateFollowCamera();
                break;
            case CameraMode.Orbit:
                UpdateOrbitCamera();
                break;
            case CameraMode.FirstPerson:
                UpdateFirstPersonCamera();
                break;
            case CameraMode.ThirdPerson:
                UpdateThirdPersonCamera();
                break;
            case CameraMode.TopDown:
                UpdateTopDownCamera();
                break;
        }
    }

    private void UpdateFollowCamera()
    {
        Vector3 targetPosition = target.position + followOffset;
        transform.position = Vector3.Lerp(transform.position, targetPosition, followSmoothing * Time.deltaTime);

        if (lookAtTarget)
        {
            transform.LookAt(target.position);
        }
    }

    private void UpdateOrbitCamera()
    {
        // Get input
        float horizontalInput = Input.GetAxis("Mouse X");
        float verticalInput = Input.GetAxis("Mouse Y");

        if (Input.GetMouseButton(1)) // Right mouse button
        {
            orbitAngle += horizontalInput * orbitSpeed * Time.deltaTime;
            orbitPitch -= verticalInput * orbitSpeed * Time.deltaTime;
            orbitPitch = Mathf.Clamp(orbitPitch, pitchLimits.x, pitchLimits.y);
        }

        // Calculate camera position
        Quaternion rotation = Quaternion.Euler(orbitPitch, orbitAngle, 0);
        Vector3 offset = rotation * Vector3.back * orbitDistance;
        Vector3 targetPosition = target.position + Vector3.up * orbitHeight + offset;

        // Apply collision detection
        if (detectCollision)
        {
            targetPosition = HandleCollision(target.position + Vector3.up * orbitHeight, targetPosition);
        }

        transform.position = targetPosition;
        transform.LookAt(target.position + Vector3.up * orbitHeight);
    }

    private void UpdateFirstPersonCamera()
    {
        float mouseX = Input.GetAxis("Mouse X") * mouseSensitivity;
        float mouseY = Input.GetAxis("Mouse Y") * mouseSensitivity;

        firstPersonYaw += mouseX;
        firstPersonPitch -= mouseY;
        firstPersonPitch = Mathf.Clamp(firstPersonPitch, lookLimits.x, lookLimits.y);

        transform.position = target.position;
        transform.rotation = Quaternion.Euler(firstPersonPitch, firstPersonYaw, 0);
    }

    private void UpdateThirdPersonCamera()
    {
        Vector3 targetPosition = target.position + target.TransformDirection(followOffset);

        // Apply collision detection
        if (detectCollision)
        {
            targetPosition = HandleCollision(target.position, targetPosition);
        }

        transform.position = Vector3.Lerp(transform.position, targetPosition, followSmoothing * Time.deltaTime);
        transform.LookAt(target.position + Vector3.up * 1.5f);
    }

    private void UpdateTopDownCamera()
    {
        Vector3 targetPosition = target.position + new Vector3(0, followOffset.y, 0);
        transform.position = Vector3.Lerp(transform.position, targetPosition, followSmoothing * Time.deltaTime);
        transform.rotation = Quaternion.Euler(90f, 0, 0);
    }

    private Vector3 HandleCollision(Vector3 origin, Vector3 destination)
    {
        Vector3 direction = destination - origin;
        float distance = direction.magnitude;

        if (Physics.SphereCast(origin, collisionRadius, direction.normalized, out RaycastHit hit, distance, collisionMask))
        {
            return origin + direction.normalized * (hit.distance - collisionRadius);
        }

        return destination;
    }

    /// <summary>
    /// Set camera mode
    /// </summary>
    public void SetCameraMode(CameraMode mode)
    {
        currentMode = mode;
    }

    /// <summary>
    /// Set camera target
    /// </summary>
    public void SetTarget(Transform newTarget)
    {
        target = newTarget;
    }

    /// <summary>
    /// Smooth zoom
    /// </summary>
    public void ZoomTo(float targetFOV, float duration)
    {
        StartCoroutine(ZoomCoroutine(targetFOV, duration));
    }

    private IEnumerator ZoomCoroutine(float targetFOV, float duration)
    {
        float startFOV = cam.fieldOfView;
        float elapsed = 0f;

        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / duration;
            cam.fieldOfView = Mathf.Lerp(startFOV, targetFOV, t);
            yield return null;
        }

        cam.fieldOfView = targetFOV;
    }
}
'''

    @staticmethod
    def generate_camera_path_system():
        """Generate camera path and dolly system"""
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Camera path system for cinematic camera movement
/// Creates smooth camera paths with waypoints
/// </summary>
public class CameraPathSystem : MonoBehaviour
{
    [System.Serializable]
    public class Waypoint
    {
        public Vector3 position;
        public Quaternion rotation;
        public float fieldOfView = 60f;
        public float duration = 2f;
    }

    [Header("Path Settings")]
    public List<Waypoint> waypoints = new List<Waypoint>();
    public bool loop = false;
    public bool playOnStart = false;
    public AnimationCurve speedCurve = AnimationCurve.EaseInOut(0, 0, 1, 1);

    [Header("References")]
    public Camera targetCamera;

    private int currentWaypointIndex = 0;
    private bool isPlaying = false;
    private float pathProgress = 0f;

    private void Start()
    {
        if (targetCamera == null)
        {
            targetCamera = Camera.main;
        }

        if (playOnStart && waypoints.Count >= 2)
        {
            Play();
        }
    }

    /// <summary>
    /// Add waypoint at current camera position
    /// </summary>
    [ContextMenu("Add Waypoint Here")]
    public void AddWaypointAtCurrentPosition()
    {
        if (targetCamera == null) return;

        Waypoint waypoint = new Waypoint
        {
            position = targetCamera.transform.position,
            rotation = targetCamera.transform.rotation,
            fieldOfView = targetCamera.fieldOfView
        };

        waypoints.Add(waypoint);
        Debug.Log($"Added waypoint {waypoints.Count} at {waypoint.position}");
    }

    /// <summary>
    /// Start playing camera path
    /// </summary>
    public void Play()
    {
        if (waypoints.Count < 2)
        {
            Debug.LogWarning("Need at least 2 waypoints to play path");
            return;
        }

        isPlaying = true;
        currentWaypointIndex = 0;
        pathProgress = 0f;
        StartCoroutine(PlayPathCoroutine());
    }

    /// <summary>
    /// Stop playing camera path
    /// </summary>
    public void Stop()
    {
        isPlaying = false;
        StopAllCoroutines();
    }

    private System.Collections.IEnumerator PlayPathCoroutine()
    {
        while (isPlaying)
        {
            if (currentWaypointIndex >= waypoints.Count - 1)
            {
                if (loop)
                {
                    currentWaypointIndex = 0;
                }
                else
                {
                    isPlaying = false;
                    yield break;
                }
            }

            Waypoint startWaypoint = waypoints[currentWaypointIndex];
            Waypoint endWaypoint = waypoints[currentWaypointIndex + 1];

            float elapsed = 0f;

            while (elapsed < endWaypoint.duration)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / endWaypoint.duration;
                float curveT = speedCurve.Evaluate(t);

                // Interpolate position
                targetCamera.transform.position = Vector3.Lerp(startWaypoint.position, endWaypoint.position, curveT);

                // Interpolate rotation
                targetCamera.transform.rotation = Quaternion.Lerp(startWaypoint.rotation, endWaypoint.rotation, curveT);

                // Interpolate FOV
                targetCamera.fieldOfView = Mathf.Lerp(startWaypoint.fieldOfView, endWaypoint.fieldOfView, curveT);

                pathProgress = (currentWaypointIndex + curveT) / waypoints.Count;

                yield return null;
            }

            currentWaypointIndex++;
        }
    }

    /// <summary>
    /// Preview path in editor
    /// </summary>
    private void OnDrawGizmos()
    {
        if (waypoints.Count < 2) return;

        Gizmos.color = Color.yellow;

        for (int i = 0; i < waypoints.Count - 1; i++)
        {
            Gizmos.DrawLine(waypoints[i].position, waypoints[i + 1].position);
            Gizmos.DrawWireSphere(waypoints[i].position, 0.3f);
        }

        // Last waypoint
        Gizmos.DrawWireSphere(waypoints[waypoints.Count - 1].position, 0.3f);

        // Loop line
        if (loop && waypoints.Count >= 2)
        {
            Gizmos.color = Color.green;
            Gizmos.DrawLine(waypoints[waypoints.Count - 1].position, waypoints[0].position);
        }
    }
}
'''

    @staticmethod
    def generate_camera_switcher():
        """Generate camera switching system"""
        return '''using UnityEngine;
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
'''

    @staticmethod
    def generate_all():
        """Generate all camera systems"""
        return {
            'CameraController.cs': CameraSystemGenerator.generate_camera_controller(),
            'CameraPathSystem.cs': CameraSystemGenerator.generate_camera_path_system(),
            'CameraSwitcher.cs': CameraSystemGenerator.generate_camera_switcher(),
        }
