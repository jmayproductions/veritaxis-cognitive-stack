"""
Asset Bundler Generator
Module #195 - Unity Build Automation

Generates asset bundle systems:
- AssetBundleBuilder: Asset bundle creation and management
- DependencyAnalyzer: Asset dependency tracking
- BundleOptimizer: Bundle size and load optimization
"""

from pathlib import Path
from typing import Dict


class AssetBundlerGenerator:
    """Generates asset bundle management and optimization systems"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir / "AssetBundles"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def generate_all(self) -> Dict[str, Path]:
        """Generate all asset bundle systems"""
        generated = {}
        
        generated["AssetBundleBuilder"] = self._generate_bundle_builder()
        generated["DependencyAnalyzer"] = self._generate_dependency_analyzer()
        generated["BundleOptimizer"] = self._generate_bundle_optimizer()
        
        return generated
    
    def _generate_bundle_builder(self) -> Path:
        """Generate asset bundle builder"""
        code = """#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using System;
using System.IO;
using System.Collections.Generic;
using System.Linq;

namespace BuildAutomation.AssetBundles
{
    /// <summary>
    /// Asset bundle creation and management system
    /// Builds and manages asset bundles for all platforms
    /// </summary>
    public class AssetBundleBuilder : EditorWindow
    {
        [Serializable]
        public class BundleConfig
        {
            public string bundleName;
            public List<string> assetPaths = new List<string>();
            public BuildAssetBundleOptions options;
            public bool enabled = true;
        }

        private List<BundleConfig> bundleConfigs = new List<BundleConfig>();
        private Vector2 scrollPosition;
        private string outputPath = "AssetBundles";

        [MenuItem("Tools/Build Automation/Asset Bundle Builder")]
        public static void ShowWindow()
        {
            var window = GetWindow<AssetBundleBuilder>("Asset Bundle Builder");
            window.minSize = new Vector2(800, 600);
        }

        private void OnGUI()
        {
            EditorGUILayout.LabelField("Asset Bundle Builder", EditorStyles.boldLabel);
            EditorGUILayout.Space();

            DrawSettings();
            EditorGUILayout.Space();
            
            scrollPosition = EditorGUILayout.BeginScrollView(scrollPosition);
            DrawBundleConfigs();
            EditorGUILayout.EndScrollView();

            EditorGUILayout.Space();
            DrawActions();
        }

        private void DrawSettings()
        {
            EditorGUILayout.BeginVertical("box");
            EditorGUILayout.LabelField("Build Settings", EditorStyles.boldLabel);
            
            outputPath = EditorGUILayout.TextField("Output Path", outputPath);
            
            if (GUILayout.Button("Select Output Directory"))
            {
                var selected = EditorUtility.OpenFolderPanel("Select Output Directory", outputPath, "");
                if (!string.IsNullOrEmpty(selected))
                {
                    outputPath = selected;
                }
            }
            
            EditorGUILayout.EndVertical();
        }

        private void DrawBundleConfigs()
        {
            EditorGUILayout.LabelField("Bundle Configurations", EditorStyles.boldLabel);
            
            for (int i = 0; i < bundleConfigs.Count; i++)
            {
                DrawBundleConfig(i);
            }
            
            if (GUILayout.Button("Add Bundle Configuration"))
            {
                bundleConfigs.Add(new BundleConfig { bundleName = $"bundle_{bundleConfigs.Count}" });
            }
        }

