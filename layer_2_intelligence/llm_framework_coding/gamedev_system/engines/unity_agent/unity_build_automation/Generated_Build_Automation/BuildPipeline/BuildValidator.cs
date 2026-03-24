#if UNITY_EDITOR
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
                var errorMessage = "Build validation failed:\n" + 
                    string.Join("\n", validationErrors);
                throw new BuildFailedException(errorMessage);
            }

            if (validationWarnings.Count > 0)
            {
                Debug.LogWarning("Build warnings:\n" + 
                    string.Join("\n", validationWarnings));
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
                    message += "Errors:\n" + string.Join("\n", validationErrors) + "\n\n";
                }
                
                if (validationWarnings.Count > 0)
                {
                    message += "Warnings:\n" + string.Join("\n", validationWarnings);
                }
                
                EditorUtility.DisplayDialog("Validation Issues", message, "OK");
            }
        }
    }
}
#endif
