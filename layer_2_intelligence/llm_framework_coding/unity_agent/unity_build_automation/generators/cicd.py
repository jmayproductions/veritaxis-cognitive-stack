"""
CI/CD Generator
Module #195 - Unity Build Automation

Generates CI/CD integration systems:
- JenkinsIntegration: Jenkins pipeline configuration
- GitHubActions: GitHub Actions workflows
- GitLabCI: GitLab CI/CD pipelines
"""

from pathlib import Path
from typing import Dict


class CICDGenerator:
    """Generates CI/CD integration systems for automated builds"""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir / "CICD"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def generate_all(self) -> Dict[str, Path]:
        """Generate all CI/CD systems"""
        generated = {}
        
        generated["JenkinsIntegration"] = self._generate_jenkins()
        generated["GitHubActions"] = self._generate_github_actions()
        generated["GitLabCI"] = self._generate_gitlab_ci()
        
        return generated
    
    def _generate_jenkins(self) -> Path:
        """Generate Jenkins pipeline configuration"""
        code = """#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using System.IO;
using System.Text;

namespace BuildAutomation.CICD
{
    /// <summary>
    /// Jenkins pipeline integration
    /// Generates Jenkinsfile configurations for Unity builds
    /// </summary>
    public static class JenkinsIntegration
    {
        [MenuItem("Tools/Build Automation/CI-CD/Generate Jenkinsfile")]
        public static void GenerateJenkinsfile()
        {
            var jenkinsfile = GenerateJenkinsfileContent();
            var path = Path.Combine(Application.dataPath, "..", "Jenkinsfile");
            File.WriteAllText(path, jenkinsfile);
            
            Debug.Log($"Jenkinsfile generated at: {path}");
            EditorUtility.DisplayDialog("Success", "Jenkinsfile generated successfully!", "OK");
        }

        private static string GenerateJenkinsfileContent()
        {
            var sb = new StringBuilder();
            
            sb.AppendLine("pipeline {");
            sb.AppendLine("    agent any");
            sb.AppendLine("    ");
            sb.AppendLine("    environment {");
            sb.AppendLine("        UNITY_PATH = 'C:\\\\Program Files\\\\Unity\\\\Hub\\\\Editor\\\\2022.3.0f1\\\\Editor\\\\Unity.exe'");
            sb.AppendLine("        PROJECT_PATH = '${WORKSPACE}'");
            sb.AppendLine("    }");
            sb.AppendLine("    ");
            sb.AppendLine("    stages {");
            sb.AppendLine("        stage('Checkout') {");
            sb.AppendLine("            steps {");
            sb.AppendLine("                checkout scm");
            sb.AppendLine("            }");
            sb.AppendLine("        }");
            sb.AppendLine("        ");
            sb.AppendLine("        stage('Build Windows') {");
            sb.AppendLine("            steps {");
            sb.AppendLine("                bat '''");
            sb.AppendLine("                    \"%UNITY_PATH%\" ^");
            sb.AppendLine("                    -quit ^");
            sb.AppendLine("                    -batchmode ^");
            sb.AppendLine("                    -projectPath \"%PROJECT_PATH%\" ^");
            sb.AppendLine("                    -buildWindows64Player \"Builds/Windows/Game.exe\" ^");
            sb.AppendLine("                    -logFile \"build-windows.log\"");
            sb.AppendLine("                '''");
            sb.AppendLine("            }");
            sb.AppendLine("        }");
            sb.AppendLine("        ");
            sb.AppendLine("        stage('Build Android') {");
            sb.AppendLine("            steps {");
            sb.AppendLine("                bat '''");
            sb.AppendLine("                    \"%UNITY_PATH%\" ^");
            sb.AppendLine("                    -quit ^");
            sb.AppendLine("                    -batchmode ^");
            sb.AppendLine("                    -projectPath \"%PROJECT_PATH%\" ^");
            sb.AppendLine("                    -buildTarget Android ^");
            sb.AppendLine("                    -executeMethod BuildScript.BuildAndroid ^");
            sb.AppendLine("                    -logFile \"build-android.log\"");
            sb.AppendLine("                '''");
            sb.AppendLine("            }");
            sb.AppendLine("        }");
            sb.AppendLine("        ");
            sb.AppendLine("        stage('Archive') {");
            sb.AppendLine("            steps {");
            sb.AppendLine("                archiveArtifacts artifacts: 'Builds/**', fingerprint: true");
            sb.AppendLine("            }");
            sb.AppendLine("        }");
            sb.AppendLine("    }");
            sb.AppendLine("    ");
            sb.AppendLine("    post {");
            sb.AppendLine("        always {");
            sb.AppendLine("            cleanWs()");
            sb.AppendLine("        }");
            sb.AppendLine("        success {");
            sb.AppendLine("            echo 'Build succeeded!'");
            sb.AppendLine("        }");
            sb.AppendLine("        failure {");
            sb.AppendLine("            echo 'Build failed!'");
            sb.AppendLine("        }");
            sb.AppendLine("    }");
            sb.AppendLine("}");
            
            return sb.ToString();
        }

        public static void ExecuteJenkinsBuild(string target)
        {
            Debug.Log($"Executing Jenkins build for {target}");
            // Jenkins-specific build logic
        }
    }
}
#endif
"""
        
        path = self.output_dir / "JenkinsIntegration.cs"
        path.write_text(code, encoding='utf-8')
        return path
    
    def _generate_github_actions(self) -> Path:
        """Generate GitHub Actions workflows"""
        code = """#if UNITY_EDITOR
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
"""
        
        path = self.output_dir / "GitHubActions.cs"
        path.write_text(code, encoding='utf-8')
        return path
    
    def _generate_gitlab_ci(self) -> Path:
        """Generate GitLab CI/CD pipelines"""
        code = """#if UNITY_EDITOR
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
            sb.AppendLine("  BUILD_NAME: \"MyUnityGame\"");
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
"""
        
        path = self.output_dir / "GitLabCI.cs"
        path.write_text(code, encoding='utf-8')
        return path