        private void DrawBundleConfig(int index)
        {
            var config = bundleConfigs[index];
            
            EditorGUILayout.BeginVertical("box");
            EditorGUILayout.BeginHorizontal();
            
            config.enabled = EditorGUILayout.Toggle(config.enabled, GUILayout.Width(20));
            config.bundleName = EditorGUILayout.TextField("Bundle Name", config.bundleName);
            
            if (GUILayout.Button("×", GUILayout.Width(25)))
            {
                bundleConfigs.RemoveAt(index);
                EditorGUILayout.EndHorizontal();
                EditorGUILayout.EndVertical();
                return;
            }
            
            EditorGUILayout.EndHorizontal();
            
            config.options = (BuildAssetBundleOptions)EditorGUILayout.EnumFlagsField("Options", config.options);
            
            EditorGUILayout.LabelField($"Assets ({config.assetPaths.Count})");
            
            if (GUILayout.Button("Add Assets"))
            {
                AddAssetsToBundle(config);
            }
            
            EditorGUILayout.EndVertical();
        }

        private void AddAssetsToBundle(BundleConfig config)
        {
            var paths = EditorUtility.OpenFilePanel("Select Assets", "Assets", "");
            if (!string.IsNullOrEmpty(paths))
            {
                config.assetPaths.Add(paths);
            }
        }

        private void DrawActions()
        {
            EditorGUILayout.BeginHorizontal();
            
            if (GUILayout.Button("Build All Platforms", GUILayout.Height(30)))
            {
                BuildAllPlatforms();
            }
            
            if (GUILayout.Button("Build Current Platform", GUILayout.Height(30)))
            {
                BuildForPlatform(EditorUserBuildSettings.activeBuildTarget);
            }
            
            if (GUILayout.Button("Clear Cache", GUILayout.Height(30)))
            {
                Caching.ClearCache();
                Debug.Log("Asset bundle cache cleared");
            }
            
            EditorGUILayout.EndHorizontal();
        }

        private void BuildAllPlatforms()
        {
            var platforms = new[] 
            {
                BuildTarget.StandaloneWindows64,
                BuildTarget.Android,
                BuildTarget.iOS,
                BuildTarget.WebGL
            };

            foreach (var platform in platforms)
            {
                BuildForPlatform(platform);
            }
        }

        private void BuildForPlatform(BuildTarget target)
        {
            var platformPath = Path.Combine(outputPath, target.ToString());
            Directory.CreateDirectory(platformPath);

            var manifest = BuildPipeline.BuildAssetBundles(
                platformPath,
                GetBundleBuilds(),
                BuildAssetBundleOptions.None,
                target
            );

            if (manifest != null)
            {
                Debug.Log($"Built {manifest.GetAllAssetBundles().Length} asset bundles for {target}");
            }
            else
            {
                Debug.LogError($"Failed to build asset bundles for {target}");
            }
        }

        private AssetBundleBuild[] GetBundleBuilds()
        {
            var builds = new List<AssetBundleBuild>();

            foreach (var config in bundleConfigs.Where(c => c.enabled))
            {
                builds.Add(new AssetBundleBuild
                {
                    assetBundleName = config.bundleName,
                    assetNames = config.assetPaths.ToArray()
                });
            }

            return builds.ToArray();
        }

        [MenuItem("Tools/Build Automation/Quick Build Asset Bundles")]
        public static void QuickBuildAssetBundles()
        {
            var outputPath = "AssetBundles/" + EditorUserBuildSettings.activeBuildTarget;
            Directory.CreateDirectory(outputPath);

            BuildPipeline.BuildAssetBundles(
                outputPath,
                BuildAssetBundleOptions.None,
                EditorUserBuildSettings.activeBuildTarget
            );

            Debug.Log($"Asset bundles built to: {outputPath}");
        }
    }
}
#endif
"""
        
        path = self.output_dir / "AssetBundleBuilder.cs"
        path.write_text(code, encoding='utf-8')
        return path
    
    def _generate_dependency_analyzer(self) -> Path:
        """Generate asset dependency tracking"""
        code = """#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using System.Collections.Generic;
using System.Linq;

namespace BuildAutomation.AssetBundles
{
    /// <summary>
    /// Asset dependency tracking and analysis
    /// Analyzes asset dependencies for optimal bundling
    /// </summary>
    public class DependencyAnalyzer : EditorWindow
    {
        private class AssetNode
        {
            public string path;
            public List<string> dependencies = new List<string>();
            public List<string> dependents = new List<string>();
            public long size;
        }

