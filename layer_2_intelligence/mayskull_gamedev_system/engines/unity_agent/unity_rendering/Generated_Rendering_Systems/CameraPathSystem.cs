using UnityEngine;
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
