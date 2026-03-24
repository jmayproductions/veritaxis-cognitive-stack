"""
Unity Physics System - Ragdoll & Destruction Generator
Module #180

Generates ragdoll physics and destructible object systems.
"""


class RagdollDestructionGenerator:
    """Generator for ragdoll and destruction systems"""
    
    def generate_ragdoll_controller(self) -> str:
        """
        Generate Ragdoll Controller
        
        Dynamic ragdoll physics system
        """
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Ragdoll Controller - Dynamic ragdoll physics system
/// Part of Module #180: Unity Physics System
/// </summary>
public class RagdollController : MonoBehaviour
{
    [Header("Ragdoll Settings")]
    [SerializeField] private Animator animator;
    [SerializeField] private bool startAsRagdoll = false;
    [SerializeField] private float transitionTime = 0.5f;
    
    [Header("Body Parts")]
    [SerializeField] private Transform hips;
    [SerializeField] private Transform spine;
    [SerializeField] private Transform head;
    [SerializeField] private Transform leftArm;
    [SerializeField] private Transform rightArm;
    [SerializeField] private Transform leftLeg;
    [SerializeField] private Transform rightLeg;
    
    [Header("Physics Properties")]
    [SerializeField] private float jointSpring = 0f;
    [SerializeField] private float jointDamper = 0f;
    [SerializeField] private float jointMaxForce = Mathf.Infinity;
    [SerializeField] private float limbMass = 5f;
    [SerializeField] private float torsoMass = 10f;
    [SerializeField] private float headMass = 3f;
    
    [Header("Recovery")]
    [SerializeField] private bool canRecover = true;
    [SerializeField] private float recoveryDelay = 3f;
    [SerializeField] private float minimumVelocityForRecovery = 0.5f;
    
    [Header("Effects")]
    [SerializeField] private bool applyForceOnActivation = false;
    [SerializeField] private Vector3 activationForce = Vector3.zero;
    [SerializeField] private Vector3 activationTorque = Vector3.zero;
    
    private bool isRagdoll;
    private Dictionary<Transform, Rigidbody> bodyPartRigidbodies;
    private Dictionary<Transform, Collider> bodyPartColliders;
    private Dictionary<Transform, CharacterJoint> bodyPartJoints;
    private Dictionary<Transform, Vector3> originalPositions;
    private Dictionary<Transform, Quaternion> originalRotations;
    private float activationTime;
    private bool isTransitioning;
    
    [System.Serializable]
    public class BodyPart
    {
        public Transform transform;
        public Rigidbody rigidbody;
        public Collider collider;
        public CharacterJoint joint;
        public float mass;
    }
    
    private void Awake()
    {
        if (animator == null)
        {
            animator = GetComponent<Animator>();
        }
        
        InitializeRagdoll();
        
        if (startAsRagdoll)
        {
            EnableRagdoll();
        }
        else
        {
            DisableRagdoll();
        }
    }
    
    private void Update()
    {
        if (isRagdoll && canRecover)
        {
            CheckForRecovery();
        }
    }
    
    /// <summary>
    /// Initialize ragdoll components
    /// </summary>
    private void InitializeRagdoll()
    {
        bodyPartRigidbodies = new Dictionary<Transform, Rigidbody>();
        bodyPartColliders = new Dictionary<Transform, Collider>();
        bodyPartJoints = new Dictionary<Transform, CharacterJoint>();
        originalPositions = new Dictionary<Transform, Vector3>();
        originalRotations = new Dictionary<Transform, Quaternion>();
        
        // Get all body parts
        Transform[] bodyParts = GetComponentsInChildren<Transform>();
        
        foreach (Transform part in bodyParts)
        {
            Rigidbody rb = part.GetComponent<Rigidbody>();
            if (rb != null)
            {
                bodyPartRigidbodies[part] = rb;
                originalPositions[part] = part.localPosition;
                originalRotations[part] = part.localRotation;
            }
            
            Collider col = part.GetComponent<Collider>();
            if (col != null)
            {
                bodyPartColliders[part] = col;
            }
            
            CharacterJoint joint = part.GetComponent<CharacterJoint>();
            if (joint != null)
            {
                bodyPartJoints[part] = joint;
                ConfigureJoint(joint);
            }
        }
    }
    