        private Dictionary<string, AssetNode> assetGraph = new Dictionary<string, AssetNode>();
        private Vector2 scrollPosition;
        private string selectedAsset;

        [MenuItem("Tools/Build Automation/Dependency Analyzer")]
        public static void ShowWindow()
        {
            var window = GetWindow<DependencyAnalyzer>("Dependency Analyzer");
            window.minSize = new Vector2(800, 600);
        }

        private void OnGUI()
        {
            EditorGUILayout.LabelField("Asset Dependency Analyzer", EditorStyles.boldLabel);
            EditorGUILayout.Space();

            EditorGUILayout.BeginHorizontal();
            
            if (GUILayout.Button("Analyze All Assets", GUILayout.Height(30)))
            {
                AnalyzeAllAssets();
            }
            
            if (GUILayout.Button("Find Duplicates", GUILayout.Height(30)))
            {
                FindDuplicateDependencies();
            }
            
            if (GUILayout.Button("Generate Report", GUILayout.Height(30)))
            {
                GenerateReport();
            }
            
            EditorGUILayout.EndHorizontal();
            EditorGUILayout.Space();

            scrollPosition = EditorGUILayout.BeginScrollView(scrollPosition);
            DrawAssetGraph();
            EditorGUILayout.EndScrollView();
        }

        private void AnalyzeAllAssets()
        {
            assetGraph.Clear();
            
            var allAssets = AssetDatabase.GetAllAssetPaths()
                .Where(p => p.StartsWith("Assets/"))
                .ToArray();

            EditorUtility.DisplayProgressBar("Analyzing Assets", "Building dependency graph...", 0);

            for (int i = 0; i < allAssets.Length; i++)
            {
                var asset = allAssets[i];
                EditorUtility.DisplayProgressBar("Analyzing Assets", asset, (float)i / allAssets.Length);
                
                AnalyzeAsset(asset);
            }

            EditorUtility.ClearProgressBar();
            Debug.Log($"Analyzed {assetGraph.Count} assets");
        }

        private void AnalyzeAsset(string assetPath)
        {
            if (!assetGraph.ContainsKey(assetPath))
            {
                assetGraph[assetPath] = new AssetNode { path = assetPath };
            }

            var node = assetGraph[assetPath];
            var dependencies = AssetDatabase.GetDependencies(assetPath, false);

            foreach (var dep in dependencies)
            {
                if (dep != assetPath)
                {
                    node.dependencies.Add(dep);
                    
                    if (!assetGraph.ContainsKey(dep))
                    {
                        assetGraph[dep] = new AssetNode { path = dep };
                    }
                    
                    assetGraph[dep].dependents.Add(assetPath);
                }
            }

            // Calculate size
            var obj = AssetDatabase.LoadAssetAtPath<UnityEngine.Object>(assetPath);
            if (obj != null)
            {
                node.size = UnityEngine.Profiling.Profiler.GetRuntimeMemorySizeLong(obj);
            }
        }

        private void FindDuplicateDependencies()
        {
            var duplicates = new Dictionary<string, List<string>>();

            foreach (var kvp in assetGraph)
            {
                if (kvp.Value.dependents.Count > 1)
                {
                    duplicates[kvp.Key] = kvp.Value.dependents;
                }
            }

            Debug.Log($"Found {duplicates.Count} assets with multiple dependents:");
            
            foreach (var dup in duplicates.OrderByDescending(d => d.Value.Count))
            {
                Debug.Log($"  {dup.Key} used by {dup.Value.Count} assets");
            }
        }

