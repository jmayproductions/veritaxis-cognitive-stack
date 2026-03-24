#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using UnityEditor.Build.Reporting;
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;

namespace BuildAutomation.Pipeline
{
    /// <summary>
    /// Central build orchestration system
    /// Manages build configurations, targets, and workflows
    /// </summary>
    public class BuildManager : EditorWindow
    {
        [Serializable]
        public class BuildConfiguration
        {
            public string name;
            public BuildTarget target;
            public BuildOptions options;
            public string outputPath;
            public string[] scenes;
            public bool enabled = true;
            public Dictionary<string, string> defines = new Dictionary<string, string>();
        }

        private List<BuildConfiguration> buildConfigs = new List<BuildConfiguration>();
        private Vector2 scrollPosition;
        private int selectedConfigIndex = -1;

        [MenuItem("Tools/Build Automation/Build Manager")]
        public static void ShowWindow()
        {
            var window = GetWindow<BuildManager>("Build Manager");
            window.minSize = new Vector2(800, 600);
        }

        private void OnEnable()
        {
            LoadConfigurations();
        }

        private void OnGUI()
        {
            EditorGUILayout.LabelField("Build Manager", EditorStyles.boldLabel);
            EditorGUILayout.Space();

            DrawToolbar();
            EditorGUILayout.Space();
            
            scrollPosition = EditorGUILayout.BeginScrollView(scrollPosition);
            DrawConfigurations();
            EditorGUILayout.EndScrollView();

            EditorGUILayout.Space();
            DrawActions();
        }

        private void DrawToolbar()
        {
            EditorGUILayout.BeginHorizontal(EditorStyles.toolbar);
            
            if (GUILayout.Button("New Configuration", EditorStyles.toolbarButton))
            {
                CreateNewConfiguration();
            }
            
            if (GUILayout.Button("Load", EditorStyles.toolbarButton))
            {
                LoadConfigurations();
            }
            
            if (GUILayout.Button("Save", EditorStyles.toolbarButton))
            {
                SaveConfigurations();
            }
            
            GUILayout.FlexibleSpace();
            EditorGUILayout.EndHorizontal();
        }

        private void DrawConfigurations()
        {
            for (int i = 0; i < buildConfigs.Count; i++)
            {
                var config = buildConfigs[i];
                
                EditorGUILayout.BeginVertical("box");
                EditorGUILayout.BeginHorizontal();
                
                config.enabled = EditorGUILayout.Toggle(config.enabled, GUILayout.Width(20));
                config.name = EditorGUILayout.TextField("Name", config.name);
                
                if (GUILayout.Button("×", GUILayout.Width(25)))
                {
                    buildConfigs.RemoveAt(i);
                    i--;
                    EditorGUILayout.EndHorizontal();
                    EditorGUILayout.EndVertical();
                    continue;
                }
                
                EditorGUILayout.EndHorizontal();
                
                config.target = (BuildTarget)EditorGUILayout.EnumPopup("Target Platform", config.target);
                config.options = (BuildOptions)EditorGUILayout.EnumFlagsField("Build Options", config.options);
                config.outputPath = EditorGUILayout.TextField("Output Path", config.outputPath);
                
                EditorGUILayout.EndVertical();
                EditorGUILayout.Space();
            }
        }

        private void DrawActions()
        {
            EditorGUILayout.BeginHorizontal();
            
            if (GUILayout.Button("Build All Enabled", GUILayout.Height(30)))
            {
                BuildAllEnabled();
            }
            
            if (GUILayout.Button("Build Selected", GUILayout.Height(30)))
            {
                BuildSelected();
            }
            
            if (GUILayout.Button("Validate All", GUILayout.Height(30)))
            {
                ValidateAll();
            }
            
            EditorGUILayout.EndHorizontal();
        }

        private void CreateNewConfiguration()
        {
            buildConfigs.Add(new BuildConfiguration
            {
                name = $"Build Config {buildConfigs.Count + 1}",
                target = EditorUserBuildSettings.activeBuildTarget,
                outputPath = $"Builds/{EditorUserBuildSettings.activeBuildTarget}",
                scenes = EditorBuildSettings.scenes.Select(s => s.path).ToArray()
            });
        }

        private void BuildAllEnabled()
        {
            var enabledConfigs = buildConfigs.Where(c => c.enabled).ToList();
            
            if (enabledConfigs.Count == 0)
            {
                EditorUtility.DisplayDialog("No Builds", "No enabled build configurations found.", "OK");
                return;
            }

            foreach (var config in enabledConfigs)
            {
                BuildConfiguration(config);
            }
            
            EditorUtility.DisplayDialog("Build Complete", 
                $"Built {enabledConfigs.Count} configuration(s) successfully.", "OK");
        }

        private void BuildSelected()
        {
            if (selectedConfigIndex < 0 || selectedConfigIndex >= buildConfigs.Count)
            {
                EditorUtility.DisplayDialog("No Selection", "Please select a build configuration.", "OK");
                return;
            }

            BuildConfiguration(buildConfigs[selectedConfigIndex]);
        }

        private void BuildConfiguration(BuildConfiguration config)
        {
            Debug.Log($"Building: {config.name} for {config.target}");
            
            var buildPlayerOptions = new BuildPlayerOptions
            {
                scenes = config.scenes,
                locationPathName = config.outputPath,
                target = config.target,
                options = config.options
            };

            var report = BuildPipeline.BuildPlayer(buildPlayerOptions);
            
            if (report.summary.result == BuildResult.Succeeded)
            {
                Debug.Log($"Build succeeded: {config.name}");
            }
            else
            {
                Debug.LogError($"Build failed: {config.name}");
            }
        }

        private void ValidateAll()
        {
            foreach (var config in buildConfigs)
            {
                Debug.Log($"Validating: {config.name}");
                // Add validation logic
            }
        }

        private void LoadConfigurations()
        {
            var path = "Assets/BuildConfigurations.json";
            if (File.Exists(path))
            {
                var json = File.ReadAllText(path);
                buildConfigs = JsonUtility.FromJson<BuildConfigurationList>(json).configs;
            }
        }

        private void SaveConfigurations()
        {
            var path = "Assets/BuildConfigurations.json";
            var list = new BuildConfigurationList { configs = buildConfigs };
            var json = JsonUtility.ToJson(list, true);
            File.WriteAllText(path, json);
            AssetDatabase.Refresh();
        }

        [Serializable]
        private class BuildConfigurationList
        {
            public List<BuildConfiguration> configs;
        }
    }
}
#endif