    /// <summary>
    /// Configure joint settings
    /// </summary>
    private void ConfigureJoint(CharacterJoint joint)
    {
        joint.enableProjection = true;
        joint.projectionDistance = 0.1f;
        joint.projectionAngle = 5f;
        
        SoftJointLimit lowTwistLimit = joint.lowTwistLimit;
        lowTwistLimit.bounciness = 0f;
        joint.lowTwistLimit = lowTwistLimit;
        
        SoftJointLimit highTwistLimit = joint.highTwistLimit;
        highTwistLimit.bounciness = 0f;
        joint.highTwistLimit = highTwistLimit;
    }
    
    /// <summary>
    /// Enable ragdoll physics
    /// </summary>
    public void EnableRagdoll()
    {
        if (isRagdoll || isTransitioning)
            return;
        
        isRagdoll = true;
        activationTime = Time.time;
        
        // Disable animator
        if (animator != null)
        {
            animator.enabled = false;
        }
        
        // Enable physics on all body parts
        foreach (var rb in bodyPartRigidbodies.Values)
        {
            rb.isKinematic = false;
            rb.useGravity = true;
            rb.detectCollisions = true;
        }
        
        // Enable colliders
        foreach (var col in bodyPartColliders.Values)
        {
            col.enabled = true;
        }
        
        // Apply activation force
        if (applyForceOnActivation && hips != null)
        {
            Rigidbody hipsRb = hips.GetComponent<Rigidbody>();
            if (hipsRb != null)
            {
                hipsRb.AddForce(activationForce, ForceMode.Impulse);
                hipsRb.AddTorque(activationTorque, ForceMode.Impulse);
            }
        }
    }
    
    /// <summary>
    /// Disable ragdoll physics
    /// </summary>
    public void DisableRagdoll()
    {
        if (!isRagdoll || isTransitioning)
            return;
        
        isRagdoll = false;
        
        // Enable animator
        if (animator != null)
        {
            animator.enabled = true;
        }
        
        // Disable physics on all body parts
        foreach (var rb in bodyPartRigidbodies.Values)
        {
            rb.isKinematic = true;
            rb.useGravity = false;
            rb.velocity = Vector3.zero;
            rb.angularVelocity = Vector3.zero;
        }
        
        // Can optionally disable colliders for animated character
        foreach (var col in bodyPartColliders.Values)
        {
            col.enabled = false;
        }
    }
    
    /// <summary>
    /// Check if ragdoll should recover
    /// </summary>
    private void CheckForRecovery()
    {
        if (Time.time - activationTime < recoveryDelay)
            return;
        
        // Check if all body parts are relatively still
        bool isStill = true;
        
        foreach (var rb in bodyPartRigidbodies.Values)
        {
            if (rb.velocity.magnitude > minimumVelocityForRecovery)
            {
                isStill = false;
                break;
            }
        }
        
        if (isStill)
        {
            RecoverFromRagdoll();
        }
    }
    
    /// <summary>
    /// Recover from ragdoll state
    /// </summary>
    public void RecoverFromRagdoll()
    {
        if (!isRagdoll)
            return;
        
        StartCoroutine(RecoveryCoroutine());
    }
    
    /// <summary>
    /// Recovery transition coroutine
    /// </summary>
    private System.Collections.IEnumerator RecoveryCoroutine()
    {
        isTransitioning = true;
        float elapsed = 0f;
        
        // Store current positions and rotations
        Dictionary<Transform, Vector3> currentPositions = new Dictionary<Transform, Vector3>();
        Dictionary<Transform, Quaternion> currentRotations = new Dictionary<Transform, Quaternion>();
        
        foreach (var kvp in bodyPartRigidbodies)
        {
            currentPositions[kvp.Key] = kvp.Key.localPosition;
            currentRotations[kvp.Key] = kvp.Key.localRotation;
        }
        
        // Disable physics
        foreach (var rb in bodyPartRigidbodies.Values)
        {
            rb.isKinematic = true;
        }
        
        // Lerp back to original pose
        while (elapsed < transitionTime)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / transitionTime;
            
            foreach (var kvp in bodyPartRigidbodies)
            {
                Transform part = kvp.Key;
                part.localPosition = Vector3.Lerp(currentPositions[part], originalPositions[part], t);
                part.localRotation = Quaternion.Slerp(currentRotations[part], originalRotations[part], t);
            }
            
            yield return null;
        }
        
