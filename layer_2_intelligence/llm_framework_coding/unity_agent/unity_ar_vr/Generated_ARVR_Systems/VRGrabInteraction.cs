#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;

namespace ARVRSystems.VRSystems
{
    /// <summary>
    /// VR grab and object manipulation system
    /// Supports physics-based grabs and snap points
    /// Compatible with XR Interaction Toolkit
    /// 
    /// Usage:
    /// - Attach to grabbable objects
    /// - Configure grab settings
    /// - Works with XR controllers
    /// 
    /// Example:
    /// grabInteraction.OnGrabbed += HandleObjectGrabbed;
    /// grabInteraction.OnReleased += HandleObjectReleased;
    /// grabInteraction.SetGrabType(GrabType.Physics);
    /// </summary>
    [RequireComponent(typeof(Rigidbody))]
    public class VRGrabInteraction : MonoBehaviour
    {
        public enum GrabType { Kinematic, Physics, Distance }
        
        [Header("Grab Settings")]
        [SerializeField] private GrabType grabType = GrabType.Physics;
        [SerializeField] private bool twoHandGrab = false;
        [SerializeField] private Transform grabPoint;
        
        [Header("Physics Settings")]
        [SerializeField] private float throwVelocityScale = 1.5f;
        [SerializeField] private float throwAngularVelocityScale = 1f;
        [SerializeField] private float grabDamping = 5f;
        
        [Header("Snap Points")]
        [SerializeField] private bool useSnapPoints = false;
        [SerializeField] private Transform[] snapPoints;
        [SerializeField] private float snapDistance = 0.2f;
        
        [Header("Hand Poses")]
        [SerializeField] private bool useCustomHandPose = false;
        [SerializeField] private HandPoseData leftHandPose;
        [SerializeField] private HandPoseData rightHandPose;
        
        private Rigidbody rb;
        private bool isGrabbed = false;
        private Transform grabbingHand;
        private Transform secondaryHand;
        private Vector3 previousPosition;
        private Quaternion previousRotation;
        private Vector3 velocityTracker;
        private Vector3 angularVelocityTracker;
        
        // Events
        public System.Action<Transform> OnGrabbed;
        public System.Action<Transform> OnReleased;
        public System.Action<Transform> OnSecondHandGrab;
        public System.Action<Transform> OnSecondHandRelease;
        
        [System.Serializable]
        public class HandPoseData
        {
            public Vector3 position;
            public Quaternion rotation;
        }
        
        private void Awake()
        {
            rb = GetComponent<Rigidbody>();
            InitializeGrabInteraction();
        }
        
        private void InitializeGrabInteraction()
        {
            if (grabPoint == null)
            {
                grabPoint = transform;
            }
            
            previousPosition = transform.position;
            previousRotation = transform.rotation;
        }
        
        private void FixedUpdate()
        {
            if (isGrabbed && grabType == GrabType.Physics)
            {
                UpdatePhysicsGrab();
            }
            
            UpdateVelocityTracking();
        }
        
        private void UpdatePhysicsGrab()
        {
            if (grabbingHand == null)
                return;
            
            // Calculate target position
            Vector3 targetPosition = grabbingHand.position;
            if (grabPoint != transform)
            {
                targetPosition = grabbingHand.position - (grabPoint.position - transform.position);
            }
            
            // Apply physics-based movement
            Vector3 positionDelta = targetPosition - rb.position;
            Vector3 velocity = positionDelta / Time.fixedDeltaTime;
            rb.velocity = Vector3.Lerp(rb.velocity, velocity, grabDamping * Time.fixedDeltaTime);
            
            // Apply rotation
            Quaternion targetRotation = grabbingHand.rotation;
            if (grabPoint != transform)
            {
                targetRotation *= Quaternion.Inverse(grabPoint.localRotation);
            }
            
            Quaternion rotationDelta = targetRotation * Quaternion.Inverse(rb.rotation);
            rotationDelta.ToAngleAxis(out float angle, out Vector3 axis);
            if (angle > 180f) angle -= 360f;
            
            Vector3 angularVelocity = axis * (angle * Mathf.Deg2Rad) / Time.fixedDeltaTime;
            rb.angularVelocity = Vector3.Lerp(rb.angularVelocity, angularVelocity, grabDamping * Time.fixedDeltaTime);
        }
        
