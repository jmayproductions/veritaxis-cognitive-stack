#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;
using System.Collections;

namespace ARVRSystems.VRSystems
{
    /// <summary>
    /// VR teleportation locomotion system
    /// Arc visualization with valid target detection
    /// Compatible with XR Interaction Toolkit
    /// 
    /// Usage:
    /// - Attach to XR Rig
    /// - Configure teleport areas
    /// - Bind to controller input
    /// 
    /// Example:
    /// teleporter.OnTeleportStart += HandleTeleportStart;
    /// teleporter.OnTeleportComplete += HandleTeleportComplete;
    /// teleporter.RequestTeleport(targetPosition);
    /// </summary>
    public class VRTeleporter : MonoBehaviour
    {
        [Header("Teleport Settings")]
        [SerializeField] private Transform xrRig;
        [SerializeField] private float teleportCooldown = 0.5f;
        [SerializeField] private LayerMask teleportLayerMask = ~0;
        
        [Header("Arc Settings")]
        [SerializeField] private LineRenderer arcRenderer;
        [SerializeField] private int arcResolution = 20;
        [SerializeField] private float arcVelocity = 10f;
        [SerializeField] private float arcGravity = 9.81f;
        [SerializeField] private float maxArcDistance = 10f;
        
        [Header("Visual Feedback")]
        [SerializeField] private GameObject targetIndicator;
        [SerializeField] private Color validTargetColor = Color.green;
        [SerializeField] private Color invalidTargetColor = Color.red;
        [SerializeField] private GameObject teleportEffectPrefab;
        
        [Header("Validation")]
        [SerializeField] private bool requireTeleportAreas = false;
        [SerializeField] private float minTeleportDistance = 1f;
        [SerializeField] private float maxTeleportDistance = 20f;
        [SerializeField] private float groundCheckRadius = 0.5f;
        
        private bool isTeleporting = false;
        private bool canTeleport = true;
        private Vector3 targetPosition;
        private Quaternion targetRotation;
        private bool validTarget = false;
        
        // Events
        public System.Action OnTeleportStart;
        public System.Action<Vector3> OnTeleportComplete;
        public System.Action OnTeleportCancelled;
        public System.Action<Vector3, bool> OnTargetValidated;
        
        private void Start()
        {
            InitializeTeleporter();
        }
        
        private void InitializeTeleporter()
        {
            if (xrRig == null)
            {
                xrRig = transform.root;
            }
            
            if (arcRenderer != null)
            {
                arcRenderer.positionCount = arcResolution;
                arcRenderer.enabled = false;
            }
            
            if (targetIndicator != null)
            {
                targetIndicator.SetActive(false);
            }
            
            Debug.Log("VR Teleporter initialized");
        }
        
        private void Update()
        {
            if (isTeleporting)
            {
                UpdateTeleportArc();
            }
        }
        
        /// <summary>
        /// Start showing teleport arc
        /// </summary>
        public void StartTeleport(Vector3 origin, Vector3 direction)
        {
            if (!canTeleport)
                return;
            
            isTeleporting = true;
            if (arcRenderer != null)
            {
                arcRenderer.enabled = true;
            }
            
            OnTeleportStart?.Invoke();
        }
        
        /// <summary>
        /// Complete teleport to current target
        /// </summary>
        public void CompleteTeleport()
        {
            if (!isTeleporting || !validTarget)
            {
                CancelTeleport();
                return;
            }
            
            isTeleporting = false;
            if (arcRenderer != null)
            {
                arcRenderer.enabled = false;
            }
            if (targetIndicator != null)
            {
                targetIndicator.SetActive(false);
            }
            
            // Perform teleport
            PerformTeleport(targetPosition, targetRotation);
        }
        
        /// <summary>
        /// Cancel teleport operation
        /// </summary>
        public void CancelTeleport()
        {
            isTeleporting = false;
            if (arcRenderer != null)
            {
                arcRenderer.enabled = false;
            }
            if (targetIndicator != null)
            {
                targetIndicator.SetActive(false);
            }
            
            OnTeleportCancelled?.Invoke();
        }
        
        private void UpdateTeleportArc()
        {
            // Calculate arc trajectory
            Vector3 origin = transform.position;
            Vector3 direction = transform.forward;
            
            RaycastHit hit;
            validTarget = CalculateArcHit(origin, direction, out hit);
            
            if (validTarget)
            {
                targetPosition = hit.point;
                targetRotation = Quaternion.LookRotation(Vector3.ProjectOnPlane(direction, Vector3.up));
                
                // Validate target
                validTarget = ValidateTeleportTarget(hit);
            }
            
            // Update arc visualization
            DrawTeleportArc(origin, direction, validTarget ? hit.point : origin + direction * maxArcDistance);
            
            // Update target indicator
            if (targetIndicator != null)
            {
                targetIndicator.SetActive(validTarget);
                if (validTarget)
                {
                    targetIndicator.transform.position = targetPosition;
                    targetIndicator.transform.rotation = targetRotation;
                }
            }
            
            // Update colors
            UpdateVisualFeedback(validTarget);
            OnTargetValidated?.Invoke(targetPosition, validTarget);
        }
        