        // Finalize recovery
        isTransitioning = false;
        DisableRagdoll();
    }
    
    /// <summary>
    /// Apply force to specific body part
    /// </summary>
    public void ApplyForceToBodyPart(Transform bodyPart, Vector3 force, ForceMode mode = ForceMode.Impulse)
    {
        if (bodyPartRigidbodies.TryGetValue(bodyPart, out Rigidbody rb))
        {
            rb.AddForce(force, mode);
        }
    }
    
    /// <summary>
    /// Apply explosion force to ragdoll
    /// </summary>
    public void ApplyExplosionForce(float explosionForce, Vector3 explosionPosition, float explosionRadius)
    {
        foreach (var rb in bodyPartRigidbodies.Values)
        {
            rb.AddExplosionForce(explosionForce, explosionPosition, explosionRadius);
        }
    }
    
    /// <summary>
    /// Get ragdoll velocity (average of all parts)
    /// </summary>
    public Vector3 GetAverageVelocity()
    {
        Vector3 totalVelocity = Vector3.zero;
        int count = 0;
        
        foreach (var rb in bodyPartRigidbodies.Values)
        {
            totalVelocity += rb.velocity;
            count++;
        }
        
        return count > 0 ? totalVelocity / count : Vector3.zero;
    }
    
    /// <summary>
    /// Check if ragdoll is currently active
    /// </summary>
    public bool IsRagdollActive() => isRagdoll;
    
    /// <summary>
    /// Force immediate recovery
    /// </summary>
    public void ForceRecovery()
    {
        if (isRagdoll)
        {
            StopAllCoroutines();
            DisableRagdoll();
        }
    }
}
'''
    
    def generate_destructible_object(self) -> str:
        """
        Generate Destructible Object System
        
        Breakable objects with physics fragments
        """
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Destructible Object - Breakable objects with physics fragments
/// Part of Module #180: Unity Physics System
/// </summary>
public class DestructibleObject : MonoBehaviour
{
    [Header("Destruction Settings")]
    [SerializeField] private float health = 100f;
    [SerializeField] private float destructionThreshold = 50f;
    [SerializeField] private bool destroyOnZeroHealth = true;
    
    [Header("Fragments")]
    [SerializeField] private GameObject[] fragmentPrefabs;
    [SerializeField] private int minFragments = 5;
    [SerializeField] private int maxFragments = 15;
    [SerializeField] private float fragmentLifetime = 10f;
    
    [Header("Physics")]
    [SerializeField] private float explosionForce = 500f;
    [SerializeField] private float explosionRadius = 5f;
    [SerializeField] private float fragmentMass = 0.5f;
    [SerializeField] private float fragmentDrag = 0.5f;
    [SerializeField] private float fragmentAngularDrag = 0.5f;
    
    [Header("Effects")]
    [SerializeField] private GameObject destructionEffectPrefab;
    [SerializeField] private AudioClip destructionSound;
    [SerializeField] private float effectLifetime = 3f;
    
    [Header("Damage Types")]
    [SerializeField] private bool takeDamageFromCollisions = true;
    [SerializeField] private float collisionDamageMultiplier = 1f;
    [SerializeField] private bool takeDamageFromExplosions = true;
    [SerializeField] private float explosionDamageMultiplier = 1f;
    
    [Header("Advanced")]
    [SerializeField] private bool useCustomFragmentation = false;
    [SerializeField] private Vector3 fragmentationGridSize = new Vector3(2, 2, 2);
    [SerializeField] private bool inheritVelocity = true;
    
    private float currentHealth;
    private bool isDestroyed = false;
    private Rigidbody rb;
    private Collider col;
    private Renderer rend;
    private AudioSource audioSource;
    
    [System.Serializable]
    public class Fragment
    {
        public GameObject gameObject;
        public Rigidbody rigidbody;
        public Vector3 localPosition;
        public Quaternion localRotation;
    }
    
    private void Awake()
    {
        currentHealth = health;
        rb = GetComponent<Rigidbody>();
        col = GetComponent<Collider>();
        rend = GetComponent<Renderer>();
        audioSource = GetComponent<AudioSource>();
        
        if (audioSource == null)
        {
            audioSource = gameObject.AddComponent<AudioSource>();
            audioSource.playOnAwake = false;
        }
    }
    
    private void OnCollisionEnter(Collision collision)
    {
        if (!takeDamageFromCollisions || isDestroyed)
            return;
        
        // Calculate damage from impact
        float impactForce = collision.relativeVelocity.magnitude;
        
        if (rb != null)
        {
            impactForce *= rb.mass;
        }
        
        float damage = impactForce * collisionDamageMultiplier;
        TakeDamage(damage);
    }
    
    /// <summary>
    /// Take damage
    /// </summary>
    public void TakeDamage(float damage)
    {
        if (isDestroyed)
            return;
        
        currentHealth -= damage;
        
        if (currentHealth <= 0 && destroyOnZeroHealth)
        {
            Destroy();
        }
        else if (currentHealth <= destructionThreshold)
        {
            // Trigger partial destruction or visual damage
            OnDamageThresholdReached();
        }
    }
    
    /// <summary>
    /// Take damage from explosion
    /// </summary>
    public void TakeDamageFromExplosion(float damage, Vector3 explosionPosition, float explosionRadius)
    {
        if (!takeDamageFromExplosions || isDestroyed)
            return;
        
        float distance = Vector3.Distance(transform.position, explosionPosition);
        float damageMultiplier = 1f - (distance / explosionRadius);
        damageMultiplier = Mathf.Clamp01(damageMultiplier);
        
        float finalDamage = damage * damageMultiplier * explosionDamageMultiplier;
        TakeDamage(finalDamage);
    }
    
    /// <summary>
    /// Destroy object
    /// </summary>
    public void Destroy()
    {
        if (isDestroyed)
            return;
        
        isDestroyed = true;
        
        // Spawn fragments
        SpawnFragments();
        
        // Spawn destruction effect
        if (destructionEffectPrefab != null)
        {
            GameObject effect = Instantiate(destructionEffectPrefab, transform.position, Quaternion.identity);
            UnityEngine.Object.Destroy(effect, effectLifetime);
        }
        
        // Play destruction sound
        if (destructionSound != null)
        {
            AudioSource.PlayClipAtPoint(destructionSound, transform.position);
        }
        
        // Destroy original object
        UnityEngine.Object.Destroy(gameObject);
    }
    
    /// <summary>
    /// Spawn fragments
    /// </summary>
    private void SpawnFragments()
    {
        if (fragmentPrefabs == null || fragmentPrefabs.Length == 0)
        {
            if (useCustomFragmentation)
            {
                GenerateProceduralFragments();
            }
            return;
        }
        
        int fragmentCount = Random.Range(minFragments, maxFragments + 1);
        Vector3 objectVelocity = rb != null ? rb.velocity : Vector3.zero;
        
        for (int i = 0; i < fragmentCount; i++)
        {
            // Random position around object
            Vector3 spawnPosition = transform.position + Random.insideUnitSphere * 0.5f;
            Quaternion spawnRotation = Random.rotation;
            
            // Select random fragment prefab
            GameObject fragmentPrefab = fragmentPrefabs[Random.Range(0, fragmentPrefabs.Length)];
            GameObject fragment = Instantiate(fragmentPrefab, spawnPosition, spawnRotation);
            
            // Setup rigidbody
            Rigidbody fragmentRb = fragment.GetComponent<Rigidbody>();
            if (fragmentRb == null)
            {
                fragmentRb = fragment.AddComponent<Rigidbody>();
            }
            
            fragmentRb.mass = fragmentMass;
            fragmentRb.drag = fragmentDrag;
            fragmentRb.angularDrag = fragmentAngularDrag;
            
            // Inherit velocity
            if (inheritVelocity)
            {
                fragmentRb.velocity = objectVelocity;
            }
            
            // Apply explosion force
            fragmentRb.AddExplosionForce(
                explosionForce,
                transform.position,
                explosionRadius,
                1f,
                ForceMode.Impulse
            );
            
            // Add random torque
            Vector3 randomTorque = Random.insideUnitSphere * explosionForce * 0.1f;
            fragmentRb.AddTorque(randomTorque, ForceMode.Impulse);
            
            // Schedule destruction
            UnityEngine.Object.Destroy(fragment, fragmentLifetime);
        }
    }
    
    /// <summary>
    /// Generate procedural fragments from mesh
    /// </summary>
    private void GenerateProceduralFragments()
    {
        if (rend == null)
            return;
        
        Bounds bounds = rend.bounds;
        Vector3 gridSize = fragmentationGridSize;
        
        int xCount = Mathf.CeilToInt(gridSize.x);
        int yCount = Mathf.CeilToInt(gridSize.y);
        int zCount = Mathf.CeilToInt(gridSize.z);
        
        Vector3 fragmentSize = new Vector3(
            bounds.size.x / xCount,
            bounds.size.y / yCount,
            bounds.size.z / zCount
        );
        
        for (int x = 0; x < xCount; x++)
        {
            for (int y = 0; y < yCount; y++)
            {
                for (int z = 0; z < zCount; z++)
                {
                    Vector3 position = bounds.min + new Vector3(
                        (x + 0.5f) * fragmentSize.x,
                        (y + 0.5f) * fragmentSize.y,
                        (z + 0.5f) * fragmentSize.z
                    );
                    
                    CreateFragment(position, fragmentSize);
                }
            }
        }
    }
    
    /// <summary>
    /// Create single fragment
    /// </summary>
    private void CreateFragment(Vector3 position, Vector3 size)
    {
        GameObject fragment = GameObject.CreatePrimitive(PrimitiveType.Cube);
        fragment.transform.position = position;
        fragment.transform.localScale = size * 0.9f;
        
        // Copy material
        if (rend != null)
        {
            fragment.GetComponent<Renderer>().material = rend.material;
        }
        
        // Add rigidbody
        Rigidbody fragmentRb = fragment.AddComponent<Rigidbody>();
        fragmentRb.mass = fragmentMass;
        fragmentRb.drag = fragmentDrag;
        fragmentRb.angularDrag = fragmentAngularDrag;
        
        // Apply explosion force
        fragmentRb.AddExplosionForce(
            explosionForce,
            transform.position,
            explosionRadius,
            1f,
            ForceMode.Impulse
        );
        
        UnityEngine.Object.Destroy(fragment, fragmentLifetime);
    }
    
    /// <summary>
    /// Called when damage threshold is reached
    /// </summary>
    private void OnDamageThresholdReached()
    {
        // Visual feedback for damaged state
        if (rend != null)
        {
            Color damagedColor = Color.Lerp(Color.white, Color.red, 0.3f);
            rend.material.color = damagedColor;
        }
    }
    
    /// <summary>
    /// Repair object
    /// </summary>
    public void Repair(float amount)
    {
        currentHealth = Mathf.Min(currentHealth + amount, health);
        
        if (rend != null && currentHealth > destructionThreshold)
        {
            rend.material.color = Color.white;
        }
    }
    
    /// <summary>
    /// Get current health
    /// </summary>
    public float GetHealth() => currentHealth;
    
    /// <summary>
    /// Get health percentage
    /// </summary>
    public float GetHealthPercentage() => currentHealth / health;
    
    /// <summary>
    /// Check if object is destroyed
    /// </summary>
    public bool IsDestroyed() => isDestroyed;
}
'''
    
    def generate_all_ragdoll_destruction_systems(self) -> dict:
        """Generate all ragdoll and destruction systems"""
        return {
            "RagdollController.cs": self.generate_ragdoll_controller(),
            "DestructibleObject.cs": self.generate_destructible_object(),
        }
