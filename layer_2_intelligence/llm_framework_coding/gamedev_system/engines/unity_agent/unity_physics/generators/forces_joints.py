"""
Unity Physics System - Forces & Joints Generator
Module #180

Generates force application and joint constraint systems.
"""


class ForcesJointsGenerator:
    """Generator for forces and joints systems"""
    
    def generate_force_applier(self) -> str:
        """
        Generate Force Applier
        
        Advanced force application system
        """
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Force Applier - Advanced force application system
/// Part of Module #180: Unity Physics System
/// </summary>
public class ForceApplier : MonoBehaviour
{
    [Header("Target")]
    [SerializeField] private Rigidbody targetRigidbody;
    
    [Header("Continuous Forces")]
    [SerializeField] private Vector3 constantForce = Vector3.zero;
    [SerializeField] private Vector3 constantTorque = Vector3.zero;
    [SerializeField] private bool applyInLocalSpace = false;
    
    [Header("Wind")]
    [SerializeField] private bool enableWind = false;
    [SerializeField] private Vector3 windDirection = Vector3.right;
    [SerializeField] private float windStrength = 10f;
    [SerializeField] private float windVariation = 0.5f;
    [SerializeField] private float windFrequency = 1f;
    
    [Header("Buoyancy")]
    [SerializeField] private bool enableBuoyancy = false;
    [SerializeField] private float waterLevel = 0f;
    [SerializeField] private float buoyancyForce = 10f;
    [SerializeField] private float waterDrag = 2f;
    
    [Header("Magnetism")]
    [SerializeField] private bool enableMagnetism = false;
    [SerializeField] private Transform magneticTarget;
    [SerializeField] private float magneticForce = 100f;
    [SerializeField] private float magneticRange = 10f;
    [SerializeField] private bool attractMode = true;
    
    [Header("Orbital")]
    [SerializeField] private bool enableOrbitalForce = false;
    [SerializeField] private Transform orbitalCenter;
    [SerializeField] private float orbitalSpeed = 5f;
    [SerializeField] private float orbitalRadius = 5f;
    
    private float windTimer;
    private Vector3 currentWindForce;
    
    private void Awake()
    {
        if (targetRigidbody == null)
        {
            targetRigidbody = GetComponent<Rigidbody>();
        }
    }
    
    private void FixedUpdate()
    {
        if (targetRigidbody == null)
            return;
        
        ApplyContinuousForces();
        
        if (enableWind)
        {
            ApplyWind();
        }
        
        if (enableBuoyancy)
        {
            ApplyBuoyancy();
        }
        
        if (enableMagnetism && magneticTarget != null)
        {
            ApplyMagnetism();
        }
        
        if (enableOrbitalForce && orbitalCenter != null)
        {
            ApplyOrbitalForce();
        }
    }
    
    /// <summary>
    /// Apply continuous forces
    /// </summary>
    private void ApplyContinuousForces()
    {
        if (constantForce != Vector3.zero)
        {
            if (applyInLocalSpace)
            {
                targetRigidbody.AddRelativeForce(constantForce, ForceMode.Force);
            }
            else
            {
                targetRigidbody.AddForce(constantForce, ForceMode.Force);
            }
        }
        
        if (constantTorque != Vector3.zero)
        {
            if (applyInLocalSpace)
            {
                targetRigidbody.AddRelativeTorque(constantTorque, ForceMode.Force);
            }
            else
            {
                targetRigidbody.AddTorque(constantTorque, ForceMode.Force);
            }
        }
    }
    
    /// <summary>
    /// Apply wind force
    /// </summary>
    private void ApplyWind()
    {
        windTimer += Time.fixedDeltaTime * windFrequency;
        
        // Vary wind strength using Perlin noise
        float noiseValue = Mathf.PerlinNoise(windTimer, 0f);
        float variation = Mathf.Lerp(-windVariation, windVariation, noiseValue);
        float currentStrength = windStrength + (windStrength * variation);
        
        currentWindForce = windDirection.normalized * currentStrength;
        targetRigidbody.AddForce(currentWindForce, ForceMode.Force);
    }
    