        private void DrawAssetGraph()
        {
            foreach (var kvp in assetGraph.Take(100))
            {
                EditorGUILayout.BeginVertical("box");
                
                EditorGUILayout.LabelField(kvp.Key, EditorStyles.boldLabel);
                EditorGUILayout.LabelField($"Dependencies: {kvp.Value.dependencies.Count}");
                EditorGUILayout.LabelField($"Dependents: {kvp.Value.dependents.Count}");
                EditorGUILayout.LabelField($"Size: {FormatBytes(kvp.Value.size)}");
                
                EditorGUILayout.EndVertical();
                EditorGUILayout.Space();
            }
        }

        private void GenerateReport()
        {
            var report = "Asset Dependency Report\\n";
            report += "========================\\n\\n";
            
            report += $"Total Assets: {assetGraph.Count}\\n";
            report += $"Total Size: {FormatBytes(assetGraph.Sum(a => a.Value.size))}\\n\\n";
            
            report += "Top Dependencies:\\n";
            var topDeps = assetGraph
                .OrderByDescending(a => a.Value.dependents.Count)
                .Take(10);
            
            foreach (var asset in topDeps)
            {
                report += $"  {asset.Key}: {asset.Value.dependents.Count} dependents\\n";
            }
            
            Debug.Log(report);
        }

        private string FormatBytes(long bytes)
        {
            string[] sizes = { "B", "KB", "MB", "GB" };
            double len = bytes;
            int order = 0;
            
            while (len >= 1024 && order < sizes.Length - 1)
            {
                order++;
                len = len / 1024;
            }

            return $"{len:0.##} {sizes[order]}";
        }
    }
}
#endif
"""
        
        path = self.output_dir / "DependencyAnalyzer.cs"
        path.write_text(code, encoding='utf-8')
        return path
    
    def _generate_bundle_optimizer(self) -> Path:
        """Generate bundle optimization system"""
        code = """#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using System.Collections.Generic;
using System.Linq;

namespace BuildAutomation.AssetBundles
{
    /// <summary>
    /// Asset bundle optimization system
    /// Optimizes bundle size and load performance
    /// </summary>
    public static class BundleOptimizer
    {
        [MenuItem("Tools/Build Automation/Optimize Asset Bundles")]
        public static void OptimizeAssetBundles()
        {
            EditorUtility.DisplayProgressBar("Optimizing", "Analyzing bundles...", 0);
            
            RemoveDuplicateDependencies();
            CompressTextures();
            OptimizeMeshes();
            RemoveUnusedAssets();
            
            EditorUtility.ClearProgressBar();
            EditorUtility.DisplayDialog("Complete", "Asset bundle optimization complete!", "OK");
        }

        private static void RemoveDuplicateDependencies()
        {
            Debug.Log("Removing duplicate dependencies...");
            
            var allBundles = AssetDatabase.GetAllAssetBundleNames();
            var sharedAssets = new Dictionary<string, List<string>>();

            foreach (var bundle in allBundles)
            {
                var assets = AssetDatabase.GetAssetPathsFromAssetBundle(bundle);
                
                foreach (var asset in assets)
                {
                    var deps = AssetDatabase.GetDependencies(asset, false);
                    
                    foreach (var dep in deps)
                    {
                        if (!sharedAssets.ContainsKey(dep))
                        {
                            sharedAssets[dep] = new List<string>();
                        }
                        
                        if (!sharedAssets[dep].Contains(bundle))
                        {
                            sharedAssets[dep].Add(bundle);
                        }
                    }
                }
            }

            // Move shared assets to common bundle
            var commonAssets = sharedAssets.Where(s => s.Value.Count > 1).ToList();
            
            if (commonAssets.Count > 0)
            {
                Debug.Log($"Found {commonAssets.Count} shared assets, moving to common bundle");
                
                foreach (var asset in commonAssets)
                {
                    var importer = AssetImporter.GetAtPath(asset.Key);
                    if (importer != null)
                    {
                        importer.assetBundleName = "common";
                    }
                }
            }
        }

