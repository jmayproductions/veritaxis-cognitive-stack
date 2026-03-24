"""
Unity Particle & VFX Intelligence - Particle System Generators
Module #171

Generates Unity C# code for particle systems:
- Particle emitter
- Particle pool manager
- Custom particle behaviors
- Emission shapes
"""


class ParticleSystemGenerator:
    """Generate Unity C# code for particle systems"""
    
    def __init__(self):
        self.namespace = "Game.VFX"
    
    def generate_particle_emitter(self) -> str:
        """
        Generate ParticleEmitter
        
        Features:
        - Custom emission control
        - Burst emission
        - Shape emitters
        - Particle pooling
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.VFX
{
    /// <summary>
    /// Custom particle emitter with pooling
    /// </summary>
    public class ParticleEmitter : MonoBehaviour
    {
        public enum EmissionShape
        {
            Point,
            Circle,
            Sphere,
            Box,
            Cone,
            Line
        }
        
        [Header("Particle Settings")]
        [SerializeField] private GameObject particlePrefab;
        [SerializeField] private int poolSize = 100;
        [SerializeField] private int maxParticles = 1000;
        
        [Header("Emission")]
        [SerializeField] private EmissionShape emissionShape = EmissionShape.Sphere;
        [SerializeField] private float emissionRate = 10f;
        [SerializeField] private bool emitOnStart = true;
        
        [Header("Shape Settings")]
        [SerializeField] private float radius = 1f;
        [SerializeField] private Vector3 boxSize = Vector3.one;
        [SerializeField] private float coneAngle = 45f;
        [SerializeField] private float lineLength = 1f;
        
        [Header("Particle Properties")]
        [SerializeField] private Vector2 lifetimeRange = new Vector2(1f, 3f);
        [SerializeField] private Vector2 speedRange = new Vector2(1f, 5f);
        [SerializeField] private Vector2 sizeRange = new Vector2(0.1f, 0.5f);
        [SerializeField] private Gradient colorOverLifetime;
        
        [Header("Physics")]
        [SerializeField] private Vector3 gravity = new Vector3(0, -9.81f, 0);
        [SerializeField] private float drag = 0.1f;
        
        private Queue<GameObject> particlePool = new Queue<GameObject>();
        private List<ParticleData> activeParticles = new List<ParticleData>();
        private float emissionTimer = 0f;
        private bool isEmitting = false;
        
        private class ParticleData
        {
            public GameObject gameObject;
            public Vector3 velocity;
            public float lifetime;
            public float maxLifetime;
            public float size;
            public SpriteRenderer renderer;
        }
        
        private void Start()
        {
            InitializePool();
            
            if (emitOnStart)
            {
                StartEmission();
            }
        }
        
        private void InitializePool()
        {
            for (int i = 0; i < poolSize; i++)
            {
                CreateParticle();
            }
        }
        
        private GameObject CreateParticle()
        {
            GameObject particle;
            
            if (particlePrefab != null)
            {
                particle = Instantiate(particlePrefab, transform);
            }
            else
            {
                particle = GameObject.CreatePrimitive(PrimitiveType.Quad);
                particle.transform.SetParent(transform);
            }
            
            particle.SetActive(false);
            particlePool.Enqueue(particle);
            
            return particle;
        }
        
        private void Update()
        {
            if (isEmitting)
            {
                UpdateEmission();
            }
            
            UpdateParticles();
        }
        
        private void UpdateEmission()
        {
            emissionTimer += Time.deltaTime * emissionRate;
            
            while (emissionTimer >= 1f && activeParticles.Count < maxParticles)
            {
                EmitParticle();
                emissionTimer -= 1f;
            }
        }
        
        private void UpdateParticles()
        {
            for (int i = activeParticles.Count - 1; i >= 0; i--)
            {
                ParticleData particle = activeParticles[i];
                
                particle.lifetime += Time.deltaTime;
                
                if (particle.lifetime >= particle.maxLifetime)
                {
                    ReturnParticle(particle);
                    activeParticles.RemoveAt(i);
                    continue;
                }
                
                // Update physics
                particle.velocity += gravity * Time.deltaTime;
                particle.velocity *= (1f - drag * Time.deltaTime);
                
                particle.gameObject.transform.position += particle.velocity * Time.deltaTime;
                
                // Update visual
                float t = particle.lifetime / particle.maxLifetime;
                
                if (colorOverLifetime != null && particle.renderer != null)
                {
                    particle.renderer.color = colorOverLifetime.Evaluate(t);
                }
                
                // Fade out
                if (particle.renderer != null)
                {
                    Color color = particle.renderer.color;
                    color.a = 1f - t;
                    particle.renderer.color = color;
                }
                
                // Scale
                float scale = Mathf.Lerp(particle.size, particle.size * 0.5f, t);
                particle.gameObject.transform.localScale = Vector3.one * scale;
            }
        }
        
        /// <summary>
        /// Emit single particle
        /// </summary>
        public void EmitParticle()
        {
            if (activeParticles.Count >= maxParticles)
                return;
            
            GameObject particleObj = GetParticle();
            if (particleObj == null)
                return;
            
            // Position
            Vector3 position = GetEmissionPosition();
            particleObj.transform.position = position;
            
            // Velocity
            Vector3 direction = GetEmissionDirection();
            float speed = Random.Range(speedRange.x, speedRange.y);
            Vector3 velocity = direction * speed;
            
            // Lifetime
            float lifetime = Random.Range(lifetimeRange.x, lifetimeRange.y);
            
            // Size
            float size = Random.Range(sizeRange.x, sizeRange.y);
            
            // Setup particle data
            ParticleData data = new ParticleData
            {
                gameObject = particleObj,
                velocity = velocity,
                lifetime = 0f,
                maxLifetime = lifetime,
                size = size,
                renderer = particleObj.GetComponent<SpriteRenderer>()
            };
            
            particleObj.SetActive(true);
            activeParticles.Add(data);
        }
        
        /// <summary>
        /// Emit burst of particles
        /// </summary>
        public void EmitBurst(int count)
        {
            for (int i = 0; i < count; i++)
            {
                EmitParticle();
            }
        }
        
        private Vector3 GetEmissionPosition()
        {
            Vector3 position = transform.position;
            
            switch (emissionShape)
            {
                case EmissionShape.Point:
                    return position;
                    
                case EmissionShape.Circle:
                    Vector2 circle = Random.insideUnitCircle * radius;
                    return position + new Vector3(circle.x, 0f, circle.y);
                    
                case EmissionShape.Sphere:
                    return position + Random.insideUnitSphere * radius;
                    
                case EmissionShape.Box:
                    Vector3 box = new Vector3(
                        Random.Range(-boxSize.x, boxSize.x) * 0.5f,
                        Random.Range(-boxSize.y, boxSize.y) * 0.5f,
                        Random.Range(-boxSize.z, boxSize.z) * 0.5f
                    );
                    return position + box;
                    
                case EmissionShape.Cone:
                    float angle = Random.Range(0f, coneAngle);
                    float rotation = Random.Range(0f, 360f);
                    Vector3 coneDir = Quaternion.Euler(angle, rotation, 0f) * transform.forward;
                    return position + coneDir * Random.Range(0f, radius);
                    
                case EmissionShape.Line:
                    float t = Random.Range(-0.5f, 0.5f);
                    return position + transform.forward * t * lineLength;
                    
                default:
                    return position;
            }
        }
        
        private Vector3 GetEmissionDirection()
        {
            switch (emissionShape)
            {
                case EmissionShape.Point:
                case EmissionShape.Sphere:
                    return Random.onUnitSphere;
                    
                case EmissionShape.Circle:
                    Vector2 circle = Random.insideUnitCircle.normalized;
                    return new Vector3(circle.x, 0f, circle.y);
                    
                case EmissionShape.Box:
                    return (Random.insideUnitSphere).normalized;
                    
                case EmissionShape.Cone:
                    float angle = Random.Range(0f, coneAngle);
                    float rotation = Random.Range(0f, 360f);
                    return Quaternion.Euler(angle, rotation, 0f) * transform.forward;
                    
                case EmissionShape.Line:
                    return transform.forward;
                    
                default:
                    return Vector3.up;
            }
        }
        
        private GameObject GetParticle()
        {
            if (particlePool.Count == 0)
            {
                if (activeParticles.Count + particlePool.Count < maxParticles)
                {
                    return CreateParticle();
                }
                return null;
            }
            
            return particlePool.Dequeue();
        }
        
        private void ReturnParticle(ParticleData particle)
        {
            particle.gameObject.SetActive(false);
            particlePool.Enqueue(particle.gameObject);
        }
        
        /// <summary>
        /// Start emission
        /// </summary>
        public void StartEmission()
        {
            isEmitting = true;
        }
        
        /// <summary>
        /// Stop emission
        /// </summary>
        public void StopEmission()
        {
            isEmitting = false;
        }
        
        /// <summary>
        /// Clear all particles
        /// </summary>
        public void Clear()
        {
            for (int i = activeParticles.Count - 1; i >= 0; i--)
            {
                ReturnParticle(activeParticles[i]);
            }
            activeParticles.Clear();
        }
        
        private void OnDrawGizmosSelected()
        {
            Gizmos.color = Color.yellow;
            
            switch (emissionShape)
            {
                case EmissionShape.Sphere:
                    Gizmos.DrawWireSphere(transform.position, radius);
                    break;
                    
                case EmissionShape.Circle:
                    DrawCircleGizmo(transform.position, radius);
                    break;
                    
                case EmissionShape.Box:
                    Gizmos.DrawWireCube(transform.position, boxSize);
                    break;
                    
                case EmissionShape.Cone:
                    DrawConeGizmo();
                    break;
                    
                case EmissionShape.Line:
                    Gizmos.DrawLine(
                        transform.position - transform.forward * lineLength * 0.5f,
                        transform.position + transform.forward * lineLength * 0.5f
                    );
                    break;
            }
        }
        
        private void DrawCircleGizmo(Vector3 center, float radius)
        {
            int segments = 32;
            float angleStep = 360f / segments;
            
            for (int i = 0; i < segments; i++)
            {
                float angle1 = i * angleStep * Mathf.Deg2Rad;
                float angle2 = (i + 1) * angleStep * Mathf.Deg2Rad;
                
                Vector3 p1 = center + new Vector3(Mathf.Cos(angle1), 0f, Mathf.Sin(angle1)) * radius;
                Vector3 p2 = center + new Vector3(Mathf.Cos(angle2), 0f, Mathf.Sin(angle2)) * radius;
                
                Gizmos.DrawLine(p1, p2);
            }
        }
        
        private void DrawConeGizmo()
        {
            int segments = 16;
            float angleRad = coneAngle * Mathf.Deg2Rad;
            
            for (int i = 0; i <= segments; i++)
            {
                float rotation = (360f / segments) * i;
                Vector3 dir = Quaternion.Euler(coneAngle, rotation, 0f) * transform.forward;
                Gizmos.DrawLine(transform.position, transform.position + dir * radius);
            }
        }
    }
}'''
    
    def generate_particle_pool_manager(self) -> str:
        """
        Generate ParticlePoolManager
        
        Features:
        - Unity ParticleSystem pooling
        - Auto-return on complete
        - Prewarming
        - Multiple pools
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.VFX
{
    /// <summary>
    /// Particle system pool manager
    /// </summary>
    public class ParticlePoolManager : MonoBehaviour
    {
        [System.Serializable]
        public class ParticlePool
        {
            public string poolName;
            public GameObject particlePrefab;
            public int poolSize = 10;
            public bool prewarm = true;
            
            [HideInInspector] public Queue<GameObject> availableParticles = new Queue<GameObject>();
            [HideInInspector] public List<GameObject> activeParticles = new List<GameObject>();
        }
        
        private static ParticlePoolManager instance;
        public static ParticlePoolManager Instance
        {
            get
            {
                if (instance == null)
                {
                    instance = FindObjectOfType<ParticlePoolManager>();
                    if (instance == null)
                    {
                        GameObject go = new GameObject("ParticlePoolManager");
                        instance = go.AddComponent<ParticlePoolManager>();
                    }
                }
                return instance;
            }
        }
        
        [Header("Pools")]
        [SerializeField] private ParticlePool[] pools;
        
        private Dictionary<string, ParticlePool> poolMap = new Dictionary<string, ParticlePool>();
        
        private void Awake()
        {
            if (instance == null)
            {
                instance = this;
                DontDestroyOnLoad(gameObject);
            }
            else if (instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            InitializePools();
        }
        
        private void InitializePools()
        {
            foreach (var pool in pools)
            {
                poolMap[pool.poolName] = pool;
                
                for (int i = 0; i < pool.poolSize; i++)
                {
                    CreateParticle(pool);
                }
            }
        }
        
        private GameObject CreateParticle(ParticlePool pool)
        {
            GameObject particle = Instantiate(pool.particlePrefab, transform);
            particle.SetActive(false);
            
            ParticleSystem ps = particle.GetComponent<ParticleSystem>();
            if (ps != null)
            {
                var main = ps.main;
                main.stopAction = ParticleSystemStopAction.Callback;
            }
            
            pool.availableParticles.Enqueue(particle);
            
            return particle;
        }
        
        /// <summary>
        /// Play particle effect
        /// </summary>
        public GameObject PlayEffect(string poolName, Vector3 position, Quaternion rotation)
        {
            if (!poolMap.ContainsKey(poolName))
            {
                Debug.LogWarning($"Pool '{poolName}' not found");
                return null;
            }
            
            ParticlePool pool = poolMap[poolName];
            
            GameObject particle = GetParticle(pool);
            if (particle == null)
                return null;
            
            particle.transform.position = position;
            particle.transform.rotation = rotation;
            particle.SetActive(true);
            
            ParticleSystem ps = particle.GetComponent<ParticleSystem>();
            if (ps != null)
            {
                ps.Play();
            }
            
            pool.activeParticles.Add(particle);
            
            return particle;
        }
        
        /// <summary>
        /// Play effect at position
        /// </summary>
        public GameObject PlayEffect(string poolName, Vector3 position)
        {
            return PlayEffect(poolName, position, Quaternion.identity);
        }
        
        /// <summary>
        /// Play effect attached to transform
        /// </summary>
        public GameObject PlayEffectAttached(string poolName, Transform parent)
        {
            GameObject effect = PlayEffect(poolName, parent.position, parent.rotation);
            if (effect != null)
            {
                effect.transform.SetParent(parent);
            }
            return effect;
        }
        
        private GameObject GetParticle(ParticlePool pool)
        {
            if (pool.availableParticles.Count == 0)
            {
                return CreateParticle(pool);
            }
            
            return pool.availableParticles.Dequeue();
        }
        
        /// <summary>
        /// Return particle to pool
        /// </summary>
        public void ReturnParticle(GameObject particle)
        {
            particle.SetActive(false);
            particle.transform.SetParent(transform);
            
            // Find which pool it belongs to
            foreach (var pool in pools)
            {
                if (pool.activeParticles.Contains(particle))
                {
                    pool.activeParticles.Remove(particle);
                    pool.availableParticles.Enqueue(particle);
                    break;
                }
            }
        }
        
        /// <summary>
        /// Callback when particle system stops
        /// </summary>
        private void OnParticleSystemStopped(ParticleSystem ps)
        {
            ReturnParticle(ps.gameObject);
        }
        
        /// <summary>
        /// Clear all active particles
        /// </summary>
        public void ClearAll()
        {
            foreach (var pool in pools)
            {
                foreach (var particle in pool.activeParticles)
                {
                    ParticleSystem ps = particle.GetComponent<ParticleSystem>();
                    if (ps != null)
                    {
                        ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
                    }
                    ReturnParticle(particle);
                }
                pool.activeParticles.Clear();
            }
        }
        
        /// <summary>
        /// Get active particle count
        /// </summary>
        public int GetActiveCount(string poolName)
        {
            if (poolMap.ContainsKey(poolName))
            {
                return poolMap[poolName].activeParticles.Count;
            }
            return 0;
        }
    }
}'''
    
    def generate_all_particle_systems(self) -> dict:
        """Generate all particle systems"""
        
        return {
            "ParticleEmitter.cs": self.generate_particle_emitter(),
            "ParticlePoolManager.cs": self.generate_particle_pool_manager()
        }


if __name__ == "__main__":
    generator = ParticleSystemGenerator()
    
    print("Unity Particle & VFX Intelligence - Particle Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. ParticleEmitter - Custom particle emitter with pooling")
    print("  2. ParticlePoolManager - Unity ParticleSystem pooling")
    print("\n" + "=" * 60)