    /// <summary>
    /// Apply buoyancy force
    /// </summary>
    private void ApplyBuoyancy()
    {
        float objectDepth = waterLevel - transform.position.y;
        
        if (objectDepth > 0)
        {
            // Object is underwater
            float submersionRatio = Mathf.Clamp01(objectDepth / 2f);
            float buoyancy = buoyancyForce * submersionRatio;
            
            targetRigidbody.AddForce(Vector3.up * buoyancy, ForceMode.Force);
            
            // Apply water drag
            targetRigidbody.drag = waterDrag;
            targetRigidbody.angularDrag = waterDrag * 0.5f;
        }
        else
        {
            // Object is above water
            targetRigidbody.drag = 0f;
            targetRigidbody.angularDrag = 0.05f;
        }
    }
    
    /// <summary>
    /// Apply magnetic force
    /// </summary>
    private void ApplyMagnetism()
    {
        Vector3 direction = magneticTarget.position - transform.position;
        float distance = direction.magnitude;
        
        if (distance <= magneticRange)
        {
            // Force diminishes with distance (inverse square law)
            float forceMagnitude = magneticForce / (distance * distance + 1f);
            
            if (!attractMode)
            {
                forceMagnitude = -forceMagnitude;
            }
            
            Vector3 force = direction.normalized * forceMagnitude;
            targetRigidbody.AddForce(force, ForceMode.Force);
        }
    }
    
    /// <summary>
    /// Apply orbital force
    /// </summary>
    private void ApplyOrbitalForce()
    {
        Vector3 toCenter = orbitalCenter.position - transform.position;
        float currentDistance = toCenter.magnitude;
        
        // Centripetal force
        Vector3 centripetalDirection = toCenter.normalized;
        float centripetalForce = targetRigidbody.mass * orbitalSpeed * orbitalSpeed / currentDistance;
        targetRigidbody.AddForce(centripetalDirection * centripetalForce, ForceMode.Force);
        
        // Tangential velocity
        Vector3 tangent = Vector3.Cross(toCenter, Vector3.up).normalized;
        targetRigidbody.AddForce(tangent * orbitalSpeed, ForceMode.Acceleration);
    }
    
    /// <summary>
    /// Apply impulse force
    /// </summary>
    public void ApplyImpulse(Vector3 force)
    {
        if (targetRigidbody != null)
        {
            targetRigidbody.AddForce(force, ForceMode.Impulse);
        }
    }
    
    /// <summary>
    /// Apply explosion force
    /// </summary>
    public void ApplyExplosion(Vector3 explosionPosition, float explosionForce, float explosionRadius)
    {
        if (targetRigidbody != null)
        {
            targetRigidbody.AddExplosionForce(explosionForce, explosionPosition, explosionRadius);
        }
    }
    
    /// <summary>
    /// Apply force at position
    /// </summary>
    public void ApplyForceAtPosition(Vector3 force, Vector3 position)
    {
        if (targetRigidbody != null)
        {
            targetRigidbody.AddForceAtPosition(force, position, ForceMode.Force);
        }
    }
    
    /// <summary>
    /// Launch object
    /// </summary>
    public void Launch(Vector3 direction, float power)
    {
        if (targetRigidbody != null)
        {
            targetRigidbody.velocity = Vector3.zero;
            targetRigidbody.AddForce(direction.normalized * power, ForceMode.VelocityChange);
        }
    }
    
    /// <summary>
    /// Stop all motion
    /// </summary>
    public void StopMotion()
    {
        if (targetRigidbody != null)
        {
            targetRigidbody.velocity = Vector3.zero;
            targetRigidbody.angularVelocity = Vector3.zero;
        }
    }
    
    /// <summary>
    /// Set velocity directly
    /// </summary>
    public void SetVelocity(Vector3 velocity)
    {
        if (targetRigidbody != null)
        {
            targetRigidbody.velocity = velocity;
        }
    }
    
