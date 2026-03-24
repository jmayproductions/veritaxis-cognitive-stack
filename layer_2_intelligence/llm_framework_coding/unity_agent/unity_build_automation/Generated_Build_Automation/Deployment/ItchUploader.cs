#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using System.Diagnostics;
using System.IO;

namespace BuildAutomation.Deployment
{
    /// <summary>
    /// Itch.io platform deployment system
    /// Handles Itch.io build uploads using Butler
    /// </summary>
    public class ItchUploader : EditorWindow
    {
        private string buildPath = "";
        private string itchUser = "";
        private string itchGame = "";
        private string channel = "windows";
        private string version = "1.0.0";

        [MenuItem("Tools/Build Automation/Deploy/Itch Uploader")]
        public static void ShowWindow()
        {
            var window = GetWindow<ItchUploader>("Itch.io Uploader");
            window.minSize = new Vector2(500, 350);
        }

        private void OnGUI()
        {
            EditorGUILayout.LabelField("Itch.io Uploader", EditorStyles.boldLabel);
            EditorGUILayout.HelpBox("Upload your build to Itch.io using Butler", MessageType.Info);
            EditorGUILayout.Space();

            EditorGUILayout.BeginVertical("box");
            
            EditorGUILayout.LabelField("Itch.io Settings", EditorStyles.boldLabel);
            
            itchUser = EditorGUILayout.TextField("Itch Username", itchUser);
            itchGame = EditorGUILayout.TextField("Game Name", itchGame);
            channel = EditorGUILayout.TextField("Channel", channel);
            version = EditorGUILayout.TextField("Version", version);
            
            EditorGUILayout.EndVertical();
            EditorGUILayout.Space();

            EditorGUILayout.BeginVertical("box");
            
            EditorGUILayout.LabelField("Build Path", EditorStyles.boldLabel);
            
            EditorGUILayout.BeginHorizontal();
            buildPath = EditorGUILayout.TextField("Build Folder", buildPath);
            if (GUILayout.Button("Browse", GUILayout.Width(70)))
            {
                buildPath = EditorUtility.OpenFolderPanel("Select Build Folder", "", "");
            }
            EditorGUILayout.EndHorizontal();
            
            EditorGUILayout.EndVertical();
            EditorGUILayout.Space();

            EditorGUILayout.BeginHorizontal();
            
            if (GUILayout.Button("Check Butler Status", GUILayout.Height(30)))
            {
                CheckButlerStatus();
            }
            
            if (GUILayout.Button("Upload to Itch.io", GUILayout.Height(30)))
            {
                UploadToItch();
            }
            
            EditorGUILayout.EndHorizontal();
        }

        private void CheckButlerStatus()
        {
            var process = new Process
            {
                StartInfo = new ProcessStartInfo
                {
                    FileName = GetButlerPath(),
                    Arguments = "version",
                    UseShellExecute = false,
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    CreateNoWindow = true
                }
            };

            try
            {
                process.Start();
                var output = process.StandardOutput.ReadToEnd();
                process.WaitForExit();

                UnityEngine.Debug.Log($"Butler version: {output}");
                EditorUtility.DisplayDialog("Butler Status", $"Butler is installed:\n{output}", "OK");
            }
            catch (System.Exception e)
            {
                UnityEngine.Debug.LogError($"Butler not found: {e.Message}");
                EditorUtility.DisplayDialog("Error", 
                    "Butler not found! Install from: https://itch.io/docs/butler/", "OK");
            }
        }

        private void UploadToItch()
        {
            if (!Directory.Exists(buildPath))
            {
                EditorUtility.DisplayDialog("Error", "Build folder not found!", "OK");
                return;
            }

            if (string.IsNullOrEmpty(itchUser) || string.IsNullOrEmpty(itchGame))
            {
                EditorUtility.DisplayDialog("Error", "Please fill in all Itch.io settings!", "OK");
                return;
            }

            UnityEngine.Debug.Log($"Uploading to Itch.io: {itchUser}/{itchGame}");

            var target = $"{itchUser}/{itchGame}:{channel}";
            
            var process = new Process
            {
                StartInfo = new ProcessStartInfo
                {
                    FileName = GetButlerPath(),
                    Arguments = $"push \"{buildPath}\" {target} --userversion {version}",
                    UseShellExecute = false,
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    CreateNoWindow = false
                }
            };

            process.OutputDataReceived += (sender, args) => 
            {
                if (!string.IsNullOrEmpty(args.Data))
                {
                    UnityEngine.Debug.Log(args.Data);
                }
            };

            process.Start();
            process.BeginOutputReadLine();
            process.WaitForExit();

            if (process.ExitCode == 0)
            {
                UnityEngine.Debug.Log("Upload successful!");
                EditorUtility.DisplayDialog("Success", 
                    $"Build uploaded to Itch.io successfully!\n\nhttps://{itchUser}.itch.io/{itchGame}", "OK");
            }
            else
            {
                UnityEngine.Debug.LogError("Upload failed!");
                EditorUtility.DisplayDialog("Error", "Upload failed! Check console for details.", "OK");
            }
        }

        private string GetButlerPath()
        {
            #if UNITY_EDITOR_WIN
            return "butler.exe";
            #else
            return "butler";
            #endif
        }

        [MenuItem("Tools/Build Automation/Deploy/Install Butler")]
        public static void OpenButlerDownloadPage()
        {
            Application.OpenURL("https://itch.io/docs/butler/installing.html");
        }
    }
}
#endif
