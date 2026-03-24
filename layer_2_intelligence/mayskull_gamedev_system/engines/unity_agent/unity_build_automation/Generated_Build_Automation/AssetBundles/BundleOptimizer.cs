#if UNITY_EDITOR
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
