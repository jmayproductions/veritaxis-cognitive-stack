#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using System.Diagnostics;
using System.IO;
using System.Text;

namespace BuildAutomation.Deployment
{
    /// <summary>
    /// Steam platform deployment system
    /// Handles Steamworks build uploads and configuration
    /// </summary>
    public class SteamUploader : EditorWindow
    {
        private string buildPath = "";
        private string contentRoot = "";
        private string depotId = "";
        private string appId = "";
        private string username = "";
        private string branch = "default";

        [MenuItem("Tools/Build Automation/Deploy/Steam Uploader")]
        public static void ShowWindow()
        {
            var window = GetWindow<SteamUploader>("Steam Uploader");
            window.minSize = new Vector2(500, 400);
        }

        private void OnGUI()
        {
            EditorGUILayout.LabelField("Steam Uploader", EditorStyles.boldLabel);
            EditorGUILayout.HelpBox("Upload your build to Steam using SteamCmd", MessageType.Info);
            EditorGUILayout.Space();

            EditorGUILayout.BeginVertical("box");
            
            EditorGUILayout.LabelField("Steam Settings", EditorStyles.boldLabel);
            
            appId = EditorGUILayout.TextField("App ID", appId);
            depotId = EditorGUILayout.TextField("Depot ID", depotId);
            branch = EditorGUILayout.TextField("Branch", branch);
            username = EditorGUILayout.TextField("Steam Username", username);
            
            EditorGUILayout.EndVertical();
            EditorGUILayout.Space();

            EditorGUILayout.BeginVertical("box");
            
            EditorGUILayout.LabelField("Build Paths", EditorStyles.boldLabel);
            
            EditorGUILayout.BeginHorizontal();
            buildPath = EditorGUILayout.TextField("Build Path", buildPath);
            if (GUILayout.Button("Browse", GUILayout.Width(70)))
            {
                buildPath = EditorUtility.OpenFolderPanel("Select Build Folder", "", "");
            }
            EditorGUILayout.EndHorizontal();
            
            EditorGUILayout.BeginHorizontal();
            contentRoot = EditorGUILayout.TextField("Content Root", contentRoot);
            if (GUILayout.Button("Browse", GUILayout.Width(70)))
            {
                contentRoot = EditorUtility.OpenFolderPanel("Select Content Root", "", "");
            }
            EditorGUILayout.EndHorizontal();
            
            EditorGUILayout.EndVertical();
            EditorGUILayout.Space();

            EditorGUILayout.BeginHorizontal();
            
            if (GUILayout.Button("Generate VDF Scripts", GUILayout.Height(30)))
            {
                GenerateVDFScripts();
            }
            
            if (GUILayout.Button("Upload to Steam", GUILayout.Height(30)))
            {
                UploadToSteam();
            }
            
            EditorGUILayout.EndHorizontal();
        }

        private void GenerateVDFScripts()
        {
            var appBuildVDF = GenerateAppBuildVDF();
            var depotBuildVDF = GenerateDepotBuildVDF();

            var scriptsPath = Path.Combine(Application.dataPath, "..", "SteamScripts");
            Directory.CreateDirectory(scriptsPath);

            File.WriteAllText(Path.Combine(scriptsPath, "app_build.vdf"), appBuildVDF);
            File.WriteAllText(Path.Combine(scriptsPath, $"depot_build_{depotId}.vdf"), depotBuildVDF);

            UnityEngine.Debug.Log($"VDF scripts generated at: {scriptsPath}");
            EditorUtility.DisplayDialog("Success", "VDF scripts generated successfully!", "OK");
        }

        private string GenerateAppBuildVDF()
        {
            var sb = new StringBuilder();
            
            sb.AppendLine("\"appbuild\"");
            sb.AppendLine("{");
            sb.AppendLine($"  \"appid\" \"{appId}\"");
            sb.AppendLine($"  \"desc\" \"Build from Unity\"");
            sb.AppendLine($"  \"buildoutput\" \"./output\"");
            sb.AppendLine($"  \"contentroot\" \"{contentRoot}\"");
            sb.AppendLine($"  \"setlive\" \"{branch}\"");
            sb.AppendLine("  \"preview\" \"0\"");
            sb.AppendLine("  \"local\" \"\"");
            sb.AppendLine("");
            sb.AppendLine("  \"depots\"");
            sb.AppendLine("  {");
            sb.AppendLine($"    \"{depotId}\" \"depot_build_{depotId}.vdf\"");
            sb.AppendLine("  }");
            sb.AppendLine("}");
            
            return sb.ToString();
        }

        private string GenerateDepotBuildVDF()
        {
            var sb = new StringBuilder();
            
            sb.AppendLine("\"DepotBuildConfig\"");
            sb.AppendLine("{");
            sb.AppendLine($"  \"DepotID\" \"{depotId}\"");
            sb.AppendLine("  \"ContentRoot\" \"..\\\\build\\\\\"");
            sb.AppendLine("");
            sb.AppendLine("  \"FileMapping\"");
            sb.AppendLine("  {");
            sb.AppendLine("    \"LocalPath\" \"*\"");
            sb.AppendLine("    \"DepotPath\" \".\"");
            sb.AppendLine("    \"recursive\" \"1\"");
            sb.AppendLine("  }");
            sb.AppendLine("");
            sb.AppendLine("  \"FileExclusion\" \"*.pdb\"");
            sb.AppendLine("}");
            
            return sb.ToString();
        }

        private void UploadToSteam()
        {
            var scriptsPath = Path.Combine(Application.dataPath, "..", "SteamScripts");
            var appBuildVDF = Path.Combine(scriptsPath, "app_build.vdf");

            if (!File.Exists(appBuildVDF))
            {
                EditorUtility.DisplayDialog("Error", "VDF scripts not found! Generate them first.", "OK");
                return;
            }

            UnityEngine.Debug.Log("Uploading to Steam...");

            var steamCmdPath = GetSteamCmdPath();
            
            var process = new Process
            {
                StartInfo = new ProcessStartInfo
                {
                    FileName = steamCmdPath,
                    Arguments = $"+login {username} +run_app_build \"{appBuildVDF}\" +quit",
                    UseShellExecute = false,
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    CreateNoWindow = true
                }
            };

            process.Start();
            var output = process.StandardOutput.ReadToEnd();
            process.WaitForExit();

            UnityEngine.Debug.Log(output);
            
            if (process.ExitCode == 0)
            {
                EditorUtility.DisplayDialog("Success", "Build uploaded to Steam successfully!", "OK");
            }
            else
            {
                EditorUtility.DisplayDialog("Error", "Upload failed! Check console for details.", "OK");
            }
        }

        private string GetSteamCmdPath()
        {
            #if UNITY_EDITOR_WIN
            return "C:\\steamcmd\\steamcmd.exe";
            #elif UNITY_EDITOR_OSX
            return "/usr/local/bin/steamcmd";
            #else
            return "/usr/games/steamcmd";
            #endif
        }
    }
}
#endif
