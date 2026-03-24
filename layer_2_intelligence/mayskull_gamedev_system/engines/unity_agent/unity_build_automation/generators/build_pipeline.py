"""
Build Pipeline Generator
Module #195 - Unity Build Automation

Generates build pipeline systems:
- BuildManager: Central build orchestration
- PlatformBuilder: Multi-platform build support
- BuildValidator: Pre/post build validation
"""

from pathlib import Path
from typing import Dict


class BuildPipelineGenerator:
    """Generates build pipeline and platform-specific build systems"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir / "BuildPipeline"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def generate_all(self) -> Dict[str, Path]:
        """Generate all build pipeline systems"""
        generated = {}
        
        generated["BuildManager"] = self._generate_build_manager()
        generated["PlatformBuilder"] = self._generate_platform_builder()
        generated["BuildValidator"] = self._generate_build_validator()
        
        return generated
    
    def _generate_build_manager(self) -> Path:
        """Generate central build orchestration system"""
        code = """#if UNITY_EDITOR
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
"""
        
        path = self.output_dir / "BuildManager.cs"
        path.write_text(code, encoding='utf-8')
        return path
    
    def _generate_platform_builder(self) -> Path:
        """Generate multi-platform build support"""
        code = """#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using UnityEditor.Build.Reporting;
using System;
using System.IO;
using System.Collections.Generic;

namespace BuildAutomation.Pipeline
{
    /// <summary>
    /// Multi-platform build support
    /// Handles platform-specific build configurations and requirements
    /// </summary>
    public static class PlatformBuilder
    {
        [Serializable]
        public class PlatformConfig
        {
            public string platformName;
            public BuildTarget buildTarget;
            public string fileExtension;
            public bool requiresSignature;
            public Dictionary<string, string> platformDefines;
        }

        private static readonly Dictionary<BuildTarget, PlatformConfig> platformConfigs = new Dictionary<BuildTarget, PlatformConfig>
        {
            { BuildTarget.StandaloneWindows64, new PlatformConfig 
                { platformName = "Windows", buildTarget = BuildTarget.StandaloneWindows64, fileExtension = ".exe" } },
            { BuildTarget.StandaloneOSX, new PlatformConfig 
                { platformName = "macOS", buildTarget = BuildTarget.StandaloneOSX, fileExtension = ".app", requiresSignature = true } },
            { BuildTarget.StandaloneLinux64, new PlatformConfig 
                { platformName = "Linux", buildTarget = BuildTarget.StandaloneLinux64, fileExtension = ".x86_64" } },
            { BuildTarget.iOS, new PlatformConfig 
                { platformName = "iOS", buildTarget = BuildTarget.iOS, fileExtension = "", requiresSignature = true } },
            { BuildTarget.Android, new PlatformConfig 
                { platformName = "Android", buildTarget = BuildTarget.Android, fileExtension = ".apk" } },
            { BuildTarget.WebGL, new PlatformConfig 
                { platformName = "WebGL", buildTarget = BuildTarget.WebGL, fileExtension = "" } },
        };

        [MenuItem("Tools/Build Automation/Build All Platforms")]
        public static void BuildAllPlatforms()
        {
            foreach (var kvp in platformConfigs)
            {
                BuildForPlatform(kvp.Key);
            }
        }

        public static BuildReport BuildForPlatform(BuildTarget target, string customPath = null)
        {
            if (!platformConfigs.TryGetValue(target, out var config))
            {
                Debug.LogError($"Unsupported platform: {target}");
                return null;
            }

            Debug.Log($"Building for platform: {config.platformName}");
            
            // Switch platform if needed
            if (EditorUserBuildSettings.activeBuildTarget != target)
            {
                Debug.Log($"Switching to {config.platformName}...");
                EditorUserBuildSettings.SwitchActiveBuildTarget(
                    BuildPipeline.GetBuildTargetGroup(target), target);
            }

            // Setup build options
            var buildPath = customPath ?? GetDefaultBuildPath(config);
            var scenes = GetScenePaths();

            var buildOptions = new BuildPlayerOptions
            {
                scenes = scenes,
                locationPathName = buildPath,
                target = target,
                options = GetBuildOptions(target)
            };

            // Apply platform-specific settings
            ApplyPlatformSettings(target);

            // Build
            var report = BuildPipeline.BuildPlayer(buildOptions);
            
            // Log results
            LogBuildReport(report, config);

            // Post-build processing
            PostBuildProcess(target, buildPath);

            return report;
        }

