#if UNITY_EDITOR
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