        private bool CalculateArcHit(Vector3 origin, Vector3 direction, out RaycastHit hit)
        {
            Vector3 velocity = direction * arcVelocity;
            
            for (int i = 0; i < arcResolution - 1; i++)
            {
                float t = (float)i / arcResolution;
                float nextT = (float)(i + 1) / arcResolution;
                
                Vector3 point1 = CalculateArcPoint(origin, velocity, t);
                Vector3 point2 = CalculateArcPoint(origin, velocity, nextT);
                
                if (Physics.Raycast(point1, (point2 - point1).normalized, out hit,
                    Vector3.Distance(point1, point2), teleportLayerMask))
                {
                    return true;
                }
            }
            
            hit = new RaycastHit();
            return false;
        }
        
        private Vector3 CalculateArcPoint(Vector3 origin, Vector3 velocity, float time)
        {
            float actualTime = time * (maxArcDistance / arcVelocity);
            return origin + velocity * actualTime - 0.5f * Vector3.up * arcGravity * actualTime * actualTime;
        }
        
        private void DrawTeleportArc(Vector3 origin, Vector3 direction, Vector3 endpoint)
        {
            if (arcRenderer == null)
                return;
            
            Vector3 velocity = direction * arcVelocity;
            
            for (int i = 0; i < arcResolution; i++)
            {
                float t = (float)i / (arcResolution - 1);
                Vector3 point = CalculateArcPoint(origin, velocity, t);
                
                // Stop arc at endpoint
                if (Vector3.Distance(origin, point) > Vector3.Distance(origin, endpoint))
                {
                    point = endpoint;
                }
                
                arcRenderer.SetPosition(i, point);
            }
        }
        
        private bool ValidateTeleportTarget(RaycastHit hit)
        {
            // Check distance
            float distance = Vector3.Distance(xrRig.position, hit.point);
            if (distance < minTeleportDistance || distance > maxTeleportDistance)
            {
                return false;
            }
            
            // Check if requires teleport area
            if (requireTeleportAreas)
            {
                TeleportationArea area = hit.collider.GetComponent<TeleportationArea>();
                if (area == null)
                {
                    return false;
                }
            }
            
            // Check ground stability
            if (!CheckGroundStability(hit.point))
            {
                return false;
            }
            
            return true;
        }
        
        private bool CheckGroundStability(Vector3 position)
        {
            // Check if there's stable ground at the position
            return Physics.CheckSphere(position, groundCheckRadius, teleportLayerMask);
        }
        
        private void UpdateVisualFeedback(bool valid)
        {
            Color targetColor = valid ? validTargetColor : invalidTargetColor;
            
            if (arcRenderer != null)
            {
                arcRenderer.startColor = targetColor;
                arcRenderer.endColor = targetColor;
            }
            
            if (targetIndicator != null)
            {
                Renderer[] renderers = targetIndicator.GetComponentsInChildren<Renderer>();
                foreach (Renderer renderer in renderers)
                {
                    renderer.material.color = targetColor;
                }
            }
        }
        
        private void PerformTeleport(Vector3 position, Quaternion rotation)
        {
            if (xrRig == null)
                return;
            
            // Play teleport effect
            if (teleportEffectPrefab != null)
            {
                Instantiate(teleportEffectPrefab, xrRig.position, Quaternion.identity);
                Instantiate(teleportEffectPrefab, position, Quaternion.identity);
            }
            
            // Move XR rig
            xrRig.position = position;
            
            OnTeleportComplete?.Invoke(position);
            
            // Start cooldown
            StartCoroutine(TeleportCooldown());
        }
        
        private IEnumerator TeleportCooldown()
        {
            canTeleport = false;
            yield return new WaitForSeconds(teleportCooldown);
            canTeleport = true;
        }
        
        /// <summary>
        /// Request immediate teleport to position
        /// </summary>
        public bool RequestTeleport(Vector3 position)
        {
            if (!canTeleport)
                return false;
            
            RaycastHit hit;
            if (Physics.Raycast(position + Vector3.up * 2f, Vector3.down, out hit, 3f, teleportLayerMask))
            {
                if (ValidateTeleportTarget(hit))
                {
                    targetPosition = hit.point;
                    targetRotation = xrRig.rotation;
                    validTarget = true;
                    PerformTeleport(targetPosition, targetRotation);
                    return true;
                }
            }
            
            return false;
        }
        
        /// <summary>
        /// Check if teleporter is ready
        /// </summary>
        public bool CanTeleport() => canTeleport && !isTeleporting;
        
        /// <summary>
        /// Check if currently showing teleport arc
        /// </summary>
        public bool IsTeleporting() => isTeleporting;
    }
}
#endif