        private static void CompressTextures()
        {
            Debug.Log("Compressing textures...");
            
            var textures = AssetDatabase.FindAssets("t:Texture2D")
                .Select(guid => AssetDatabase.GUIDToAssetPath(guid))
                .ToArray();

            foreach (var texPath in textures)
            {
                var importer = AssetImporter.GetAtPath(texPath) as TextureImporter;
                if (importer != null && !importer.textureCompression.Equals(TextureImporterCompression.Compressed))
                {
                    importer.textureCompression = TextureImporterCompression.Compressed;
                    importer.SaveAndReimport();
                }
            }
        }

        private static void OptimizeMeshes()
        {
            Debug.Log("Optimizing meshes...");
            
            var meshes = AssetDatabase.FindAssets("t:Mesh")
                .Select(guid => AssetDatabase.GUIDToAssetPath(guid))
                .ToArray();

            foreach (var meshPath in meshes)
            {
                var importer = AssetImporter.GetAtPath(meshPath) as ModelImporter;
                if (importer != null)
                {
                    if (!importer.optimizeMeshPolygons)
                    {
                        importer.optimizeMeshPolygons = true;
                        importer.optimizeMeshVertices = true;
                        importer.SaveAndReimport();
                    }
                }
            }
        }

        private static void RemoveUnusedAssets()
        {
            Debug.Log("Scanning for unused assets...");
            
            var allAssets = AssetDatabase.GetAllAssetPaths()
                .Where(p => p.StartsWith("Assets/"))
                .ToHashSet();

            var usedAssets = new HashSet<string>();
            
            // Get all assets in bundles
            var allBundles = AssetDatabase.GetAllAssetBundleNames();
            foreach (var bundle in allBundles)
            {
                var assets = AssetDatabase.GetAssetPathsFromAssetBundle(bundle);
                foreach (var asset in assets)
                {
                    usedAssets.Add(asset);
                    
                    // Add dependencies
                    var deps = AssetDatabase.GetDependencies(asset);
                    foreach (var dep in deps)
                    {
                        usedAssets.Add(dep);
                    }
                }
            }

            var unusedAssets = allAssets.Except(usedAssets).ToList();
            
            if (unusedAssets.Count > 0)
            {
                Debug.LogWarning($"Found {unusedAssets.Count} unused assets. Review before deleting.");
                foreach (var unused in unusedAssets.Take(20))
                {
                    Debug.Log($"  Unused: {unused}");
                }
            }
        }

        [MenuItem("Tools/Build Automation/Analyze Bundle Size")]
        public static void AnalyzeBundleSize()
        {
            var allBundles = AssetDatabase.GetAllAssetBundleNames();
            var bundleSizes = new Dictionary<string, long>();

            foreach (var bundle in allBundles)
            {
                long totalSize = 0;
                var assets = AssetDatabase.GetAssetPathsFromAssetBundle(bundle);
                
                foreach (var asset in assets)
                {
                    var obj = AssetDatabase.LoadAssetAtPath<UnityEngine.Object>(asset);
                    if (obj != null)
                    {
                        totalSize += UnityEngine.Profiling.Profiler.GetRuntimeMemorySizeLong(obj);
                    }
                }
                
                bundleSizes[bundle] = totalSize;
            }

            Debug.Log("=== Asset Bundle Sizes ===");
            foreach (var kvp in bundleSizes.OrderByDescending(b => b.Value))
            {
                Debug.Log($"{kvp.Key}: {FormatBytes(kvp.Value)}");
            }
        }

        private static string FormatBytes(long bytes)
        {
            string[] sizes = { "B", "KB", "MB", "GB" };
            double len = bytes;
            int order = 0;
            
            while (len >= 1024 && order < sizes.Length - 1)
            {
                order++;
                len = len / 1024;
            }

            return $"{len:0.##} {sizes[order]}";
        }
    }
}
#endif
"""
        
        path = self.output_dir / "BundleOptimizer.cs"
        path.write_text(code, encoding='utf-8')
        return path
