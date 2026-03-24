#if UNITY_EDITOR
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