        private void UpdateVelocityTracking()
        {
            // Track velocity for throwing
            velocityTracker = (transform.position - previousPosition) / Time.fixedDeltaTime;
            
            Quaternion deltaRotation = transform.rotation * Quaternion.Inverse(previousRotation);
            deltaRotation.ToAngleAxis(out float angle, out Vector3 axis);
            if (angle > 180f) angle -= 360f;
            angularVelocityTracker = axis * (angle * Mathf.Deg2Rad) / Time.fixedDeltaTime;
            
            previousPosition = transform.position;
            previousRotation = transform.rotation;
        }
        
        /// <summary>
        /// Grab the object with specified hand
        /// </summary>
        public void Grab(Transform hand)
        {
            if (isGrabbed)
            {
                // Two-hand grab
                if (twoHandGrab && secondaryHand == null && hand != grabbingHand)
                {
                    secondaryHand = hand;
                    OnSecondHandGrab?.Invoke(hand);
                }
                return;
            }
            
            isGrabbed = true;
            grabbingHand = hand;
            
            // Configure rigidbody based on grab type
            if (grabType == GrabType.Kinematic)
            {
                rb.isKinematic = true;
                transform.SetParent(hand);
            }
            else if (grabType == GrabType.Physics)
            {
                rb.useGravity = false;
            }
            
            OnGrabbed?.Invoke(hand);
        }
        
        /// <summary>
        /// Release the object from specified hand
        /// </summary>
        public void Release(Transform hand)
        {
            if (hand == secondaryHand)
            {
                // Release secondary hand
                secondaryHand = null;
                OnSecondHandRelease?.Invoke(hand);
                return;
            }
            
            if (hand != grabbingHand)
                return;
            
            isGrabbed = false;
            
            // Release object
            if (grabType == GrabType.Kinematic)
            {
                transform.SetParent(null);
                rb.isKinematic = false;
            }
            
            rb.useGravity = true;
            
            // Apply throw velocity
            rb.velocity = velocityTracker * throwVelocityScale;
            rb.angularVelocity = angularVelocityTracker * throwAngularVelocityScale;
            
            grabbingHand = null;
            secondaryHand = null;
            
            OnReleased?.Invoke(hand);
        }
        
        /// <summary>
        /// Check for nearby snap points
        /// </summary>
        public Transform FindNearestSnapPoint(Vector3 position)
        {
            if (!useSnapPoints || snapPoints == null || snapPoints.Length == 0)
                return null;
            
            Transform nearest = null;
            float minDistance = snapDistance;
            
            foreach (Transform snap in snapPoints)
            {
                float distance = Vector3.Distance(position, snap.position);
                if (distance < minDistance)
                {
                    minDistance = distance;
                    nearest = snap;
                }
            }
            
            return nearest;
        }
        
        /// <summary>
        /// Snap object to specific snap point
        /// </summary>
        public void SnapToPoint(Transform snapPoint)
        {
            transform.position = snapPoint.position;
            transform.rotation = snapPoint.rotation;
            rb.velocity = Vector3.zero;
            rb.angularVelocity = Vector3.zero;
        }
        
        /// <summary>
        /// Check if object is currently grabbed
        /// </summary>
        public bool IsGrabbed() => isGrabbed;
        
        /// <summary>
        /// Check if object is grabbed with two hands
        /// </summary>
        public bool IsTwoHandGrab() => isGrabbed && secondaryHand != null;
        
        /// <summary>
        /// Get the hand currently grabbing the object
        /// </summary>
        public Transform GetGrabbingHand() => grabbingHand;
        
        /// <summary>
        /// Set grab type
        /// </summary>
        public void SetGrabType(GrabType type)
        {
            grabType = type;
        }
    }
}
#endif
