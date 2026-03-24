using UnityEngine;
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
