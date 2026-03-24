#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using System.Diagnostics;
using System.IO;

namespace BuildAutomation.Deployment
{
    /// <summary>
    /// iOS App Store deployment system
    /// Handles App Store Connect uploads and validation
    /// </summary>
    public class AppStoreUploader : EditorWindow
    {
        private string ipaPath = "";
        private string apiKey = "";
        private string apiIssuer = "";
        private string bundleId = "";

        [MenuItem("Tools/Build Automation/Deploy/App Store Uploader")]
        public static void ShowWindow()
        {
            var window = GetWindow<AppStoreUploader>("App Store Uploader");
            window.minSize = new Vector2(500, 300);
        }

        private void OnGUI()
        {
            EditorGUILayout.LabelField("App Store Uploader", EditorStyles.boldLabel);
            EditorGUILayout.HelpBox("Upload your iOS builds to App Store Connect", MessageType.Info);
            EditorGUILayout.Space();

            EditorGUILayout.BeginVertical("box");
            
            EditorGUILayout.LabelField("Build Settings", EditorStyles.boldLabel);
            
            EditorGUILayout.BeginHorizontal();
            ipaPath = EditorGUILayout.TextField("IPA Path", ipaPath);
            if (GUILayout.Button("Browse", GUILayout.Width(70)))
            {
                ipaPath = EditorUtility.OpenFilePanel("Select IPA", "", "ipa");
            }
            EditorGUILayout.EndHorizontal();
            
            bundleId = EditorGUILayout.TextField("Bundle ID", bundleId);
            
            EditorGUILayout.EndVertical();
            EditorGUILayout.Space();

            EditorGUILayout.BeginVertical("box");
            
            EditorGUILayout.LabelField("App Store Connect API", EditorStyles.boldLabel);
            apiKey = EditorGUILayout.TextField("API Key", apiKey);
            apiIssuer = EditorGUILayout.TextField("API Issuer", apiIssuer);
            
            EditorGUILayout.EndVertical();
            EditorGUILayout.Space();

            EditorGUILayout.BeginHorizontal();
            
            if (GUILayout.Button("Validate Build", GUILayout.Height(30)))
            {
                ValidateBuild();
            }
            
            if (GUILayout.Button("Upload to TestFlight", GUILayout.Height(30)))
            {
                UploadToTestFlight();
            }
            
            EditorGUILayout.EndHorizontal();
        }

        private void ValidateBuild()
        {
            if (!File.Exists(ipaPath))
            {
                EditorUtility.DisplayDialog("Error", "IPA file not found!", "OK");
                return;
            }

            UnityEngine.Debug.Log("Validating iOS build...");
            
            var process = new Process
            {
                StartInfo = new ProcessStartInfo
                {
                    FileName = "xcrun",
                    Arguments = $"altool --validate-app -f \"{ipaPath}\" -t ios --apiKey {apiKey} --apiIssuer {apiIssuer}",
                    UseShellExecute = false,
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    CreateNoWindow = true
                }
            };

            process.Start();
            var output = process.StandardOutput.ReadToEnd();
            var error = process.StandardError.ReadToEnd();
            process.WaitForExit();

            if (process.ExitCode == 0)
            {
                UnityEngine.Debug.Log("Build validation successful!");
                EditorUtility.DisplayDialog("Success", "Build validated successfully!", "OK");
            }
            else
            {
                UnityEngine.Debug.LogError($"Validation failed: {error}");
                EditorUtility.DisplayDialog("Error", $"Validation failed:\n{error}", "OK");
            }
        }

        private void UploadToTestFlight()
        {
            if (!File.Exists(ipaPath))
            {
                EditorUtility.DisplayDialog("Error", "IPA file not found!", "OK");
                return;
            }

            UnityEngine.Debug.Log("Uploading to TestFlight...");
            
            var process = new Process
            {
                StartInfo = new ProcessStartInfo
                {
                    FileName = "xcrun",
                    Arguments = $"altool --upload-app -f \"{ipaPath}\" -t ios --apiKey {apiKey} --apiIssuer {apiIssuer}",
                    UseShellExecute = false,
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    CreateNoWindow = true
                }
            };

            process.Start();
            var output = process.StandardOutput.ReadToEnd();
            var error = process.StandardError.ReadToEnd();
            process.WaitForExit();

            if (process.ExitCode == 0)
            {
                UnityEngine.Debug.Log("Upload successful!");
                EditorUtility.DisplayDialog("Success", "Build uploaded to TestFlight successfully!", "OK");
            }
            else
            {
                UnityEngine.Debug.LogError($"Upload failed: {error}");
                EditorUtility.DisplayDialog("Error", $"Upload failed:\n{error}", "OK");
            }
        }
    }
}
#endif