    /// <summary>
    /// Add velocity
    /// </summary>
    public void AddVelocity(Vector3 velocityChange)
    {
        if (targetRigidbody != null)
        {
            targetRigidbody.velocity += velocityChange;
        }
    }
    
    /// <summary>
    /// Apply drag force
    /// </summary>
    public void ApplyDrag(float dragCoefficient)
    {
        if (targetRigidbody != null)
        {
            Vector3 dragForce = -targetRigidbody.velocity * dragCoefficient;
            targetRigidbody.AddForce(dragForce, ForceMode.Force);
        }
    }
    
    /// <summary>
    /// Get current wind force
    /// </summary>
    public Vector3 GetWindForce() => currentWindForce;
}
'''
    
    def generate_joint_manager(self) -> str:
        """
        Generate Joint Manager
        
        Dynamic joint creation and constraint system
        """
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Joint Manager - Dynamic joint and constraint system
/// Part of Module #180: Unity Physics System
/// </summary>
public class JointManager : MonoBehaviour
{
    [Header("Joint Settings")]
    [SerializeField] private float breakForce = 1000f;
    [SerializeField] private float breakTorque = 1000f;
    [SerializeField] private bool enableCollisionBetweenBodies = false;
    
    [Header("Hinge Settings")]
    [SerializeField] private float hingeSpring = 0f;
    [SerializeField] private float hingeDamper = 0f;
    [SerializeField] private float hingeTargetPosition = 0f;
    [SerializeField] private bool useHingeLimits = true;
    [SerializeField] private float hingeMinLimit = -90f;
    [SerializeField] private float hingeMaxLimit = 90f;
    
    [Header("Spring Settings")]
    [SerializeField] private float springForce = 100f;
    [SerializeField] private float springDamper = 10f;
    [SerializeField] private float springMinDistance = 0f;
    [SerializeField] private float springMaxDistance = 10f;
    
    [Header("Fixed Settings")]
    [SerializeField] private float fixedMassScale = 1f;
    [SerializeField] private float fixedConnectedMassScale = 1f;
    
    private List<Joint> createdJoints;
    private Dictionary<Joint, JointData> jointDataMap;
    
    [System.Serializable]
    public class JointData
    {
        public Joint joint;
        public Rigidbody connectedBody;
        public Vector3 anchorPosition;
        public float creationTime;
        public bool isBroken;
    }
    
    public enum JointType
    {
        Fixed,
        Hinge,
        Spring,
        Character,
        Configurable
    }
    
    private void Awake()
    {
        createdJoints = new List<Joint>();
        jointDataMap = new Dictionary<Joint, JointData>();
    }
    
    /// <summary>
    /// Create joint between two rigidbodies
    /// </summary>
    public Joint CreateJoint(Rigidbody bodyA, Rigidbody bodyB, JointType type, Vector3 anchorPosition)
    {
        if (bodyA == null)
            return null;
        
        Joint joint = null;
        
        switch (type)
        {
            case JointType.Fixed:
                joint = CreateFixedJoint(bodyA, bodyB, anchorPosition);
                break;
                
            case JointType.Hinge:
                joint = CreateHingeJoint(bodyA, bodyB, anchorPosition);
                break;
                
            case JointType.Spring:
                joint = CreateSpringJoint(bodyA, bodyB, anchorPosition);
                break;
                
            case JointType.Character:
                joint = CreateCharacterJoint(bodyA, bodyB, anchorPosition);
                break;
                
            case JointType.Configurable:
                joint = CreateConfigurableJoint(bodyA, bodyB, anchorPosition);
                break;
        }
        
        if (joint != null)
        {
            RegisterJoint(joint, bodyB, anchorPosition);
        }
        
        return joint;
    }
    
    /// <summary>
    /// Create fixed joint
    /// </summary>
    private FixedJoint CreateFixedJoint(Rigidbody bodyA, Rigidbody bodyB, Vector3 anchorPosition)
    {
        FixedJoint joint = bodyA.gameObject.AddComponent<FixedJoint>();
        
        joint.connectedBody = bodyB;
        joint.anchor = bodyA.transform.InverseTransformPoint(anchorPosition);
        joint.breakForce = breakForce;
        joint.breakTorque = breakTorque;
        joint.enableCollision = enableCollisionBetweenBodies;
        joint.massScale = fixedMassScale;
        joint.connectedMassScale = fixedConnectedMassScale;
        
        return joint;
    }
    
    /// <summary>
    /// Create hinge joint
    /// </summary>
    private HingeJoint CreateHingeJoint(Rigidbody bodyA, Rigidbody bodyB, Vector3 anchorPosition)
    {
        HingeJoint joint = bodyA.gameObject.AddComponent<HingeJoint>();
        
        joint.connectedBody = bodyB;
        joint.anchor = bodyA.transform.InverseTransformPoint(anchorPosition);
        joint.axis = Vector3.right;
        joint.breakForce = breakForce;
        joint.breakTorque = breakTorque;
        joint.enableCollision = enableCollisionBetweenBodies;
        
        // Configure spring
        JointSpring spring = new JointSpring();
        spring.spring = hingeSpring;
        spring.damper = hingeDamper;
        spring.targetPosition = hingeTargetPosition;
        joint.spring = spring;
        joint.useSpring = hingeSpring > 0;
        
        // Configure limits
        if (useHingeLimits)
        {
            JointLimits limits = new JointLimits();
            limits.min = hingeMinLimit;
            limits.max = hingeMaxLimit;
            joint.limits = limits;
            joint.useLimits = true;
        }
        
        return joint;
    }
    
    /// <summary>
    /// Create spring joint
    /// </summary>
    private SpringJoint CreateSpringJoint(Rigidbody bodyA, Rigidbody bodyB, Vector3 anchorPosition)
    {
        SpringJoint joint = bodyA.gameObject.AddComponent<SpringJoint>();
        
        joint.connectedBody = bodyB;
        joint.anchor = bodyA.transform.InverseTransformPoint(anchorPosition);
        joint.spring = springForce;
        joint.damper = springDamper;
        joint.minDistance = springMinDistance;
        joint.maxDistance = springMaxDistance;
        joint.breakForce = breakForce;
        joint.breakTorque = breakTorque;
        joint.enableCollision = enableCollisionBetweenBodies;
        
        return joint;
    }
    
    /// <summary>
    /// Create character joint
    /// </summary>
    private CharacterJoint CreateCharacterJoint(Rigidbody bodyA, Rigidbody bodyB, Vector3 anchorPosition)
    {
        CharacterJoint joint = bodyA.gameObject.AddComponent<CharacterJoint>();
        
        joint.connectedBody = bodyB;
        joint.anchor = bodyA.transform.InverseTransformPoint(anchorPosition);
        joint.breakForce = breakForce;
        joint.breakTorque = breakTorque;
        joint.enableCollision = enableCollisionBetweenBodies;
        
        // Configure limits
        SoftJointLimit lowTwistLimit = new SoftJointLimit();
        lowTwistLimit.limit = -45f;
        joint.lowTwistLimit = lowTwistLimit;
        
        SoftJointLimit highTwistLimit = new SoftJointLimit();
        highTwistLimit.limit = 45f;
        joint.highTwistLimit = highTwistLimit;
        
        SoftJointLimit swing1Limit = new SoftJointLimit();
        swing1Limit.limit = 45f;
        joint.swing1Limit = swing1Limit;
        
        SoftJointLimit swing2Limit = new SoftJointLimit();
        swing2Limit.limit = 45f;
        joint.swing2Limit = swing2Limit;
        
        return joint;
    }
    
    /// <summary>
    /// Create configurable joint
    /// </summary>
    private ConfigurableJoint CreateConfigurableJoint(Rigidbody bodyA, Rigidbody bodyB, Vector3 anchorPosition)
    {
        ConfigurableJoint joint = bodyA.gameObject.AddComponent<ConfigurableJoint>();
        
        joint.connectedBody = bodyB;
        joint.anchor = bodyA.transform.InverseTransformPoint(anchorPosition);
        joint.breakForce = breakForce;
        joint.breakTorque = breakTorque;
        joint.enableCollision = enableCollisionBetweenBodies;
        
        // Lock all motion by default
        joint.xMotion = ConfigurableJointMotion.Locked;
        joint.yMotion = ConfigurableJointMotion.Locked;
        joint.zMotion = ConfigurableJointMotion.Locked;
        joint.angularXMotion = ConfigurableJointMotion.Locked;
        joint.angularYMotion = ConfigurableJointMotion.Locked;
        joint.angularZMotion = ConfigurableJointMotion.Locked;
        
        return joint;
    }
    
    /// <summary>
    /// Register joint for tracking
    /// </summary>
    private void RegisterJoint(Joint joint, Rigidbody connectedBody, Vector3 anchorPosition)
    {
        JointData data = new JointData
        {
            joint = joint,
            connectedBody = connectedBody,
            anchorPosition = anchorPosition,
            creationTime = Time.time,
            isBroken = false
        };
        
        createdJoints.Add(joint);
        jointDataMap[joint] = data;
    }
    
    /// <summary>
    /// Break joint
    /// </summary>
    public void BreakJoint(Joint joint)
    {
        if (joint != null && jointDataMap.ContainsKey(joint))
        {
            jointDataMap[joint].isBroken = true;
            Destroy(joint);
            createdJoints.Remove(joint);
        }
    }
    
    /// <summary>
    /// Break all joints on object
    /// </summary>
    public void BreakAllJoints(GameObject obj)
    {
        Joint[] joints = obj.GetComponents<Joint>();
        
        foreach (Joint joint in joints)
        {
            BreakJoint(joint);
        }
    }
    
    /// <summary>
    /// Create rope/chain between two points
    /// </summary>
    public List<GameObject> CreateRope(Vector3 startPoint, Vector3 endPoint, int segmentCount, float segmentMass, GameObject segmentPrefab = null)
    {
        List<GameObject> segments = new List<GameObject>();
        Vector3 direction = endPoint - startPoint;
        float segmentLength = direction.magnitude / segmentCount;
        Vector3 segmentDirection = direction.normalized;
        
        Rigidbody previousBody = null;
        
        for (int i = 0; i < segmentCount; i++)
        {
            Vector3 position = startPoint + segmentDirection * (segmentLength * i + segmentLength * 0.5f);
            
            GameObject segment;
            if (segmentPrefab != null)
            {
                segment = Instantiate(segmentPrefab, position, Quaternion.identity);
            }
            else
            {
                segment = GameObject.CreatePrimitive(PrimitiveType.Capsule);
                segment.transform.position = position;
                segment.transform.localScale = new Vector3(0.1f, segmentLength * 0.5f, 0.1f);
            }
            
            Rigidbody rb = segment.GetComponent<Rigidbody>();
            if (rb == null)
            {
                rb = segment.AddComponent<Rigidbody>();
            }
            rb.mass = segmentMass;
            
            if (previousBody != null)
            {
                CreateJoint(previousBody, rb, JointType.Character, position);
            }
            
            previousBody = rb;
            segments.Add(segment);
        }
        
        return segments;
    }
    
    /// <summary>
    /// Get all active joints
    /// </summary>
    public List<Joint> GetActiveJoints()
    {
        createdJoints.RemoveAll(j => j == null);
        return new List<Joint>(createdJoints);
    }
    
    /// <summary>
    /// Get joint count
    /// </summary>
    public int GetJointCount() => createdJoints.Count;
}
'''
    
    def generate_all_forces_joints_systems(self) -> dict:
        """Generate all forces and joints systems"""
        return {
            "ForceApplier.cs": self.generate_force_applier(),
            "JointManager.cs": self.generate_joint_manager(),
        }
