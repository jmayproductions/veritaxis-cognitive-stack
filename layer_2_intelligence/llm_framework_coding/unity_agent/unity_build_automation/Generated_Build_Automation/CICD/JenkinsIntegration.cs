#if UNITY_EDITOR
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
            sb.AppendLine("        UNITY_PATH = 'C:\\Program Files\\Unity\\Hub\\Editor\\2022.3.0f1\\Editor\\Unity.exe'");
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
            sb.AppendLine("                    "%UNITY_PATH%" ^");
            sb.AppendLine("                    -quit ^");
            sb.AppendLine("                    -batchmode ^");
            sb.AppendLine("                    -projectPath "%PROJECT_PATH%" ^");
            sb.AppendLine("                    -buildWindows64Player "Builds/Windows/Game.exe" ^");
            sb.AppendLine("                    -logFile "build-windows.log"");
            sb.AppendLine("                '''");
            sb.AppendLine("            }");
            sb.AppendLine("        }");
            sb.AppendLine("        ");
            sb.AppendLine("        stage('Build Android') {");
            sb.AppendLine("            steps {");
            sb.AppendLine("                bat '''");
            sb.AppendLine("                    "%UNITY_PATH%" ^");
            sb.AppendLine("                    -quit ^");
            sb.AppendLine("                    -batchmode ^");
            sb.AppendLine("                    -projectPath "%PROJECT_PATH%" ^");
            sb.AppendLine("                    -buildTarget Android ^");
            sb.AppendLine("                    -executeMethod BuildScript.BuildAndroid ^");
            sb.AppendLine("                    -logFile "build-android.log"");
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
