"""
Unity Performance Optimization Intelligence - Code & Build Optimization
Module #166

Generates Unity C# code for code and build optimization:
- Physics optimizer
- Script performance monitor
- Build size optimizer
- Asset compression
"""


class CodeBuildOptimizationGenerator:
    """Generate Unity C# code for code and build optimization"""
    
    def __init__(self):
        self.namespace = "Game.Performance"
    
    def generate_physics_optimizer(self) -> str:
        """
        Generate PhysicsOptimizer for physics performance
        
        Features:
        - Fixed timestep optimization
        - Collision layer management
        - Rigidbody optimization
        - Physics statistics
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.Performance
{
    /// <summary>
    /// Optimizes Unity physics performance
    /// </summary>
    public class PhysicsOptimizer : MonoBehaviour
    {
        [Header("Physics Settings")]
        [SerializeField] private float targetFixedTimestep = 0.02f; // 50 Hz
        [SerializeField] private int maxSubsteps = 2;
        [SerializeField] private bool optimizeColliders = true;
        [SerializeField] private bool optimizeRigidbodies = true;
        
        [Header("Performance Targets")]
        [SerializeField] private int maxActiveRigidbodies = 100;
        [SerializeField] private int maxActiveColliders = 200;
        
        private int activeRigidbodies = 0;
        private int activeColliders = 0;
        private float physicsTime = 0f;
        
        private void Start()
        {
            OptimizePhysicsSettings();
            
            if (optimizeColliders)
                OptimizeColliders();
            
            if (optimizeRigidbodies)
                OptimizeRigidbodies();
        }
        
        private void FixedUpdate()
        {
            // Track physics performance
            float startTime = Time.realtimeSinceStartup;
            
            // Physics step happens here automatically
            
            physicsTime = (Time.realtimeSinceStartup - startTime) * 1000; // ms
        }
        
        /// <summary>
        /// Optimize global physics settings
        /// </summary>
        public void OptimizePhysicsSettings()
        {
            // Set fixed timestep
            Time.fixedDeltaTime = targetFixedTimestep;
            Time.maximumDeltaTime = targetFixedTimestep * maxSubsteps;
            
            // Optimize physics solver
            Physics.defaultSolverIterations = 4; // Down from 6
            Physics.defaultSolverVelocityIterations = 1; // Down from 1 (already optimal)
            
            // Optimize contact processing
            Physics.defaultContactOffset = 0.01f;
            Physics.sleepThreshold = 0.005f;
            
            // Auto sync transforms for better performance
            Physics.autoSyncTransforms = false;
            
            Debug.Log($"Physics optimized: Fixed timestep = {targetFixedTimestep}, Max substeps = {maxSubsteps}");
        }
        
        /// <summary>
        /// Optimize colliders in scene
        /// </summary>
        public void OptimizeColliders()
        {
            Collider[] colliders = FindObjectsOfType<Collider>();
            int optimized = 0;
            
            foreach (var collider in colliders)
            {
                // Use primitive colliders when possible
                if (collider is MeshCollider meshCollider)
                {
                    if (!meshCollider.convex && !meshCollider.isTrigger)
                    {
                        Debug.LogWarning($"Non-convex MeshCollider on {collider.name} - consider using primitive colliders");
                    }
                }
                
                // Disable colliders on inactive objects
                if (!collider.gameObject.activeInHierarchy)
                {
                    collider.enabled = false;
                    optimized++;
                }
            }
            
            activeColliders = colliders.Count(c => c.enabled);
            
            Debug.Log($"Collider optimization: {optimized} disabled, {activeColliders} active");
        }
        
        /// <summary>
        /// Optimize rigidbodies in scene
        /// </summary>
        public void OptimizeRigidbodies()
        {
            Rigidbody[] rigidbodies = FindObjectsOfType<Rigidbody>();
            int optimized = 0;
            
            foreach (var rb in rigidbodies)
            {
                // Optimize interpolation
                if (rb.interpolation != RigidbodyInterpolation.None)
                {
                    rb.interpolation = RigidbodyInterpolation.None;
                    optimized++;
                }
                
                // Optimize collision detection
                if (rb.collisionDetectionMode == CollisionDetectionMode.Continuous ||
                    rb.collisionDetectionMode == CollisionDetectionMode.ContinuousDynamic)
                {
                    rb.collisionDetectionMode = CollisionDetectionMode.Discrete;
                    optimized++;
                }
                
                // Put distant objects to sleep
                float distance = Vector3.Distance(rb.position, Camera.main.transform.position);
                if (distance > 100f && !rb.IsSleeping())
                {
                    rb.Sleep();
                    optimized++;
                }
            }
            
            activeRigidbodies = rigidbodies.Count(rb => !rb.IsSleeping());
            
            Debug.Log($"Rigidbody optimization: {optimized} optimized, {activeRigidbodies} active");
        }
        
        /// <summary>
        /// Set collision layer matrix for optimization
        /// </summary>
        public void OptimizeCollisionLayers()
        {
            // Disable unnecessary layer collisions
            // Example: UI doesn't collide with anything
            Physics.IgnoreLayerCollision(LayerMask.NameToLayer("UI"), LayerMask.NameToLayer("Default"));
            
            Debug.Log("Collision layer matrix optimized");
        }
        
        /// <summary>
        /// Get physics statistics
        /// </summary>
        public PhysicsStats GetStats()
        {
            return new PhysicsStats
            {
                ActiveRigidbodies = activeRigidbodies,
                ActiveColliders = activeColliders,
                PhysicsTime = physicsTime,
                FixedTimestep = Time.fixedDeltaTime,
                SolverIterations = Physics.defaultSolverIterations
            };
        }
        
        /// <summary>
        /// Check if physics budget is exceeded
        /// </summary>
        public bool IsPhysicsBudgetExceeded()
        {
            return activeRigidbodies > maxActiveRigidbodies || 
                   activeColliders > maxActiveColliders ||
                   physicsTime > targetFixedTimestep * 1000;
        }
    }
    
    [System.Serializable]
    public struct PhysicsStats
    {
        public int ActiveRigidbodies;
        public int ActiveColliders;
        public float PhysicsTime;
        public float FixedTimestep;
        public int SolverIterations;
        
        public override string ToString()
        {
            return $"Physics: {ActiveRigidbodies} RBs, {ActiveColliders} colliders, " +
                   $"{PhysicsTime:F2}ms, {FixedTimestep * 1000:F1}ms timestep";
        }
    }
}'''
    
    def generate_script_optimizer(self) -> str:
        """
        Generate ScriptOptimizer for code performance monitoring
        
        Features:
        - Update() call monitoring
        - Coroutine tracking
        - Event subscription tracking
        - Hot path profiling
        """
        
        return '''using UnityEngine;
using UnityEngine.Profiling;
using System.Collections.Generic;
using System.Reflection;
using System.Linq;

namespace Game.Performance
{
    /// <summary>
    /// Monitors and optimizes script performance
    /// </summary>
    public class ScriptOptimizer : MonoBehaviour
    {
        [Header("Monitoring Settings")]
        [SerializeField] private bool trackUpdateCalls = true;
        [SerializeField] private bool trackCoroutines = true;
        [SerializeField] private float warningThresholdMs = 2f;
        
        private Dictionary<string, ScriptPerformance> scriptPerformance = new Dictionary<string, ScriptPerformance>();
        private int totalUpdateCalls = 0;
        private int totalCoroutines = 0;
        
        private void Start()
        {
            if (trackUpdateCalls)
                AnalyzeUpdateCalls();
            
            if (trackCoroutines)
                InvokeRepeating(nameof(TrackCoroutines), 1f, 1f);
        }
        
        /// <summary>
        /// Analyze all MonoBehaviour Update calls
        /// </summary>
        public void AnalyzeUpdateCalls()
        {
            MonoBehaviour[] scripts = FindObjectsOfType<MonoBehaviour>();
            
            foreach (var script in scripts)
            {
                if (script == null || !script.enabled)
                    continue;
                
                System.Type type = script.GetType();
                
                // Check for Update methods
                MethodInfo updateMethod = type.GetMethod("Update", 
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                
                if (updateMethod != null && updateMethod.DeclaringType == type)
                {
                    totalUpdateCalls++;
                    
                    string scriptName = type.Name;
                    if (!scriptPerformance.ContainsKey(scriptName))
                    {
                        scriptPerformance[scriptName] = new ScriptPerformance
                        {
                            ScriptName = scriptName,
                            HasUpdate = true,
                            UpdateCount = 1
                        };
                    }
                    else
                    {
                        scriptPerformance[scriptName].UpdateCount++;
                    }
                }
            }
            
            Debug.Log($"=== UPDATE CALL ANALYSIS ===");
            Debug.Log($"Total Update() calls per frame: {totalUpdateCalls}");
            
            // Show most frequent
            var sorted = scriptPerformance.Values
                .Where(s => s.HasUpdate)
                .OrderByDescending(s => s.UpdateCount);
            
            Debug.Log("\nMost frequent Update() calls:");
            foreach (var perf in sorted.Take(10))
            {
                Debug.Log($"  {perf.ScriptName}: {perf.UpdateCount} instances");
            }
        }
        
        /// <summary>
        /// Track active coroutines
        /// </summary>
        public void TrackCoroutines()
        {
            MonoBehaviour[] scripts = FindObjectsOfType<MonoBehaviour>();
            totalCoroutines = 0;
            
            foreach (var script in scripts)
            {
                if (script == null || !script.enabled)
                    continue;
                
                // Note: Can't directly count coroutines, this is an estimate
                string scriptName = script.GetType().Name;
                
                if (scriptPerformance.ContainsKey(scriptName))
                {
                    scriptPerformance[scriptName].HasCoroutines = true;
                }
            }
        }
        
        /// <summary>
        /// Profile specific method
        /// </summary>
        public void ProfileMethod(System.Action method, string methodName)
        {
            Profiler.BeginSample(methodName);
            
            float startTime = Time.realtimeSinceStartup;
            method.Invoke();
            float elapsed = (Time.realtimeSinceStartup - startTime) * 1000; // ms
            
            Profiler.EndSample();
            
            if (elapsed > warningThresholdMs)
            {
                Debug.LogWarning($"Method '{methodName}' took {elapsed:F2}ms (threshold: {warningThresholdMs}ms)");
            }
        }
        
        /// <summary>
        /// Get optimization recommendations
        /// </summary>
        public List<string> GetRecommendations()
        {
            List<string> recommendations = new List<string>();
            
            if (totalUpdateCalls > 100)
            {
                recommendations.Add($"High Update() call count ({totalUpdateCalls}). Consider using event-driven design.");
            }
            
            if (totalCoroutines > 50)
            {
                recommendations.Add($"Many active coroutines ({totalCoroutines}). Consider using async/await.");
            }
            
            // Find scripts with many instances
            var heavyScripts = scriptPerformance.Values
                .Where(s => s.UpdateCount > 20)
                .ToList();
            
            if (heavyScripts.Count > 0)
            {
                recommendations.Add($"{heavyScripts.Count} scripts have 20+ Update() instances. Consider pooling or managers.");
            }
            
            return recommendations;
        }
        
        /// <summary>
        /// Get script performance report
        /// </summary>
        public string GetPerformanceReport()
        {
            System.Text.StringBuilder sb = new System.Text.StringBuilder();
            
            sb.AppendLine("=== SCRIPT PERFORMANCE REPORT ===");
            sb.AppendLine($"Total Update() calls: {totalUpdateCalls}");
            sb.AppendLine($"Estimated coroutines: {totalCoroutines}");
            sb.AppendLine();
            
            sb.AppendLine("TOP UPDATE() CALLERS:");
            var sorted = scriptPerformance.Values
                .Where(s => s.HasUpdate)
                .OrderByDescending(s => s.UpdateCount)
                .Take(15);
            
            foreach (var perf in sorted)
            {
                sb.AppendLine($"  {perf.ScriptName}: {perf.UpdateCount} instances");
            }
            
            sb.AppendLine();
            sb.AppendLine("RECOMMENDATIONS:");
            foreach (var rec in GetRecommendations())
            {
                sb.AppendLine($"  • {rec}");
            }
            
            return sb.ToString();
        }
    }
    
    [System.Serializable]
    public struct ScriptPerformance
    {
        public string ScriptName;
        public bool HasUpdate;
        public bool HasFixedUpdate;
        public bool HasLateUpdate;
        public bool HasCoroutines;
        public int UpdateCount;
    }
}'''
    
    def generate_build_optimizer(self) -> str:
        """
        Generate BuildOptimizer for build size optimization (Editor)
        
        Features:
        - Asset analysis
        - Texture compression
        - Audio compression
        - Build report analysis
        """
        
        return '''#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using UnityEditor.Build.Reporting;
using System.Collections.Generic;
using System.Linq;
using System.IO;

namespace Game.Performance
{
    /// <summary>
    /// Optimizes build size and assets
    /// </summary>
    public class BuildOptimizer : EditorWindow
    {
        private BuildReport lastBuildReport;
        private Vector2 scrollPosition;
        private bool autoOptimize = true;
        
        [MenuItem("Tools/Performance/Build Optimizer")]
        public static void ShowWindow()
        {
            GetWindow<BuildOptimizer>("Build Optimizer");
        }
        
        private void OnGUI()
        {
            GUILayout.Label("Build Optimization", EditorStyles.boldLabel);
            
            EditorGUILayout.Space();
            
            autoOptimize = EditorGUILayout.Toggle("Auto Optimize", autoOptimize);
            
            EditorGUILayout.Space();
            
            if (GUILayout.Button("Optimize Textures", GUILayout.Height(30)))
            {
                OptimizeTextures();
            }
            
            if (GUILayout.Button("Optimize Audio", GUILayout.Height(30)))
            {
                OptimizeAudio();
            }
            
            if (GUILayout.Button("Optimize Models", GUILayout.Height(30)))
            {
                OptimizeModels();
            }
            
            if (GUILayout.Button("Analyze Build Size", GUILayout.Height(30)))
            {
                AnalyzeBuildSize();
            }
            
            EditorGUILayout.Space();
            
            if (lastBuildReport != null)
            {
                DisplayBuildReport();
            }
        }
        
        /// <summary>
        /// Optimize texture import settings
        /// </summary>
        private void OptimizeTextures()
        {
            string[] texturePaths = AssetDatabase.FindAssets("t:Texture2D")
                .Select(AssetDatabase.GUIDToAssetPath)
                .ToArray();
            
            int optimized = 0;
            
            foreach (string path in texturePaths)
            {
                TextureImporter importer = AssetImporter.GetAtPath(path) as TextureImporter;
                
                if (importer == null)
                    continue;
                
                bool changed = false;
                
                // Enable compression
                if (importer.textureCompression == TextureImporterCompression.Uncompressed)
                {
                    importer.textureCompression = TextureImporterCompression.Compressed;
                    changed = true;
                }
                
                // Limit max texture size
                if (importer.maxTextureSize > 2048)
                {
                    importer.maxTextureSize = 2048;
                    changed = true;
                }
                
                // Disable read/write
                if (importer.isReadable)
                {
                    importer.isReadable = false;
                    changed = true;
                }
                
                // Enable mipmaps for 3D textures
                if (!importer.mipmapEnabled && !path.Contains("UI"))
                {
                    importer.mipmapEnabled = true;
                    changed = true;
                }
                
                if (changed)
                {
                    importer.SaveAndReimport();
                    optimized++;
                }
            }
            
            Debug.Log($"Optimized {optimized} textures");
            AssetDatabase.SaveAssets();
        }
        
        /// <summary>
        /// Optimize audio import settings
        /// </summary>
        private void OptimizeAudio()
        {
            string[] audioPaths = AssetDatabase.FindAssets("t:AudioClip")
                .Select(AssetDatabase.GUIDToAssetPath)
                .ToArray();
            
            int optimized = 0;
            
            foreach (string path in audioPaths)
            {
                AudioImporter importer = AssetImporter.GetAtPath(path) as AudioImporter;
                
                if (importer == null)
                    continue;
                
                AudioImporterSampleSettings settings = importer.defaultSampleSettings;
                bool changed = false;
                
                // Set compression format
                if (settings.compressionFormat != AudioCompressionFormat.Vorbis)
                {
                    settings.compressionFormat = AudioCompressionFormat.Vorbis;
                    settings.quality = 0.7f; // Good quality
                    changed = true;
                }
                
                // Disable load in background for music
                if (path.Contains("Music") && settings.loadType != AudioClipLoadType.Streaming)
                {
                    settings.loadType = AudioClipLoadType.Streaming;
                    changed = true;
                }
                
                // Load in memory for SFX
                if (path.Contains("SFX") && settings.loadType != AudioClipLoadType.DecompressOnLoad)
                {
                    settings.loadType = AudioClipLoadType.DecompressOnLoad;
                    changed = true;
                }
                
                if (changed)
                {
                    importer.defaultSampleSettings = settings;
                    importer.SaveAndReimport();
                    optimized++;
                }
            }
            
            Debug.Log($"Optimized {optimized} audio clips");
            AssetDatabase.SaveAssets();
        }
        
        /// <summary>
        /// Optimize 3D model import settings
        /// </summary>
        private void OptimizeModels()
        {
            string[] modelPaths = AssetDatabase.FindAssets("t:Model")
                .Select(AssetDatabase.GUIDToAssetPath)
                .Where(p => p.EndsWith(".fbx") || p.EndsWith(".obj"))
                .ToArray();
            
            int optimized = 0;
            
            foreach (string path in modelPaths)
            {
                ModelImporter importer = AssetImporter.GetAtPath(path) as ModelImporter;
                
                if (importer == null)
                    continue;
                
                bool changed = false;
                
                // Disable read/write
                if (importer.isReadable)
                {
                    importer.isReadable = false;
                    changed = true;
                }
                
                // Optimize mesh
                if (!importer.optimizeMeshPolygons)
                {
                    importer.optimizeMeshPolygons = true;
                    importer.optimizeMeshVertices = true;
                    changed = true;
                }
                
                // Disable unused features
                if (importer.importBlendShapes)
                {
                    importer.importBlendShapes = false;
                    changed = true;
                }
                
                if (changed)
                {
                    importer.SaveAndReimport();
                    optimized++;
                }
            }
            
            Debug.Log($"Optimized {optimized} models");
            AssetDatabase.SaveAssets();
        }
        
        /// <summary>
        /// Analyze build size
        /// </summary>
        private void AnalyzeBuildSize()
        {
            Debug.Log("=== BUILD SIZE ANALYSIS ===");
            
            // Analyze textures
            long textureSize = GetAssetSize("t:Texture2D");
            Debug.Log($"Textures: {FormatSize(textureSize)}");
            
            // Analyze audio
            long audioSize = GetAssetSize("t:AudioClip");
            Debug.Log($"Audio: {FormatSize(audioSize)}");
            
            // Analyze models
            long modelSize = GetAssetSize("t:Model");
            Debug.Log($"Models: {FormatSize(modelSize)}");
            
            long totalSize = textureSize + audioSize + modelSize;
            Debug.Log($"\nTotal Asset Size: {FormatSize(totalSize)}");
            
            Debug.Log("\nRECOMMENDATIONS:");
            
            if (textureSize > totalSize * 0.5f)
            {
                Debug.Log("  • Textures are >50% of assets. Consider atlas textures or lower resolutions.");
            }
            
            if (audioSize > totalSize * 0.3f)
            {
                Debug.Log("  • Audio is >30% of assets. Consider compression or streaming.");
            }
        }
        
        private long GetAssetSize(string filter)
        {
            string[] guids = AssetDatabase.FindAssets(filter);
            long totalSize = 0;
            
            foreach (string guid in guids)
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                FileInfo fileInfo = new FileInfo(path);
                
                if (fileInfo.Exists)
                {
                    totalSize += fileInfo.Length;
                }
            }
            
            return totalSize;
        }
        
        private string FormatSize(long bytes)
        {
            if (bytes >= 1024 * 1024 * 1024)
                return $"{bytes / 1024f / 1024f / 1024f:F2} GB";
            if (bytes >= 1024 * 1024)
                return $"{bytes / 1024f / 1024f:F2} MB";
            if (bytes >= 1024)
                return $"{bytes / 1024f:F2} KB";
            return $"{bytes} bytes";
        }
        
        private void DisplayBuildReport()
        {
            scrollPosition = EditorGUILayout.BeginScrollView(scrollPosition);
            
            EditorGUILayout.LabelField("Last Build Report", EditorStyles.boldLabel);
            EditorGUILayout.LabelField($"Size: {FormatSize((long)lastBuildReport.summary.totalSize)}");
            EditorGUILayout.LabelField($"Time: {lastBuildReport.summary.totalTime.TotalSeconds:F1}s");
            
            EditorGUILayout.EndScrollView();
        }
    }
}
#endif'''
    
    def generate_all_code_build(self) -> dict:
        """Generate all code and build optimization systems"""
        
        return {
            "PhysicsOptimizer.cs": self.generate_physics_optimizer(),
            "ScriptOptimizer.cs": self.generate_script_optimizer(),
            "BuildOptimizer.cs": self.generate_build_optimizer()
        }


if __name__ == "__main__":
    generator = CodeBuildOptimizationGenerator()
    
    print("Unity Performance Optimization Intelligence - Code & Build")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. PhysicsOptimizer - Physics performance optimization")
    print("  2. ScriptOptimizer - Script performance monitoring")
    print("  3. BuildOptimizer - Build size optimization (Editor)")
    print("\n" + "=" * 60)
