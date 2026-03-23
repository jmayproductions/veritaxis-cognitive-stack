"""
Advanced Physics Systems Generator for Unity

Generates advanced physics mechanics:
- Rope & cable physics
- Destructible objects
- Ragdoll systems
- Vehicle physics
- Cloth simulation
- Fluid dynamics
- Advanced joints & constraints
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum


class PhysicsType(Enum):
    """Advanced physics system types"""
    ROPE = "rope"
    CABLE = "cable"
    CHAIN = "chain"
    DESTRUCTIBLE = "destructible"
    RAGDOLL = "ragdoll"
    VEHICLE = "vehicle"
    CLOTH = "cloth"
    FLUID = "fluid"
    SOFT_BODY = "soft_body"


@dataclass
class PhysicsScript:
    """Generated physics script"""
    filename: str
    namespace: str
    class_name: str
    base_class: str
    code: str
    dependencies: List[str]


class AdvancedPhysicsGenerator:
    """Generates Unity advanced physics systems"""
    
    def __init__(self):
        pass
    
    def generate_rope_physics(self, project_name: str, segments: int = 20) -> PhysicsScript:
        """Generate realistic rope/cable physics with verlet integration"""
        
        code = f'''    public class RopePhysics : MonoBehaviour
    {{
        [Header("Rope Settings")]
        [SerializeField] private int segments = {segments};
        [SerializeField] private float segmentLength = 0.2f;
        [SerializeField] private float ropeWidth = 0.1f;
        [SerializeField] private float ropeMass = 1f;
        
        [Header("Physics")]
        [SerializeField] private float gravity = 9.81f;
        [SerializeField] private float damping = 0.98f;
        [SerializeField] private int constraintIterations = 5;
        
        [Header("Rendering")]
        [SerializeField] private LineRenderer lineRenderer;
        [SerializeField] private Material ropeMaterial;
        
        [Header("Attachment")]
        [SerializeField] private Transform startAnchor;
        [SerializeField] private Transform endAnchor;
        [SerializeField] private bool attachEnd = true;
        
        private Vector3[] points;
        private Vector3[] previousPoints;
        private float[] masses;
        
        private void Start()
        {{
            InitializeRope();
            SetupLineRenderer();
        }}
        
        private void InitializeRope()
        {{
            points = new Vector3[segments + 1];
            previousPoints = new Vector3[segments + 1];
            masses = new float[segments + 1];
            
            // Initialize points in straight line
            Vector3 start = startAnchor != null ? startAnchor.position : transform.position;
            Vector3 end = endAnchor != null ? endAnchor.position : transform.position + Vector3.down * (segments * segmentLength);
            
            for (int i = 0; i <= segments; i++)
            {{
                float t = i / (float)segments;
                Vector3 position = Vector3.Lerp(start, end, t);
                
                points[i] = position;
                previousPoints[i] = position;
                masses[i] = ropeMass / segments;
            }}
        }}
        
        private void SetupLineRenderer()
        {{
            if (lineRenderer == null)
            {{
                lineRenderer = gameObject.AddComponent<LineRenderer>();
            }}
            
            lineRenderer.positionCount = segments + 1;
            lineRenderer.startWidth = ropeWidth;
            lineRenderer.endWidth = ropeWidth;
            
            if (ropeMaterial != null)
            {{
                lineRenderer.material = ropeMaterial;
            }}
        }}
        
        private void FixedUpdate()
        {{
            // Verlet integration
            SimulatePhysics(Time.fixedDeltaTime);
            
            // Apply constraints
            for (int i = 0; i < constraintIterations; i++)
            {{
                ApplyConstraints();
            }}
            
            // Update anchors
            UpdateAnchors();
            
            // Update rendering
            UpdateLineRenderer();
        }}
        
        private void SimulatePhysics(float deltaTime)
        {{
            for (int i = 0; i <= segments; i++)
            {{
                // Skip if anchored
                if (i == 0 && startAnchor != null) continue;
                if (i == segments && attachEnd && endAnchor != null) continue;
                
                // Verlet integration
                Vector3 velocity = points[i] - previousPoints[i];
                velocity *= damping;
                
                Vector3 newPosition = points[i] + velocity;
                
                // Apply gravity
                newPosition += Vector3.down * gravity * masses[i] * deltaTime * deltaTime;
                
                // Store previous position
                previousPoints[i] = points[i];
                points[i] = newPosition;
            }}
        }}
        
        private void ApplyConstraints()
        {{
            // Distance constraints between segments
            for (int i = 0; i < segments; i++)
            {{
                Vector3 delta = points[i + 1] - points[i];
                float distance = delta.magnitude;
                float difference = (distance - segmentLength) / distance;
                
                Vector3 offset = delta * difference * 0.5f;
                
                // Apply constraint
                if (i > 0 || startAnchor == null)
                {{
                    points[i] += offset;
                }}
                
                if (i < segments - 1 || !attachEnd || endAnchor == null)
                {{
                    points[i + 1] -= offset;
                }}
            }}
        }}
        
        private void UpdateAnchors()
        {{
            // Lock start to anchor
            if (startAnchor != null)
            {{
                points[0] = startAnchor.position;
                previousPoints[0] = startAnchor.position;
            }}
            
            // Lock end to anchor if attached
            if (attachEnd && endAnchor != null)
            {{
                points[segments] = endAnchor.position;
                previousPoints[segments] = endAnchor.position;
            }}
        }}
        
        private void UpdateLineRenderer()
        {{
            if (lineRenderer != null)
            {{
                for (int i = 0; i <= segments; i++)
                {{
                    lineRenderer.SetPosition(i, points[i]);
                }}
            }}
        }}
        
        // Public API
        public void CutRope(int atSegment)
        {{
            if (atSegment <= 0 || atSegment >= segments) return;
            
            // Create two separate ropes
            // Implementation would instantiate new rope objects
            Debug.Log($"Rope cut at segment {{atSegment}}");
            
            // For now, detach end
            attachEnd = false;
            endAnchor = null;
        }}
        
        public void AttachObject(GameObject obj, int atSegment)
        {{
            if (atSegment < 0 || atSegment > segments) return;
            
            // Attach object at specific segment
            obj.transform.position = points[atSegment];
            obj.transform.SetParent(transform);
            
            // Could add as new anchor point
        }}
        
        public Vector3 GetPointPosition(int index)
        {{
            if (index < 0 || index > segments) return Vector3.zero;
            return points[index];
        }}
        
        public float GetRopeLength()
        {{
            float length = 0f;
            for (int i = 0; i < segments; i++)
            {{
                length += Vector3.Distance(points[i], points[i + 1]);
            }}
            return length;
        }}
    }}'''
        
        return PhysicsScript(
            filename="RopePhysics.cs",
            namespace=f"{project_name}.Physics",
            class_name="RopePhysics",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine"
            ]
        )
    
    def generate_destructible_object(self, project_name: str) -> PhysicsScript:
        """Generate destructible object with fracture system"""
        
        code = '''    public class DestructibleObject : MonoBehaviour
    {
        [Header("Destruction Settings")]
        [SerializeField] private float destructionThreshold = 100f;
        [SerializeField] private GameObject fracturedPrefab;
        [SerializeField] private bool autoGenerateFractures = true;
        
        [Header("Fracture Settings")]
        [SerializeField] private int fractureCount = 8;
        [SerializeField] private float explosionForce = 500f;
        [SerializeField] private float explosionRadius = 5f;
        
        [Header("Effects")]
        [SerializeField] private GameObject destructionEffect;
        [SerializeField] private AudioClip destructionSound;
        [SerializeField] private float debrisLifetime = 10f;
        
        private float accumulatedDamage = 0f;
        private bool isDestroyed = false;
        private Renderer objectRenderer;
        private Collider objectCollider;
        
        private void Start()
        {
            objectRenderer = GetComponent<Renderer>();
            objectCollider = GetComponent<Collider>();
            
            if (autoGenerateFractures && fracturedPrefab == null)
            {
                GenerateFractures();
            }
        }
        
        private void OnCollisionEnter(Collision collision)
        {
            if (isDestroyed) return;
            
            // Calculate impact damage
            float impactForce = collision.impulse.magnitude;
            ApplyDamage(impactForce);
        }
        
        public void ApplyDamage(float damage)
        {
            if (isDestroyed) return;
            
            accumulatedDamage += damage;
            
            // Visual feedback (cracks, etc.)
            UpdateDamageVisuals();
            
            // Check if should destroy
            if (accumulatedDamage >= destructionThreshold)
            {
                Destroy();
            }
        }
        
        private void UpdateDamageVisuals()
        {
            // Lerp material to damaged state
            float damagePercent = accumulatedDamage / destructionThreshold;
            
            if (objectRenderer != null)
            {
                // Could lerp emission, color, etc.
                // For now just log
                Debug.Log($"Damage: {damagePercent:P0}");
            }
        }
        
        private void Destroy()
        {
            if (isDestroyed) return;
            isDestroyed = true;
            
            // Spawn fractured pieces
            if (fracturedPrefab != null)
            {
                SpawnFractures();
            }
            else
            {
                // Generate procedural fractures
                GenerateAndSpawnFractures();
            }
            
            // Spawn effects
            SpawnEffects();
            
            // Play sound
            PlayDestructionSound();
            
            // Destroy original object
            Destroy(gameObject);
        }
        
        private void GenerateFractures()
        {
            // This would use a Voronoi fracture algorithm
            // For now, placeholder
            Debug.Log("Generating fracture pattern...");
        }
        
        private void SpawnFractures()
        {
            Vector3 center = transform.position;
            
            // Instantiate prefab
            GameObject fractured = Instantiate(fracturedPrefab, center, transform.rotation);
            
            // Apply explosion force to all child pieces
            Rigidbody[] pieces = fractured.GetComponentsInChildren<Rigidbody>();
            
            foreach (var piece in pieces)
            {
                piece.AddExplosionForce(explosionForce, center, explosionRadius);
                
                // Add slight random rotation
                piece.AddTorque(Random.insideUnitSphere * explosionForce * 0.1f);
                
                // Destroy after lifetime
                Destroy(piece.gameObject, debrisLifetime);
            }
        }
        
        private void GenerateAndSpawnFractures()
        {
            // Procedural fracture generation
            Vector3 center = transform.position;
            Bounds bounds = objectRenderer != null ? objectRenderer.bounds : new Bounds(center, Vector3.one);
            
            for (int i = 0; i < fractureCount; i++)
            {
                // Create chunk
                GameObject chunk = GameObject.CreatePrimitive(PrimitiveType.Cube);
                chunk.name = $"Debris_{i}";
                
                // Random position within bounds
                Vector3 randomPos = new Vector3(
                    Random.Range(bounds.min.x, bounds.max.x),
                    Random.Range(bounds.min.y, bounds.max.y),
                    Random.Range(bounds.min.z, bounds.max.z)
                );
                chunk.transform.position = randomPos;
                
                // Random size
                float size = bounds.size.magnitude / fractureCount;
                chunk.transform.localScale = Vector3.one * size * Random.Range(0.5f, 1.5f);
                
                // Add physics
                Rigidbody rb = chunk.GetComponent<Rigidbody>();
                if (rb == null) rb = chunk.AddComponent<Rigidbody>();
                
                rb.mass = 1f / fractureCount;
                rb.AddExplosionForce(explosionForce, center, explosionRadius);
                rb.AddTorque(Random.insideUnitSphere * explosionForce * 0.1f);
                
                // Copy material
                if (objectRenderer != null)
                {
                    chunk.GetComponent<Renderer>().material = objectRenderer.material;
                }
                
                // Cleanup
                Destroy(chunk, debrisLifetime);
            }
        }
        
        private void SpawnEffects()
        {
            if (destructionEffect != null)
            {
                GameObject effect = Instantiate(destructionEffect, transform.position, Quaternion.identity);
                Destroy(effect, 5f);
            }
        }
        
        private void PlayDestructionSound()
        {
            if (destructionSound != null)
            {
                AudioSource.PlayClipAtPoint(destructionSound, transform.position);
            }
        }
        
        // Public API
        public float GetDamagePercent()
        {
            return accumulatedDamage / destructionThreshold;
        }
        
        public void Repair(float amount)
        {
            accumulatedDamage = Mathf.Max(0, accumulatedDamage - amount);
            UpdateDamageVisuals();
        }
        
        public void SetIndestructible(bool indestructible)
        {
            if (indestructible)
            {
                destructionThreshold = float.MaxValue;
            }
        }
    }'''
        
        return PhysicsScript(
            filename="DestructibleObject.cs",
            namespace=f"{project_name}.Physics",
            class_name="DestructibleObject",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine"
            ]
        )
    
    def generate_ragdoll_system(self, project_name: str) -> PhysicsScript:
        """Generate advanced ragdoll system with blending"""
        
        code = '''    public class RagdollSystem : MonoBehaviour
    {
        [Header("Ragdoll Settings")]
        [SerializeField] private bool startActive = false;
        [SerializeField] private float transitionDuration = 0.3f;
        
        [Header("Physics")]
        [SerializeField] private float ragdollMass = 70f;
        [SerializeField] private float jointSpring = 0f;
        [SerializeField] private float jointDamping = 0f;
        
        [Header("References")]
        [SerializeField] private Animator animator;
        [SerializeField] private Rigidbody rootRigidbody;
        
        private Rigidbody[] ragdollRigidbodies;
        private CharacterJoint[] ragdollJoints;
        private Collider[] ragdollColliders;
        
        private bool isRagdollActive = false;
        private float transitionTimer = 0f;
        
        // Store animated pose for blending
        private Transform[] bones;
        private Vector3[] animatedPositions;
        private Quaternion[] animatedRotations;
        
        private void Start()
        {
            SetupRagdoll();
            
            if (!startActive)
            {
                DisableRagdoll();
            }
            else
            {
                EnableRagdoll();
            }
        }
        
        private void SetupRagdoll()
        {
            if (animator == null)
            {
                animator = GetComponent<Animator>();
            }
            
            // Get all ragdoll components
            ragdollRigidbodies = GetComponentsInChildren<Rigidbody>();
            ragdollJoints = GetComponentsInChildren<CharacterJoint>();
            ragdollColliders = GetComponentsInChildren<Collider>();
            
            // Store bone transforms
            bones = new Transform[ragdollRigidbodies.Length];
            for (int i = 0; i < ragdollRigidbodies.Length; i++)
            {
                bones[i] = ragdollRigidbodies[i].transform;
            }
            
            animatedPositions = new Vector3[bones.Length];
            animatedRotations = new Quaternion[bones.Length];
            
            Debug.Log($"Ragdoll setup: {ragdollRigidbodies.Length} bones");
        }
        
        public void EnableRagdoll(Vector3 force = default, Vector3 position = default)
        {
            if (isRagdollActive) return;
            
            isRagdollActive = true;
            transitionTimer = 0f;
            
            // Disable animator
            if (animator != null)
            {
                animator.enabled = false;
            }
            
            // Enable physics
            foreach (var rb in ragdollRigidbodies)
            {
                rb.isKinematic = false;
                rb.detectCollisions = true;
            }
            
            foreach (var col in ragdollColliders)
            {
                col.enabled = true;
            }
            
            // Apply force if specified
            if (force != Vector3.zero)
            {
                ApplyForce(force, position);
            }
            
            Debug.Log("Ragdoll enabled");
        }
        
        public void DisableRagdoll()
        {
            if (!isRagdollActive) return;
            
            isRagdollActive = false;
            transitionTimer = 0f;
            
            // Enable animator
            if (animator != null)
            {
                animator.enabled = true;
            }
            
            // Disable physics
            foreach (var rb in ragdollRigidbodies)
            {
                rb.isKinematic = true;
                rb.detectCollisions = false;
                rb.velocity = Vector3.zero;
                rb.angularVelocity = Vector3.zero;
            }
            
            foreach (var col in ragdollColliders)
            {
                col.enabled = false;
            }
            
            Debug.Log("Ragdoll disabled");
        }
        
        public void BlendToAnimation()
        {
            if (!isRagdollActive) return;
            
            StartCoroutine(BlendToAnimationCoroutine());
        }
        
        private System.Collections.IEnumerator BlendToAnimationCoroutine()
        {
            // Store ragdoll pose
            Vector3[] ragdollPositions = new Vector3[bones.Length];
            Quaternion[] ragdollRotations = new Quaternion[bones.Length];
            
            for (int i = 0; i < bones.Length; i++)
            {
                ragdollPositions[i] = bones[i].position;
                ragdollRotations[i] = bones[i].rotation;
            }
            
            // Enable animator to get target pose
            if (animator != null)
            {
                animator.enabled = true;
            }
            
            // Disable ragdoll physics during blend
            foreach (var rb in ragdollRigidbodies)
            {
                rb.isKinematic = true;
            }
            
            // Blend over time
            float elapsed = 0f;
            
            while (elapsed < transitionDuration)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / transitionDuration;
                
                // Get current animated pose
                yield return null;  // Wait for animator update
                
                for (int i = 0; i < bones.Length; i++)
                {
                    animatedPositions[i] = bones[i].position;
                    animatedRotations[i] = bones[i].rotation;
                }
                
                // Lerp between ragdoll and animated
                for (int i = 0; i < bones.Length; i++)
                {
                    bones[i].position = Vector3.Lerp(ragdollPositions[i], animatedPositions[i], t);
                    bones[i].rotation = Quaternion.Slerp(ragdollRotations[i], animatedRotations[i], t);
                }
                
                yield return null;
            }
            
            // Fully disable ragdoll
            DisableRagdoll();
        }
        
        public void ApplyForce(Vector3 force, Vector3 position)
        {
            if (!isRagdollActive) return;
            
            // Find closest bone to impact point
            Rigidbody closestRb = ragdollRigidbodies[0];
            float closestDistance = Vector3.Distance(position, closestRb.position);
            
            foreach (var rb in ragdollRigidbodies)
            {
                float distance = Vector3.Distance(position, rb.position);
                if (distance < closestDistance)
                {
                    closestDistance = distance;
                    closestRb = rb;
                }
            }
            
            // Apply force to closest bone
            closestRb.AddForceAtPosition(force, position, ForceMode.Impulse);
        }
        
        public void ApplyExplosion(Vector3 explosionPosition, float explosionForce, float explosionRadius)
        {
            if (!isRagdollActive)
            {
                EnableRagdoll();
            }
            
            foreach (var rb in ragdollRigidbodies)
            {
                rb.AddExplosionForce(explosionForce, explosionPosition, explosionRadius);
            }
        }
        
        // Public API
        public bool IsRagdollActive => isRagdollActive;
        
        public void SetRagdollMass(float mass)
        {
            ragdollMass = mass;
            float boneMass = mass / ragdollRigidbodies.Length;
            
            foreach (var rb in ragdollRigidbodies)
            {
                rb.mass = boneM;
            }
        }
    }'''
        
        return PhysicsScript(
            filename="RagdollSystem.cs",
            namespace=f"{project_name}.Physics",
            class_name="RagdollSystem",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "System.Collections"
            ]
        )
    
    def generate_vehicle_physics(self, project_name: str) -> PhysicsScript:
        """Generate arcade-style vehicle physics"""
        
        code = '''    public class VehiclePhysics : MonoBehaviour
    {
        [Header("Wheel Settings")]
        [SerializeField] private WheelCollider[] wheelColliders;
        [SerializeField] private Transform[] wheelMeshes;
        
        [Header("Engine")]
        [SerializeField] private float maxMotorTorque = 1500f;
        [SerializeField] private float maxSteeringAngle = 30f;
        [SerializeField] private float brakeTorque = 3000f;
        
        [Header("Physics")]
        [SerializeField] private float centerOfMassOffset = -0.5f;
        [SerializeField] private float downforce = 100f;
        [SerializeField] private float antiRoll = 5000f;
        
        [Header("Input")]
        [SerializeField] private string verticalAxis = "Vertical";
        [SerializeField] private string horizontalAxis = "Horizontal";
        [SerializeField] private KeyCode brakeKey = KeyCode.Space;
        
        private Rigidbody rb;
        private float currentSpeed;
        
        private void Start()
        {
            rb = GetComponent<Rigidbody>();
            
            // Lower center of mass for stability
            rb.centerOfMass += Vector3.up * centerOfMassOffset;
        }
        
        private void FixedUpdate()
        {
            HandleInput();
            ApplyDownforce();
            ApplyAntiRoll();
            UpdateWheelMeshes();
            
            currentSpeed = rb.velocity.magnitude * 3.6f;  // km/h
        }
        
        private void HandleInput()
        {
            float motor = Input.GetAxis(verticalAxis) * maxMotorTorque;
            float steering = Input.GetAxis(horizontalAxis) * maxSteeringAngle;
            bool braking = Input.GetKey(brakeKey);
            
            // Apply motor torque to rear wheels (RWD)
            wheelColliders[2].motorTorque = motor;
            wheelColliders[3].motorTorque = motor;
            
            // Apply steering to front wheels
            wheelColliders[0].steerAngle = steering;
            wheelColliders[1].steerAngle = steering;
            
            // Apply brakes
            if (braking)
            {
                foreach (var wheel in wheelColliders)
                {
                    wheel.brakeTorque = brakeTorque;
                }
            }
            else
            {
                foreach (var wheel in wheelColliders)
                {
                    wheel.brakeTorque = 0f;
                }
            }
        }
        
        private void ApplyDownforce()
        {
            // Add downforce based on speed
            float force = downforce * currentSpeed;
            rb.AddForce(-transform.up * force);
        }
        
        private void ApplyAntiRoll()
        {
            // Anti-roll bars (prevent tipping)
            ApplyAntiRollBar(wheelColliders[0], wheelColliders[1]);
            ApplyAntiRollBar(wheelColliders[2], wheelColliders[3]);
        }
        
        private void ApplyAntiRollBar(WheelCollider leftWheel, WheelCollider rightWheel)
        {
            WheelHit leftHit, rightHit;
            bool leftGrounded = leftWheel.GetGroundHit(out leftHit);
            bool rightGrounded = rightWheel.GetGroundHit(out rightHit);
            
            if (!leftGrounded && !rightGrounded) return;
            
            float leftTravel = 1f;
            float rightTravel = 1f;
            
            if (leftGrounded)
                leftTravel = (-leftWheel.transform.InverseTransformPoint(leftHit.point).y - leftWheel.radius) / leftWheel.suspensionDistance;
            
            if (rightGrounded)
                rightTravel = (-rightWheel.transform.InverseTransformPoint(rightHit.point).y - rightWheel.radius) / rightWheel.suspensionDistance;
            
            float antiRollForce = (leftTravel - rightTravel) * antiRoll;
            
            if (leftGrounded)
                rb.AddForceAtPosition(leftWheel.transform.up * -antiRollForce, leftWheel.transform.position);
            
            if (rightGrounded)
                rb.AddForceAtPosition(rightWheel.transform.up * antiRollForce, rightWheel.transform.position);
        }
        
        private void UpdateWheelMeshes()
        {
            for (int i = 0; i < wheelColliders.Length; i++)
            {
                if (i >= wheelMeshes.Length || wheelMeshes[i] == null) continue;
                
                Vector3 position;
                Quaternion rotation;
                
                wheelColliders[i].GetWorldPose(out position, out rotation);
                
                wheelMeshes[i].position = position;
                wheelMeshes[i].rotation = rotation;
            }
        }
        
        public float GetSpeedKPH() => currentSpeed;
        public float GetSpeedMPH() => currentSpeed * 0.621371f;
    }'''
        
        return PhysicsScript(
            filename="VehiclePhysics.cs",
            namespace=f"{project_name}.Physics",
            class_name="VehiclePhysics",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine"
            ]
        )