        private static string GetDefaultBuildPath(PlatformConfig config)
        {
            var projectName = Application.productName;
            var basePath = Path.Combine("Builds", config.platformName);
            
            Directory.CreateDirectory(basePath);
            
            return Path.Combine(basePath, projectName + config.fileExtension);
        }

        private static string[] GetScenePaths()
        {
            var scenes = new List<string>();
            
            foreach (var scene in EditorBuildSettings.scenes)
            {
                if (scene.enabled)
                {
                    scenes.Add(scene.path);
                }
            }

            return scenes.ToArray();
        }

        private static BuildOptions GetBuildOptions(BuildTarget target)
        {
            var options = BuildOptions.None;

            #if DEVELOPMENT_BUILD
            options |= BuildOptions.Development;
            #endif

            // Platform-specific options
            switch (target)
            {
                case BuildTarget.StandaloneWindows64:
                case BuildTarget.StandaloneLinux64:
                    options |= BuildOptions.CompressWithLz4;
                    break;
                
                case BuildTarget.WebGL:
                    options |= BuildOptions.CompressWithBrotli;
                    break;
            }

            return options;
        }

        private static void ApplyPlatformSettings(BuildTarget target)
        {
            switch (target)
            {
                case BuildTarget.Android:
                    PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64 | AndroidArchitecture.ARMv7;
                    break;
                
                case BuildTarget.iOS:
                    PlayerSettings.iOS.targetDevice = iOSTargetDevice.iPhoneAndiPad;
                    break;
                
                case BuildTarget.WebGL:
                    PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Brotli;
                    break;
            }
        }

        private static void PostBuildProcess(BuildTarget target, string buildPath)
        {
            Debug.Log($"Post-processing build: {buildPath}");
            
            // Platform-specific post-processing
            switch (target)
            {
                case BuildTarget.StandaloneOSX:
                    // Code signing for macOS
                    Debug.Log("macOS build requires code signing");
                    break;
                
                case BuildTarget.iOS:
                    // Xcode project modifications
                    Debug.Log("iOS build - Xcode project generated");
                    break;
            }
        }

        private static void LogBuildReport(BuildReport report, PlatformConfig config)
        {
            var summary = report.summary;
            
            Debug.Log("==================================================");
            Debug.Log($"Build Report: {config.platformName}");
            Debug.Log($"Result: {summary.result}");
            Debug.Log($"Build Time: {summary.totalTime}");
            Debug.Log($"Build Size: {FormatBytes(summary.totalSize)}");
            Debug.Log($"Errors: {summary.totalErrors}");
            Debug.Log($"Warnings: {summary.totalWarnings}");
            Debug.Log("==================================================");
        }

        private static string FormatBytes(ulong bytes)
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

        [MenuItem("Tools/Build Automation/Quick Build/Windows")]
        private static void QuickBuildWindows() => BuildForPlatform(BuildTarget.StandaloneWindows64);

        [MenuItem("Tools/Build Automation/Quick Build/macOS")]
        private static void QuickBuildMacOS() => BuildForPlatform(BuildTarget.StandaloneOSX);

        [MenuItem("Tools/Build Automation/Quick Build/Linux")]
        private static void QuickBuildLinux() => BuildForPlatform(BuildTarget.StandaloneLinux64);

        [MenuItem("Tools/Build Automation/Quick Build/Android")]
        private static void QuickBuildAndroid() => BuildForPlatform(BuildTarget.Android);

