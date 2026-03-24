#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using System.IO;
using System.Text;

namespace BuildAutomation.CICD
{
    /// <summary>
    /// GitLab CI integration
    /// Generates .gitlab-ci.yml for Unity builds
    /// </summary>
    public static class GitLabCI
    {
        [MenuItem("Tools/Build Automation/CI-CD/Generate GitLab CI")]
        public static void GenerateGitLabCI()
        {
            var config = GenerateGitLabCIYAML();
            var path = Path.Combine(Application.dataPath, "..", ".gitlab-ci.yml");
            File.WriteAllText(path, config);
            
            Debug.Log($"GitLab CI config generated at: {path}");
            EditorUtility.DisplayDialog("Success", "GitLab CI configuration generated!", "OK");
        }

        private static string GenerateGitLabCIYAML()
        {
            var sb = new StringBuilder();
            
            sb.AppendLine("image: unityci/editor:ubuntu-2022.3.0f1-windows-mono-1");
            sb.AppendLine("");
            sb.AppendLine("stages:");
            sb.AppendLine("  - test");
            sb.AppendLine("  - build");
            sb.AppendLine("  - deploy");
            sb.AppendLine("");
            sb.AppendLine("variables:");
            sb.AppendLine("  BUILD_NAME: "MyUnityGame"");
            sb.AppendLine("");
            sb.AppendLine(".unity_before_script: &unity_before_script");
            sb.AppendLine("  before_script:");
            sb.AppendLine("    - chmod +x ./ci/before_script.sh && ./ci/before_script.sh");
            sb.AppendLine("");
            sb.AppendLine("test:");
            sb.AppendLine("  stage: test");
            sb.AppendLine("  <<: *unity_before_script");
            sb.AppendLine("  script:");
            sb.AppendLine("    - unity-editor -runTests -batchmode -projectPath . -testResults ./test-results.xml");
            sb.AppendLine("  artifacts:");
            sb.AppendLine("    paths:");
            sb.AppendLine("      - ./test-results.xml");
            sb.AppendLine("");
            sb.AppendLine("build-windows:");
            sb.AppendLine("  stage: build");
            sb.AppendLine("  <<: *unity_before_script");
            sb.AppendLine("  script:");
            sb.AppendLine("    - unity-editor -quit -batchmode -buildWindows64Player ./Builds/windows/$BUILD_NAME.exe");
            sb.AppendLine("  artifacts:");
            sb.AppendLine("    paths:");
            sb.AppendLine("      - ./Builds/windows/");
            sb.AppendLine("");
            sb.AppendLine("build-linux:");
            sb.AppendLine("  stage: build");
            sb.AppendLine("  <<: *unity_before_script");
            sb.AppendLine("  script:");
            sb.AppendLine("    - unity-editor -quit -batchmode -buildLinux64Player ./Builds/linux/$BUILD_NAME.x86_64");
            sb.AppendLine("  artifacts:");
            sb.AppendLine("    paths:");
            sb.AppendLine("      - ./Builds/linux/");
            sb.AppendLine("");
            sb.AppendLine("build-android:");
            sb.AppendLine("  stage: build");
            sb.AppendLine("  <<: *unity_before_script");
            sb.AppendLine("  script:");
            sb.AppendLine("    - unity-editor -quit -batchmode -buildTarget Android -executeMethod BuildScript.BuildAndroid");
            sb.AppendLine("  artifacts:");
            sb.AppendLine("    paths:");
            sb.AppendLine("      - ./Builds/android/");
            
            return sb.ToString();
        }

        public static void ExecuteGitLabBuild(string target)
        {
            Debug.Log($"Executing GitLab CI build for {target}");
            // GitLab CI-specific build logic
        }
    }
}
#endif
