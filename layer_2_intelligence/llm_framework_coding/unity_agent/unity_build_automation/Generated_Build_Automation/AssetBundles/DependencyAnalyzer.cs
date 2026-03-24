#if UNITY_EDITOR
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
            var report = "Asset Dependency Report\n";
            report += "========================\n\n";
            
            report += $"Total Assets: {assetGraph.Count}\n";
            report += $"Total Size: {FormatBytes(assetGraph.Sum(a => a.Value.size))}\n\n";
            
            report += "Top Dependencies:\n";
            var topDeps = assetGraph
                .OrderByDescending(a => a.Value.dependents.Count)
                .Take(10);
            
            foreach (var asset in topDeps)
            {
                report += $"  {asset.Key}: {asset.Value.dependents.Count} dependents\n";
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