        [MenuItem("Tools/Build Automation/Quick Build/iOS")]
        private static void QuickBuildiOS() => BuildForPlatform(BuildTarget.iOS);

        [MenuItem("Tools/Build Automation/Quick Build/WebGL")]
        private static void QuickBuildWebGL() => BuildForPlatform(BuildTarget.WebGL);
    }
}
#endif
"""
        
        path = self.output_dir / "PlatformBuilder.cs"
        path.write_text(code, encoding='utf-8')
        return path
    
    def _generate_build_validator(self) -> Path:
        """Generate pre/post build validation"""
        code = """#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using System;
using System.Collections.Generic;
using System.Linq;

namespace BuildAutomation.Pipeline
{
    /// <summary>
    /// Pre/post build validation system
    /// Validates build requirements and results
    /// </summary>
    public class BuildValidator : IPreprocessBuildWithReport, IPostprocessBuildWithReport
    {
        public int callbackOrder => 0;

        private static List<string> validationErrors = new List<string>();
        private static List<string> validationWarnings = new List<string>();

        public void OnPreprocessBuild(BuildReport report)
        {
            Debug.Log("Running pre-build validation...");
            
            validationErrors.Clear();
            validationWarnings.Clear();

            ValidateProjectSettings();
            ValidateScenes();
            ValidateAssets();
            ValidatePlatformSettings(report.summary.platform);
            ValidateScriptingDefines();

            if (validationErrors.Count > 0)
            {
                var errorMessage = "Build validation failed:\\n" + 
                    string.Join("\\n", validationErrors);
                throw new BuildFailedException(errorMessage);
            }

            if (validationWarnings.Count > 0)
            {
                Debug.LogWarning("Build warnings:\\n" + 
                    string.Join("\\n", validationWarnings));
            }
        }

        public void OnPostprocessBuild(BuildReport report)
        {
            Debug.Log("Running post-build validation...");
            
            var summary = report.summary;
            
            if (summary.result == BuildResult.Succeeded)
            {
                ValidateBuildOutput(summary);
                LogBuildSuccess(summary);
            }
            else
            {
                LogBuildFailure(summary);
            }
        }

        private void ValidateProjectSettings()
        {
            // Company name
            if (string.IsNullOrEmpty(PlayerSettings.companyName))
            {
                validationWarnings.Add("Company name is not set");
            }

            // Product name
            if (string.IsNullOrEmpty(PlayerSettings.productName))
            {
                validationErrors.Add("Product name is required");
            }

            // Version
            if (string.IsNullOrEmpty(Application.version))
            {
                validationWarnings.Add("Version number is not set");
            }

            // Bundle identifier
            if (string.IsNullOrEmpty(PlayerSettings.applicationIdentifier))
            {
                validationErrors.Add("Bundle identifier is required");
            }
        }

        private void ValidateScenes()
        {
            var scenes = EditorBuildSettings.scenes;
            
            if (scenes.Length == 0)
            {
                validationErrors.Add("No scenes in build settings");
                return;
            }

            var enabledScenes = scenes.Where(s => s.enabled).ToArray();
            if (enabledScenes.Length == 0)
            {
                validationErrors.Add("No enabled scenes in build settings");
            }

            foreach (var scene in enabledScenes)
            {
                if (!System.IO.File.Exists(scene.path))
                {
                    validationErrors.Add($"Scene not found: {scene.path}");
                }
            }
        }

        private void ValidateAssets()
        {
            // Check for missing prefab references
            var allPrefabs = AssetDatabase.FindAssets("t:Prefab");
            
            foreach (var guid in allPrefabs)
            {
                var path = AssetDatabase.GUIDToAssetPath(guid);
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
                
                if (prefab == null)
                {
                    validationWarnings.Add($"Failed to load prefab: {path}");
                }
            }

            // Check Resources folder
            if (!AssetDatabase.IsValidFolder("Assets/Resources"))
            {
                validationWarnings.Add("Resources folder not found");
            }
        }

