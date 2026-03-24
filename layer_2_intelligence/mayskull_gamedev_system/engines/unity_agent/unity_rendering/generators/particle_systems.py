"""
Particle System Generator - Module #185
Generates particle effect systems
"""

class ParticleSystemGenerator:
    """Generates Unity particle systems"""
    
    @staticmethod
    def generate_particle_manager():
        """Generate particle effect manager"""
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Particle effect manager with pooling
/// </summary>
public class ParticleManager : MonoBehaviour
{
    public static ParticleManager Instance { get; private set; }

    [System.Serializable]
    public class ParticleEffect
    {
        public string effectName;
        public GameObject prefab;
        public int poolSize = 10;
    }

    public ParticleEffect[] effects;

    private Dictionary<string, Queue<GameObject>> pools = new Dictionary<string, Queue<GameObject>>();

    private void Awake()
    {
        if (Instance == null)
        {
            Instance = this;
            DontDestroyOnLoad(gameObject);
            InitializePools();
        }
        else
        {
            Destroy(gameObject);
        }
    }

    private void InitializePools()
    {
        foreach (var effect in effects)
        {
            Queue<GameObject> pool = new Queue<GameObject>();
            
            for (int i = 0; i < effect.poolSize; i++)
            {
                GameObject obj = Instantiate(effect.prefab);
                obj.SetActive(false);
                obj.transform.SetParent(transform);
                pool.Enqueue(obj);
            }
            
            pools[effect.effectName] = pool;
        }
    }

    public void PlayEffect(string effectName, Vector3 position, Quaternion rotation)
    {
        if (pools.TryGetValue(effectName, out Queue<GameObject> pool))
        {
            GameObject obj = pool.Count > 0 ? pool.Dequeue() : Instantiate(GetEffectPrefab(effectName));
            obj.transform.position = position;
            obj.transform.rotation = rotation;
            obj.SetActive(true);
            
            ParticleSystem ps = obj.GetComponent<ParticleSystem>();
            if (ps != null)
            {
                ps.Play();
                StartCoroutine(ReturnToPool(obj, effectName, ps.main.duration));
            }
        }
    }

    private System.Collections.IEnumerator ReturnToPool(GameObject obj, string effectName, float delay)
    {
        yield return new WaitForSeconds(delay);
        obj.SetActive(false);
        pools[effectName].Enqueue(obj);
    }

    private GameObject GetEffectPrefab(string effectName)
    {
        foreach (var effect in effects)
        {
            if (effect.effectName == effectName)
                return effect.prefab;
        }
        return null;
    }
}
'''

    @staticmethod
    def generate_all():
        """Generate all particle systems"""
        return {
            'ParticleManager.cs': ParticleSystemGenerator.generate_particle_manager(),
        }
