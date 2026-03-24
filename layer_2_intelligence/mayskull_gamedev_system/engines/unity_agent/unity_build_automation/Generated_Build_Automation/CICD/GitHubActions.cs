#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using System.IO;
using System.Text;

namespace BuildAutomation.CICD
{
    /// <summary>
    /// GitHub Actions integration
    /// Generates workflow YAML files for Unity builds
    /// </summary>
    public static class GitHubActions
    {
        [MenuItem("Tools/Build Automation/CI-CD/Generate GitHub Actions")]
        public static void GenerateWorkflow()
        {
            var workflowDir = Path.Combine(Application.dataPath, "..", ".github", "workflows");
            Directory.CreateDirectory(workflowDir);
            
            var workflow = GenerateWorkflowYAML();
            var path = Path.Combine(workflowDir, "unity-build.yml");
            File.WriteAllText(path, workflow);
            
            Debug.Log($"GitHub Actions workflow generated at: {path}");
            EditorUtility.DisplayDialog("Success", "GitHub Actions workflow generated!", "OK");
        }

        private static string GenerateWorkflowYAML()
        {
            var sb = new StringBuilder();
            
            sb.AppendLine("name: Unity Build");
            sb.AppendLine("");
            sb.AppendLine("on:");
            sb.AppendLine("  push:");
            sb.AppendLine("    branches: [ main ]");
            sb.AppendLine("  pull_request:");
            sb.AppendLine("    branches: [ main ]");
            sb.AppendLine("");
            sb.AppendLine("jobs:");
            sb.AppendLine("  build:");
            sb.AppendLine("    name: Build for ${{ matrix.targetPlatform }}");
            sb.AppendLine("    runs-on: ubuntu-latest");
            sb.AppendLine("    strategy:");
            sb.AppendLine("      fail-fast: false");
            sb.AppendLine("      matrix:");
            sb.AppendLine("        targetPlatform:");
            sb.AppendLine("          - StandaloneWindows64");
            sb.AppendLine("          - StandaloneLinux64");
            sb.AppendLine("          - Android");
            sb.AppendLine("          - WebGL");
            sb.AppendLine("");
            sb.AppendLine("    steps:");
            sb.AppendLine("      - name: Checkout repository");
            sb.AppendLine("        uses: actions/checkout@v3");
            sb.AppendLine("");
            sb.AppendLine("      - name: Cache Library");
            sb.AppendLine("        uses: actions/cache@v3");
            sb.AppendLine("        with:");
            sb.AppendLine("          path: Library");
            sb.AppendLine("          key: Library-${{ matrix.targetPlatform }}");
            sb.AppendLine("");
            sb.AppendLine("      - name: Build project");
            sb.AppendLine("        uses: game-ci/unity-builder@v2");
            sb.AppendLine("        env:");
            sb.AppendLine("          UNITY_LICENSE: ${{ secrets.UNITY_LICENSE }}");
            sb.AppendLine("        with:");
            sb.AppendLine("          targetPlatform: ${{ matrix.targetPlatform }}");
            sb.AppendLine("");
            sb.AppendLine("      - name: Upload build");
            sb.AppendLine("        uses: actions/upload-artifact@v3");
            sb.AppendLine("        with:");
            sb.AppendLine("          name: Build-${{ matrix.targetPlatform }}");
            sb.AppendLine("          path: build/${{ matrix.targetPlatform }}");
            
            return sb.ToString();
        }

        public static void TriggerGitHubBuild()
        {
            Debug.Log("Triggering GitHub Actions build");
            // GitHub Actions trigger logic
        }
    }
}
#endif