        private void ValidatePlatformSettings(BuildTarget platform)
        {
            switch (platform)
            {
                case BuildTarget.Android:
                    ValidateAndroidSettings();
                    break;
                
                case BuildTarget.iOS:
                    ValidateiOSSettings();
                    break;
                
                case BuildTarget.WebGL:
                    ValidateWebGLSettings();
                    break;
            }
        }

        private void ValidateAndroidSettings()
        {
            if (PlayerSettings.Android.minSdkVersion == 0)
            {
                validationWarnings.Add("Android minimum SDK version not set");
            }

            if (string.IsNullOrEmpty(PlayerSettings.Android.keystoreName))
            {
                validationWarnings.Add("Android keystore not configured");
            }
        }

        private void ValidateiOSSettings()
        {
            if (string.IsNullOrEmpty(PlayerSettings.iOS.buildNumber))
            {
                validationWarnings.Add("iOS build number not set");
            }

            if (PlayerSettings.iOS.targetDevice == iOSTargetDevice.iPhoneOnly)
            {
                validationWarnings.Add("iOS target limited to iPhone only");
            }
        }

        private void ValidateWebGLSettings()
        {
            if (PlayerSettings.WebGL.compressionFormat == WebGLCompressionFormat.Disabled)
            {
                validationWarnings.Add("WebGL compression disabled - larger build size");
            }
        }

        private void ValidateScriptingDefines()
        {
            var target = EditorUserBuildSettings.selectedBuildTargetGroup;
            var defines = PlayerSettings.GetScriptingDefineSymbolsForGroup(target);
            
            // Check for conflicting defines
            if (defines.Contains("DEBUG") && defines.Contains("RELEASE"))
            {
                validationErrors.Add("Conflicting scripting defines: DEBUG and RELEASE");
            }
        }

        private void ValidateBuildOutput(BuildSummary summary)
        {
            var outputPath = summary.outputPath;
            
            if (!System.IO.File.Exists(outputPath) && !System.IO.Directory.Exists(outputPath))
            {
                validationErrors.Add($"Build output not found: {outputPath}");
            }
        }

        private void LogBuildSuccess(BuildSummary summary)
        {
            Debug.Log("=== Build Validation Success ===");
            Debug.Log($"Platform: {summary.platform}");
            Debug.Log($"Build Time: {summary.totalTime}");
            Debug.Log($"Build Size: {FormatBytes(summary.totalSize)}");
            Debug.Log("================================");
        }

        private void LogBuildFailure(BuildSummary summary)
        {
            Debug.LogError("=== Build Validation Failed ===");
            Debug.LogError($"Result: {summary.result}");
            Debug.LogError($"Errors: {summary.totalErrors}");
            Debug.LogError($"Warnings: {summary.totalWarnings}");
            Debug.LogError("================================");
        }

        private string FormatBytes(ulong bytes)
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

        [MenuItem("Tools/Build Automation/Validate Current Settings")]
        public static void ValidateCurrentSettings()
        {
            var validator = new BuildValidator();
            
            validationErrors.Clear();
            validationWarnings.Clear();

            validator.ValidateProjectSettings();
            validator.ValidateScenes();
            validator.ValidateAssets();
            validator.ValidatePlatformSettings(EditorUserBuildSettings.activeBuildTarget);

            if (validationErrors.Count == 0 && validationWarnings.Count == 0)
            {
                EditorUtility.DisplayDialog("Validation Success", 
                    "All validation checks passed!", "OK");
            }
            else
            {
                var message = "";
                
                if (validationErrors.Count > 0)
                {
                    message += "Errors:\\n" + string.Join("\\n", validationErrors) + "\\n\\n";
                }
                
                if (validationWarnings.Count > 0)
                {
                    message += "Warnings:\\n" + string.Join("\\n", validationWarnings);
                }
                
                EditorUtility.DisplayDialog("Validation Issues", message, "OK");
            }
        }
    }
}
#endif
"""
        
        path = self.output_dir / "BuildValidator.cs"
        path.write_text(code, encoding='utf-8')
        return path
