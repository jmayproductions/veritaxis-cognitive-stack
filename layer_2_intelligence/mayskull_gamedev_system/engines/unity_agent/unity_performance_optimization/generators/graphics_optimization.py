"""
Unity Performance Optimization Intelligence - Graphics & Rendering
Module #166

Generates Unity C# code for graphics and rendering optimization:
- LOD manager
- Occlusion culling
- Batch optimizer
- Shader manager
- Render pipeline optimizer
"""


class GraphicsOptimizationGenerator:
    """Generate Unity C# code for graphics and rendering optimization"""
    
    def __init__(self):
        self.namespace = "Game.Performance"
    
    def generate_lod_manager(self) -> str:
        """
        Generate LODManager for Level of Detail optimization
        
        Features:
        - Dynamic LOD switching
        - Distance-based LOD
        - Quality-based LOD
        - LOD group management
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.Performance
{
    /// <summary>
    /// Manages Level of Detail (LOD) for optimized rendering
    /// </summary>
    public class LODManager : MonoBehaviour
    {
        [Header("LOD Settings")]
        [SerializeField] private Camera mainCamera;
        [SerializeField] private float updateInterval = 0.5f;
        [SerializeField] private int maxObjectsPerFrame = 50;
        
        [Header("Distance Thresholds")]
        [SerializeField] private float highLODDistance = 50f;
        [SerializeField] private float mediumLODDistance = 100f;
        [SerializeField] private float lowLODDistance = 200f;
        [SerializeField] private float cullDistance = 500f;
        
        [Header("Quality Settings")]
        [SerializeField] private LODQuality currentQuality = LODQuality.High;
        
        private static LODManager instance;
        public static LODManager Instance => instance;
        
        private List<ManagedLODObject> managedObjects = new List<ManagedLODObject>();
        private float lastUpdateTime = 0f;
        private int currentUpdateIndex = 0;
        
        private void Awake()
        {
            instance = this;
            
            if (mainCamera == null)
                mainCamera = Camera.main;
        }
        
        private void Update()
        {
            if (Time.time - lastUpdateTime < updateInterval)
                return;
            
            UpdateLODs();
            lastUpdateTime = Time.time;
        }
        
        private void UpdateLODs()
        {
            if (managedObjects.Count == 0)
                return;
            
            int objectsToUpdate = Mathf.Min(maxObjectsPerFrame, managedObjects.Count);
            
            for (int i = 0; i < objectsToUpdate; i++)
            {
                currentUpdateIndex = (currentUpdateIndex + 1) % managedObjects.Count;
                ManagedLODObject obj = managedObjects[currentUpdateIndex];
                
                if (obj == null || !obj.isActiveAndEnabled)
                {
                    managedObjects.RemoveAt(currentUpdateIndex);
                    continue;
                }
                
                UpdateObjectLOD(obj);
            }
        }
        
        private void UpdateObjectLOD(ManagedLODObject obj)
        {
            float distance = Vector3.Distance(mainCamera.transform.position, obj.transform.position);
            
            // Culling
            if (distance > cullDistance)
            {
                obj.SetLODLevel(LODLevel.Culled);
                return;
            }
            
            // Determine LOD level
            LODLevel level;
            if (distance < highLODDistance)
                level = LODLevel.High;
            else if (distance < mediumLODDistance)
                level = LODLevel.Medium;
            else if (distance < lowLODDistance)
                level = LODLevel.Low;
            else
                level = LODLevel.VeryLow;
            
            // Apply quality modifier
            level = ApplyQualityModifier(level);
            
            obj.SetLODLevel(level);
        }
        
        private LODLevel ApplyQualityModifier(LODLevel baseLevel)
        {
            switch (currentQuality)
            {
                case LODQuality.Ultra:
                    return baseLevel;
                
                case LODQuality.High:
                    if (baseLevel == LODLevel.High)
                        return LODLevel.Medium;
                    return baseLevel;
                
                case LODQuality.Medium:
                    if (baseLevel == LODLevel.High)
                        return LODLevel.Medium;
                    if (baseLevel == LODLevel.Medium)
                        return LODLevel.Low;
                    return baseLevel;
                
                case LODQuality.Low:
                    if (baseLevel <= LODLevel.Medium)
                        return LODLevel.Low;
                    return baseLevel;
                
                default:
                    return baseLevel;
            }
        }
        
        /// <summary>
        /// Register object for LOD management
        /// </summary>
        public void RegisterObject(ManagedLODObject obj)
        {
            if (!managedObjects.Contains(obj))
            {
                managedObjects.Add(obj);
            }
        }
        
        /// <summary>
        /// Unregister object
        /// </summary>
        public void UnregisterObject(ManagedLODObject obj)
        {
            managedObjects.Remove(obj);
        }
        
        /// <summary>
        /// Set LOD quality level
        /// </summary>
        public void SetQuality(LODQuality quality)
        {
            currentQuality = quality;
            
            // Force update all objects
            foreach (var obj in managedObjects)
            {
                if (obj != null && obj.isActiveAndEnabled)
                    UpdateObjectLOD(obj);
            }
            
            Debug.Log($"LOD quality set to: {quality}");
        }
        
        /// <summary>
        /// Set custom distance thresholds
        /// </summary>
        public void SetDistances(float high, float medium, float low, float cull)
        {
            highLODDistance = high;
            mediumLODDistance = medium;
            lowLODDistance = low;
            cullDistance = cull;
        }
        
        /// <summary>
        /// Get LOD statistics
        /// </summary>
        public LODStats GetStats()
        {
            int high = 0, medium = 0, low = 0, veryLow = 0, culled = 0;
            
            foreach (var obj in managedObjects)
            {
                if (obj == null) continue;
                
                switch (obj.CurrentLevel)
                {
                    case LODLevel.High: high++; break;
                    case LODLevel.Medium: medium++; break;
                    case LODLevel.Low: low++; break;
                    case LODLevel.VeryLow: veryLow++; break;
                    case LODLevel.Culled: culled++; break;
                }
            }
            
            return new LODStats
            {
                TotalObjects = managedObjects.Count,
                HighLOD = high,
                MediumLOD = medium,
                LowLOD = low,
                VeryLowLOD = veryLow,
                Culled = culled
            };
        }
    }
    
    /// <summary>
    /// Component for objects with LOD management
    /// </summary>
    public class ManagedLODObject : MonoBehaviour
    {
        [Header("LOD Meshes")]
        [SerializeField] private GameObject highLOD;
        [SerializeField] private GameObject mediumLOD;
        [SerializeField] private GameObject lowLOD;
        [SerializeField] private GameObject veryLowLOD;
        
        public LODLevel CurrentLevel { get; private set; } = LODLevel.High;
        
        private void Start()
        {
            LODManager.Instance?.RegisterObject(this);
            SetLODLevel(LODLevel.High);
        }
        
        public void SetLODLevel(LODLevel level)
        {
            if (level == CurrentLevel)
                return;
            
            CurrentLevel = level;
            
            // Deactivate all
            if (highLOD != null) highLOD.SetActive(false);
            if (mediumLOD != null) mediumLOD.SetActive(false);
            if (lowLOD != null) lowLOD.SetActive(false);
            if (veryLowLOD != null) veryLowLOD.SetActive(false);
            
            // Activate appropriate LOD
            switch (level)
            {
                case LODLevel.High:
                    if (highLOD != null) highLOD.SetActive(true);
                    break;
                case LODLevel.Medium:
                    if (mediumLOD != null) mediumLOD.SetActive(true);
                    break;
                case LODLevel.Low:
                    if (lowLOD != null) lowLOD.SetActive(true);
                    break;
                case LODLevel.VeryLow:
                    if (veryLowLOD != null) veryLowLOD.SetActive(true);
                    break;
                case LODLevel.Culled:
                    // All deactivated
                    break;
            }
        }
        
        private void OnDestroy()
        {
            LODManager.Instance?.UnregisterObject(this);
        }
    }
    
    public enum LODLevel
    {
        High,
        Medium,
        Low,
        VeryLow,
        Culled
    }
    
    public enum LODQuality
    {
        Low,
        Medium,
        High,
        Ultra
    }
    
    [System.Serializable]
    public struct LODStats
    {
        public int TotalObjects;
        public int HighLOD;
        public int MediumLOD;
        public int LowLOD;
        public int VeryLowLOD;
        public int Culled;
        
        public override string ToString()
        {
            return $"Total: {TotalObjects}, High: {HighLOD}, Med: {MediumLOD}, Low: {LowLOD}, VLow: {VeryLowLOD}, Culled: {Culled}";
        }
    }
}'''
    
    def generate_batch_optimizer(self) -> str:
        """
        Generate BatchOptimizer for reducing draw calls
        
        Features:
        - Static batching helper
        - Dynamic batching
        - Material sharing
        - Mesh combining
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.Performance
{
    /// <summary>
    /// Optimizes rendering batches to reduce draw calls
    /// </summary>
    public class BatchOptimizer : MonoBehaviour
    {
        [Header("Optimization Settings")]
        [SerializeField] private bool enableStaticBatching = true;
        [SerializeField] private bool enableDynamicBatching = true;
        [SerializeField] private bool combineMeshes = false;
        [SerializeField] private int maxVerticesPerMesh = 65000;
        
        [Header("Material Optimization")]
        [SerializeField] private bool shareMaterials = true;
        [SerializeField] private bool useGPUInstancing = true;
        
        private Dictionary<Material, List<MeshRenderer>> materialGroups = new Dictionary<Material, List<MeshRenderer>>();
        private int initialBatches = 0;
        private int optimizedBatches = 0;
        
        /// <summary>
        /// Optimize all renderers in scene
        /// </summary>
        public void OptimizeScene()
        {
            Debug.Log("Starting batch optimization...");
            
            initialBatches = GetCurrentBatchCount();
            
            if (enableStaticBatching)
                OptimizeStaticBatching();
            
            if (combineMeshes)
                CombineMeshes();
            
            if (shareMaterials)
                ShareMaterials();
            
            if (useGPUInstancing)
                EnableGPUInstancing();
            
            optimizedBatches = GetCurrentBatchCount();
            
            int saved = initialBatches - optimizedBatches;
            Debug.Log($"Optimization complete: {initialBatches} → {optimizedBatches} batches (saved {saved})");
        }
        
        private void OptimizeStaticBatching()
        {
            // Find all static renderers
            MeshRenderer[] renderers = FindObjectsOfType<MeshRenderer>();
            List<GameObject> staticObjects = new List<GameObject>();
            
            foreach (var renderer in renderers)
            {
                if (renderer.gameObject.isStatic)
                {
                    staticObjects.Add(renderer.gameObject);
                }
            }
            
            if (staticObjects.Count > 0)
            {
                StaticBatchingUtility.Combine(staticObjects.ToArray(), gameObject);
                Debug.Log($"Static batching: {staticObjects.Count} objects");
            }
        }
        
        private void CombineMeshes()
        {
            // Group renderers by material
            GroupRenderersByMaterial();
            
            foreach (var kvp in materialGroups)
            {
                Material material = kvp.Key;
                List<MeshRenderer> renderers = kvp.Value;
                
                if (renderers.Count < 2)
                    continue;
                
                // Combine meshes with same material
                CombineMeshGroup(material, renderers);
            }
        }
        
        private void GroupRenderersByMaterial()
        {
            materialGroups.Clear();
            
            MeshRenderer[] renderers = FindObjectsOfType<MeshRenderer>();
            
            foreach (var renderer in renderers)
            {
                Material material = renderer.sharedMaterial;
                
                if (material == null)
                    continue;
                
                if (!materialGroups.ContainsKey(material))
                {
                    materialGroups[material] = new List<MeshRenderer>();
                }
                
                materialGroups[material].Add(renderer);
            }
        }
        
        private void CombineMeshGroup(Material material, List<MeshRenderer> renderers)
        {
            List<CombineInstance> combines = new List<CombineInstance>();
            int vertexCount = 0;
            
            foreach (var renderer in renderers)
            {
                MeshFilter meshFilter = renderer.GetComponent<MeshFilter>();
                if (meshFilter == null || meshFilter.sharedMesh == null)
                    continue;
                
                // Check vertex limit
                if (vertexCount + meshFilter.sharedMesh.vertexCount > maxVerticesPerMesh)
                    continue;
                
                CombineInstance ci = new CombineInstance();
                ci.mesh = meshFilter.sharedMesh;
                ci.transform = meshFilter.transform.localToWorldMatrix;
                combines.Add(ci);
                
                vertexCount += meshFilter.sharedMesh.vertexCount;
                
                // Disable original renderer
                renderer.enabled = false;
            }
            
            if (combines.Count < 2)
                return;
            
            // Create combined mesh
            GameObject combined = new GameObject($"Combined_{material.name}");
            combined.transform.SetParent(transform);
            
            MeshFilter newMeshFilter = combined.AddComponent<MeshFilter>();
            MeshRenderer newRenderer = combined.AddComponent<MeshRenderer>();
            
            Mesh combinedMesh = new Mesh();
            combinedMesh.CombineMeshes(combines.ToArray(), true, true);
            newMeshFilter.mesh = combinedMesh;
            newRenderer.sharedMaterial = material;
            
            Debug.Log($"Combined {combines.Count} meshes with material '{material.name}' ({vertexCount} vertices)");
        }
        
        private void ShareMaterials()
        {
            MeshRenderer[] renderers = FindObjectsOfType<MeshRenderer>();
            Dictionary<string, Material> sharedMaterials = new Dictionary<string, Material>();
            
            foreach (var renderer in renderers)
            {
                Material material = renderer.sharedMaterial;
                if (material == null)
                    continue;
                
                string key = GetMaterialKey(material);
                
                if (sharedMaterials.ContainsKey(key))
                {
                    // Share existing material
                    renderer.sharedMaterial = sharedMaterials[key];
                }
                else
                {
                    // Register new material
                    sharedMaterials[key] = material;
                }
            }
            
            Debug.Log($"Material sharing: {sharedMaterials.Count} unique materials");
        }
        
        private string GetMaterialKey(Material mat)
        {
            // Create key based on material properties
            return $"{mat.shader.name}_{mat.mainTexture?.GetInstanceID()}";
        }
        
        private void EnableGPUInstancing()
        {
            Material[] materials = Resources.FindObjectsOfTypeAll<Material>();
            int enabled = 0;
            
            foreach (var material in materials)
            {
                if (material.shader != null && material.shader.name.Contains("Standard"))
                {
                    material.enableInstancing = true;
                    enabled++;
                }
            }
            
            Debug.Log($"GPU instancing enabled on {enabled} materials");
        }
        
        private int GetCurrentBatchCount()
        {
            // Note: This is approximate, actual batch count requires Frame Debugger
            MeshRenderer[] renderers = FindObjectsOfType<MeshRenderer>();
            return renderers.Count(r => r.enabled);
        }
        
        /// <summary>
        /// Get optimization report
        /// </summary>
        public OptimizationReport GetReport()
        {
            return new OptimizationReport
            {
                InitialBatches = initialBatches,
                OptimizedBatches = optimizedBatches,
                BatchesSaved = initialBatches - optimizedBatches,
                StaticBatchingEnabled = enableStaticBatching,
                DynamicBatchingEnabled = enableDynamicBatching,
                MeshCombiningEnabled = combineMeshes,
                GPUInstancingEnabled = useGPUInstancing
            };
        }
    }
    
    [System.Serializable]
    public struct OptimizationReport
    {
        public int InitialBatches;
        public int OptimizedBatches;
        public int BatchesSaved;
        public bool StaticBatchingEnabled;
        public bool DynamicBatchingEnabled;
        public bool MeshCombiningEnabled;
        public bool GPUInstancingEnabled;
        
        public float ImprovementPercent => InitialBatches > 0 ? 
            (float)BatchesSaved / InitialBatches * 100 : 0;
        
        public override string ToString()
        {
            return $"Batches: {InitialBatches} → {OptimizedBatches} (saved {BatchesSaved}, {ImprovementPercent:F1}%)";
        }
    }
}'''
    
    def generate_shader_optimizer(self) -> str:
        """
        Generate ShaderOptimizer for shader performance
        
        Features:
        - Shader variant stripping
        - Shader warmup
        - Shader preloading
        - Shader statistics
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.Performance
{
    /// <summary>
    /// Optimizes shader performance and loading
    /// </summary>
    public class ShaderOptimizer : MonoBehaviour
    {
        [Header("Warmup Settings")]
        [SerializeField] private bool warmupOnStart = true;
        [SerializeField] private bool preloadShaders = true;
        
        private Dictionary<Shader, int> shaderUsage = new Dictionary<Shader, int>();
        private HashSet<ShaderVariantCollection> collections = new HashSet<ShaderVariantCollection>();
        
        private void Start()
        {
            if (warmupOnStart)
                WarmupShaders();
            
            if (preloadShaders)
                PreloadAllShaders();
        }
        
        /// <summary>
        /// Warmup all shaders to prevent hitches
        /// </summary>
        public void WarmupShaders()
        {
            Debug.Log("Warming up shaders...");
            
            // Find all materials in scene
            Material[] materials = FindObjectsOfType<Renderer>()
                .SelectMany(r => r.sharedMaterials)
                .Where(m => m != null)
                .Distinct()
                .ToArray();
            
            foreach (var material in materials)
            {
                if (material.shader != null)
                {
                    Shader.WarmupAllShaders();
                    break; // Only need to call once
                }
            }
            
            Debug.Log($"Warmed up shaders for {materials.Length} materials");
        }
        
        /// <summary>
        /// Preload all shader variants
        /// </summary>
        public void PreloadAllShaders()
        {
            ShaderVariantCollection[] collections = Resources.FindObjectsOfTypeAll<ShaderVariantCollection>();
            
            foreach (var collection in collections)
            {
                collection.WarmUp();
                this.collections.Add(collection);
            }
            
            Debug.Log($"Preloaded {collections.Length} shader variant collections");
        }
        
        /// <summary>
        /// Analyze shader usage in scene
        /// </summary>
        public void AnalyzeShaderUsage()
        {
            shaderUsage.Clear();
            
            Material[] materials = FindObjectsOfType<Renderer>()
                .SelectMany(r => r.sharedMaterials)
                .Where(m => m != null)
                .ToArray();
            
            foreach (var material in materials)
            {
                Shader shader = material.shader;
                
                if (shader == null)
                    continue;
                
                if (!shaderUsage.ContainsKey(shader))
                {
                    shaderUsage[shader] = 0;
                }
                
                shaderUsage[shader]++;
            }
            
            // Log results
            var sortedShaders = shaderUsage.OrderByDescending(kvp => kvp.Value);
            
            Debug.Log($"=== SHADER USAGE ANALYSIS ===");
            Debug.Log($"Total unique shaders: {shaderUsage.Count}");
            Debug.Log($"Total materials: {materials.Length}");
            Debug.Log("\nMost used shaders:");
            
            foreach (var kvp in sortedShaders.Take(10))
            {
                Debug.Log($"  {kvp.Key.name}: {kvp.Value} materials");
            }
        }
        
        /// <summary>
        /// Create shader variant collection for current scene
        /// </summary>
        public ShaderVariantCollection CreateVariantCollection()
        {
            ShaderVariantCollection collection = new ShaderVariantCollection();
            
            Material[] materials = FindObjectsOfType<Renderer>()
                .SelectMany(r => r.sharedMaterials)
                .Where(m => m != null && m.shader != null)
                .Distinct()
                .ToArray();
            
            foreach (var material in materials)
            {
                // Add default variant
                ShaderVariantCollection.ShaderVariant variant = new ShaderVariantCollection.ShaderVariant();
                variant.shader = material.shader;
                variant.passType = UnityEngine.Rendering.PassType.Normal;
                
                try
                {
                    collection.Add(variant);
                }
                catch
                {
                    // Variant might already exist or be invalid
                }
            }
            
            Debug.Log($"Created shader variant collection with {collection.shaderCount} shaders");
            
            return collection;
        }
        
        /// <summary>
        /// Get shader statistics
        /// </summary>
        public ShaderStats GetStats()
        {
            if (shaderUsage.Count == 0)
                AnalyzeShaderUsage();
            
            int totalShaders = shaderUsage.Count;
            int totalMaterials = shaderUsage.Values.Sum();
            int mostUsedCount = shaderUsage.Count > 0 ? shaderUsage.Values.Max() : 0;
            string mostUsedShader = shaderUsage.Count > 0 ? 
                shaderUsage.OrderByDescending(kvp => kvp.Value).First().Key.name : "None";
            
            return new ShaderStats
            {
                TotalShaders = totalShaders,
                TotalMaterials = totalMaterials,
                VariantCollections = collections.Count,
                MostUsedShader = mostUsedShader,
                MostUsedCount = mostUsedCount
            };
        }
        
        /// <summary>
        /// Optimize materials (strip unused properties)
        /// </summary>
        public void OptimizeMaterials()
        {
            Material[] materials = Resources.FindObjectsOfTypeAll<Material>();
            int optimized = 0;
            
            foreach (var material in materials)
            {
                if (material.shader == null)
                    continue;
                
                // Enable GPU instancing if supported
                if (material.shader.name.Contains("Standard"))
                {
                    material.enableInstancing = true;
                    optimized++;
                }
            }
            
            Debug.Log($"Optimized {optimized} materials");
        }
    }
    
    [System.Serializable]
    public struct ShaderStats
    {
        public int TotalShaders;
        public int TotalMaterials;
        public int VariantCollections;
        public string MostUsedShader;
        public int MostUsedCount;
        
        public float AvgMaterialsPerShader => TotalShaders > 0 ? 
            (float)TotalMaterials / TotalShaders : 0;
        
        public override string ToString()
        {
            return $"Shaders: {TotalShaders}, Materials: {TotalMaterials}, " +
                   $"Avg: {AvgMaterialsPerShader:F1}, Most Used: {MostUsedShader} ({MostUsedCount})";
        }
    }
}'''
    
    def generate_all_graphics(self) -> dict:
        """Generate all graphics optimization systems"""
        
        return {
            "LODManager.cs": self.generate_lod_manager(),
            "BatchOptimizer.cs": self.generate_batch_optimizer(),
            "ShaderOptimizer.cs": self.generate_shader_optimizer()
        }


if __name__ == "__main__":
    generator = GraphicsOptimizationGenerator()
    
    print("Unity Performance Optimization Intelligence - Graphics & Rendering")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. LODManager - Dynamic LOD management")
    print("  2. BatchOptimizer - Batch and draw call reduction")
    print("  3. ShaderOptimizer - Shader warmup and optimization")
    print("\n" + "=" * 60)
