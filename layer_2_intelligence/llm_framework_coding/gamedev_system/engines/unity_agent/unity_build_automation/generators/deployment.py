"""
Deployment Generator
Module #195 - Unity Build Automation

Generates deployment and upload systems:
- AppStoreUploader: iOS App Store deployment
- SteamUploader: Steam platform deployment
- ItchUploader: Itch.io platform deployment
"""

from pathlib import Path
from typing import Dict


class DeploymentGenerator:
    """Generates store deployment and upload systems"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir / "Deployment"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def generate_all(self) -> Dict[str, Path]:
        """Generate all deployment systems"""
        generated = {}
        
        generated["AppStoreUploader"] = self._generate_appstore()
        generated["SteamUploader"] = self._generate_steam()
        generated["ItchUploader"] = self._generate_itch()
        
        return generated
    
    def _generate_appstore(self) -> Path:
        """Generate App Store uploader"""
        code = """#if UNITY_EDITOR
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
                    Arguments = $"altool --validate-app -f \\\"{ipaPath}\\\" -t ios --apiKey {apiKey} --apiIssuer {apiIssuer}",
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
                EditorUtility.DisplayDialog("Error", $"Validation failed:\\n{error}", "OK");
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
                    Arguments = $"altool --upload-app -f \\\"{ipaPath}\\\" -t ios --apiKey {apiKey} --apiIssuer {apiIssuer}",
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
                EditorUtility.DisplayDialog("Error", $"Upload failed:\\n{error}", "OK");
            }
        }
    }
}
#endif
"""
        
        path = self.output_dir / "AppStoreUploader.cs"
        path.write_text(code, encoding='utf-8')
        return path
    
    def _generate_steam(self) -> Path:
        """Generate Steam uploader"""
        code = """#if UNITY_EDITOR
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
            
            sb.AppendLine("\\\"appbuild\\\"");
            sb.AppendLine("{");
            sb.AppendLine($"  \\\"appid\\\" \\\"{appId}\\\"");
            sb.AppendLine($"  \\\"desc\\\" \\\"Build from Unity\\\"");
            sb.AppendLine($"  \\\"buildoutput\\\" \\\"./output\\\"");
            sb.AppendLine($"  \\\"contentroot\\\" \\\"{contentRoot}\\\"");
            sb.AppendLine($"  \\\"setlive\\\" \\\"{branch}\\\"");
            sb.AppendLine("  \\\"preview\\\" \\\"0\\\"");
            sb.AppendLine("  \\\"local\\\" \\\"\\\"");
            sb.AppendLine("");
            sb.AppendLine("  \\\"depots\\\"");
            sb.AppendLine("  {");
            sb.AppendLine($"    \\\"{depotId}\\\" \\\"depot_build_{depotId}.vdf\\\"");
            sb.AppendLine("  }");
            sb.AppendLine("}");
            
            return sb.ToString();
        }

        private string GenerateDepotBuildVDF()
        {
            var sb = new StringBuilder();
            
            sb.AppendLine("\\\"DepotBuildConfig\\\"");
            sb.AppendLine("{");
            sb.AppendLine($"  \\\"DepotID\\\" \\\"{depotId}\\\"");
            sb.AppendLine("  \\\"ContentRoot\\\" \\\"..\\\\\\\\build\\\\\\\\\\\"");
            sb.AppendLine("");
            sb.AppendLine("  \\\"FileMapping\\\"");
            sb.AppendLine("  {");
            sb.AppendLine("    \\\"LocalPath\\\" \\\"*\\\"");
            sb.AppendLine("    \\\"DepotPath\\\" \\\".\\\"");
            sb.AppendLine("    \\\"recursive\\\" \\\"1\\\"");
            sb.AppendLine("  }");
            sb.AppendLine("");
            sb.AppendLine("  \\\"FileExclusion\\\" \\\"*.pdb\\\"");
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
                    Arguments = $"+login {username} +run_app_build \\\"{appBuildVDF}\\\" +quit",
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
            return "C:\\\\steamcmd\\\\steamcmd.exe";
            #elif UNITY_EDITOR_OSX
            return "/usr/local/bin/steamcmd";
            #else
            return "/usr/games/steamcmd";
            #endif
        }
    }
}
#endif
"""
        
        path = self.output_dir / "SteamUploader.cs"
        path.write_text(code, encoding='utf-8')
        return path
    
    def _generate_itch(self) -> Path:
        """Generate Itch.io uploader"""
        code = """#if UNITY_EDITOR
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
                EditorUtility.DisplayDialog("Butler Status", $"Butler is installed:\\n{output}", "OK");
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
                    Arguments = $"push \\\"{buildPath}\\\" {target} --userversion {version}",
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
                    $"Build uploaded to Itch.io successfully!\\n\\nhttps://{itchUser}.itch.io/{itchGame}", "OK");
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
"""
        
        path = self.output_dir / "ItchUploader.cs"
        path.write_text(code, encoding='utf-8')
        return path
