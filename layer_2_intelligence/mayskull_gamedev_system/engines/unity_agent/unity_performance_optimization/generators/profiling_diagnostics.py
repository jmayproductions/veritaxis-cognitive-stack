"""
Unity Performance Optimization Intelligence - Profiling & Diagnostics
Module #166

Generates Unity performance profiling and diagnostic systems:
- Runtime profiler
- FPS counter & frame time analysis
- Memory profiler
- Draw call analyzer
- Performance recommendations
"""


class ProfilingGenerator:
    """Generate Unity C# code for performance profiling and diagnostics"""
    
    def __init__(self):
        self.namespace = "Game.Performance"
    
    def generate_performance_monitor(self) -> str:
        """
        Generate PerformanceMonitor for real-time performance tracking
        
        Features:
        - FPS counter with average/min/max
        - Frame time tracking
        - Memory usage monitoring
        - Draw call counting
        - Visual overlay
        """
        
        return '''using UnityEngine;
using UnityEngine.Profiling;
using System.Collections.Generic;
using System.Text;

namespace Game.Performance
{
    /// <summary>
    /// Real-time performance monitoring with visual overlay
    /// </summary>
    public class PerformanceMonitor : MonoBehaviour
    {
        [Header("Display Settings")]
        [SerializeField] private bool showOverlay = true;
        [SerializeField] private KeyCode toggleKey = KeyCode.F1;
        [SerializeField] private int fontSize = 14;
        [SerializeField] private Color normalColor = Color.green;
        [SerializeField] private Color warningColor = Color.yellow;
        [SerializeField] private Color criticalColor = Color.red;
        
        [Header("Thresholds")]
        [SerializeField] private float targetFPS = 60f;
        [SerializeField] private float warningFPS = 45f;
        [SerializeField] private float criticalFPS = 30f;
        [SerializeField] private long warningMemoryMB = 512;
        [SerializeField] private long criticalMemoryMB = 768;
        
        // FPS tracking
        private float deltaTime = 0f;
        private float fps = 0f;
        private float avgFPS = 0f;
        private float minFPS = float.MaxValue;
        private float maxFPS = 0f;
        private List<float> fpsHistory = new List<float>();
        private const int FPS_HISTORY_SIZE = 100;
        
        // Memory tracking
        private long totalMemory = 0;
        private long monoMemory = 0;
        private long gfxMemory = 0;
        
        // Performance stats
        private int triangles = 0;
        private int batches = 0;
        private int setPassCalls = 0;
        
        private GUIStyle style;
        private float updateInterval = 0.5f;
        private float lastUpdateTime = 0f;
        
        private void Start()
        {
            Application.targetFrameRate = (int)targetFPS;
        }
        
        private void Update()
        {
            // Toggle overlay
            if (Input.GetKeyDown(toggleKey))
            {
                showOverlay = !showOverlay;
            }
            
            // Update FPS
            deltaTime += (Time.unscaledDeltaTime - deltaTime) * 0.1f;
            fps = 1.0f / deltaTime;
            
            // Update FPS history
            fpsHistory.Add(fps);
            if (fpsHistory.Count > FPS_HISTORY_SIZE)
                fpsHistory.RemoveAt(0);
            
            // Calculate statistics
            if (fps < minFPS) minFPS = fps;
            if (fps > maxFPS) maxFPS = fps;
            
            float sum = 0f;
            foreach (float f in fpsHistory)
                sum += f;
            avgFPS = sum / fpsHistory.Count;
            
            // Update performance stats periodically
            if (Time.time - lastUpdateTime > updateInterval)
            {
                UpdatePerformanceStats();
                lastUpdateTime = Time.time;
            }
        }
        
        private void UpdatePerformanceStats()
        {
            // Memory
            totalMemory = Profiler.GetTotalAllocatedMemoryLong();
            monoMemory = Profiler.GetMonoUsedSizeLong();
            gfxMemory = Profiler.GetAllocatedMemoryForGraphicsDriver();
            
            // Rendering stats
            triangles = UnityEngine.Profiling.Profiler.GetRuntimeMemorySize(Camera.main);
            batches = UnityEngine.Rendering.FrameDebugger.enabled ? 
                     UnityEngine.Rendering.FrameDebugger.GetBatchCount() : 0;
        }
        
        private void OnGUI()
        {
            if (!showOverlay)
                return;
            
            if (style == null)
            {
                style = new GUIStyle(GUI.skin.label);
                style.fontSize = fontSize;
                style.normal.textColor = Color.white;
                style.alignment = TextAnchor.UpperLeft;
            }
            
            StringBuilder sb = new StringBuilder();
            
            // FPS section
            sb.AppendLine($"<b>PERFORMANCE MONITOR</b>");
            sb.AppendLine($"Press {toggleKey} to toggle");
            sb.AppendLine();
            
            // FPS with color coding
            Color fpsColor = GetFPSColor(fps);
            sb.AppendLine($"<b>FPS:</b> <color=#{ColorUtility.ToHtmlStringRGB(fpsColor)}>{fps:F1}</color>");
            sb.AppendLine($"<b>Frame Time:</b> {deltaTime * 1000:F1} ms");
            sb.AppendLine($"<b>Avg FPS:</b> {avgFPS:F1}");
            sb.AppendLine($"<b>Min FPS:</b> {minFPS:F1}");
            sb.AppendLine($"<b>Max FPS:</b> {maxFPS:F1}");
            sb.AppendLine();
            
            // Memory section
            long totalMB = totalMemory / 1024 / 1024;
            Color memColor = GetMemoryColor(totalMB);
            sb.AppendLine($"<b>MEMORY</b>");
            sb.AppendLine($"<b>Total:</b> <color=#{ColorUtility.ToHtmlStringRGB(memColor)}>{totalMB} MB</color>");
            sb.AppendLine($"<b>Mono:</b> {monoMemory / 1024 / 1024} MB");
            sb.AppendLine($"<b>GFX:</b> {gfxMemory / 1024 / 1024} MB");
            sb.AppendLine();
            
            // Rendering section
            sb.AppendLine($"<b>RENDERING</b>");
            sb.AppendLine($"<b>Batches:</b> {batches}");
            sb.AppendLine($"<b>SetPass Calls:</b> {setPassCalls}");
            sb.AppendLine();
            
            // System info
            sb.AppendLine($"<b>SYSTEM</b>");
            sb.AppendLine($"<b>GPU:</b> {SystemInfo.graphicsDeviceName}");
            sb.AppendLine($"<b>VRAM:</b> {SystemInfo.graphicsMemorySize} MB");
            sb.AppendLine($"<b>Resolution:</b> {Screen.width}x{Screen.height}");
            sb.AppendLine($"<b>Quality:</b> {QualitySettings.names[QualitySettings.GetQualityLevel()]}");
            
            // Draw overlay
            Rect rect = new Rect(10, 10, 300, 400);
            GUI.Box(rect, "");
            GUI.Label(new Rect(20, 20, 280, 380), sb.ToString(), style);
        }
        
        private Color GetFPSColor(float currentFPS)
        {
            if (currentFPS >= warningFPS)
                return normalColor;
            else if (currentFPS >= criticalFPS)
                return warningColor;
            else
                return criticalColor;
        }
        
        private Color GetMemoryColor(long memoryMB)
        {
            if (memoryMB < warningMemoryMB)
                return normalColor;
            else if (memoryMB < criticalMemoryMB)
                return warningColor;
            else
                return criticalColor;
        }
        
        /// <summary>
        /// Reset statistics
        /// </summary>
        public void ResetStats()
        {
            minFPS = float.MaxValue;
            maxFPS = 0f;
            fpsHistory.Clear();
        }
        
        /// <summary>
        /// Get current performance data
        /// </summary>
        public PerformanceData GetPerformanceData()
        {
            return new PerformanceData
            {
                FPS = fps,
                FrameTime = deltaTime * 1000,
                AvgFPS = avgFPS,
                MinFPS = minFPS,
                MaxFPS = maxFPS,
                TotalMemoryMB = totalMemory / 1024 / 1024,
                MonoMemoryMB = monoMemory / 1024 / 1024,
                GFXMemoryMB = gfxMemory / 1024 / 1024,
                Batches = batches,
                SetPassCalls = setPassCalls
            };
        }
    }
    
    [System.Serializable]
    public struct PerformanceData
    {
        public float FPS;
        public float FrameTime;
        public float AvgFPS;
        public float MinFPS;
        public float MaxFPS;
        public long TotalMemoryMB;
        public long MonoMemoryMB;
        public long GFXMemoryMB;
        public int Batches;
        public int SetPassCalls;
        
        public override string ToString()
        {
            return $"FPS: {FPS:F1}, Memory: {TotalMemoryMB} MB, Batches: {Batches}";
        }
    }
}'''
    
    def generate_profiler_integration(self) -> str:
        """
        Generate ProfilerIntegration for Unity Profiler API
        
        Features:
        - Deep profiling markers
        - Custom profiler samples
        - Performance logging
        - Automated profiling sessions
        """
        
        return '''using UnityEngine;
using UnityEngine.Profiling;
using System.Collections.Generic;
using System.IO;
using System;

namespace Game.Performance
{
    /// <summary>
    /// Integration with Unity Profiler for deep performance analysis
    /// </summary>
    public class ProfilerIntegration : MonoBehaviour
    {
        [Header("Profiling Settings")]
        [SerializeField] private bool enableCustomSamples = true;
        [SerializeField] private bool logToFile = false;
        [SerializeField] private float logInterval = 1f;
        
        private Dictionary<string, CustomSampler> customSamplers = new Dictionary<string, CustomSampler>();
        private Dictionary<string, Recorder> recorders = new Dictionary<string, Recorder>();
        private StreamWriter logWriter;
        private float lastLogTime = 0f;
        
        private void Start()
        {
            if (logToFile)
            {
                string logPath = Path.Combine(Application.persistentDataPath, 
                    $"profiler_{DateTime.Now:yyyyMMdd_HHmmss}.csv");
                logWriter = new StreamWriter(logPath);
                logWriter.WriteLine("Time,FPS,CPU,GPU,Memory,Batches,Vertices");
                Debug.Log($"Profiler log: {logPath}");
            }
            
            // Create common recorders
            CreateRecorder("Rendering.DrawCalls");
            CreateRecorder("Rendering.Triangles");
            CreateRecorder("Rendering.Vertices");
            CreateRecorder("Scripts.Update");
            CreateRecorder("Scripts.FixedUpdate");
            CreateRecorder("Scripts.LateUpdate");
            CreateRecorder("Physics.Processing");
            CreateRecorder("Rendering.Camera.Render");
        }
        
        private void Update()
        {
            if (logToFile && Time.time - lastLogTime > logInterval)
            {
                LogProfilerData();
                lastLogTime = Time.time;
            }
        }
        
        /// <summary>
        /// Begin a custom profiler sample
        /// </summary>
        public static void BeginSample(string name)
        {
            Profiler.BeginSample(name);
        }
        
        /// <summary>
        /// End a custom profiler sample
        /// </summary>
        public static void EndSample()
        {
            Profiler.EndSample();
        }
        
        /// <summary>
        /// Create a custom sampler
        /// </summary>
        public void CreateCustomSampler(string name)
        {
            if (!customSamplers.ContainsKey(name))
            {
                customSamplers[name] = CustomSampler.Create(name);
            }
        }
        
        /// <summary>
        /// Begin custom sampler
        /// </summary>
        public void BeginCustomSample(string name)
        {
            if (!customSamplers.ContainsKey(name))
                CreateCustomSampler(name);
            
            customSamplers[name].Begin();
        }
        
        /// <summary>
        /// End custom sampler
        /// </summary>
        public void EndCustomSample(string name)
        {
            if (customSamplers.ContainsKey(name))
            {
                customSamplers[name].End();
            }
        }
        
        /// <summary>
        /// Create recorder for profiler stat
        /// </summary>
        private void CreateRecorder(string statName)
        {
            if (!recorders.ContainsKey(statName))
            {
                recorders[statName] = Recorder.Get(statName);
            }
        }
        
        /// <summary>
        /// Get profiler stat value
        /// </summary>
        public long GetStat(string statName)
        {
            if (recorders.ContainsKey(statName))
            {
                Recorder recorder = recorders[statName];
                if (recorder.isValid)
                    return recorder.elapsedNanoseconds / 1000000; // Convert to ms
            }
            return 0;
        }
        
        /// <summary>
        /// Log profiler data to file
        /// </summary>
        private void LogProfilerData()
        {
            if (logWriter == null)
                return;
            
            float fps = 1.0f / Time.unscaledDeltaTime;
            long cpu = GetStat("Scripts.Update") + GetStat("Scripts.FixedUpdate");
            long gpu = GetStat("Rendering.Camera.Render");
            long memory = Profiler.GetTotalAllocatedMemoryLong() / 1024 / 1024;
            long batches = GetStat("Rendering.DrawCalls");
            long vertices = GetStat("Rendering.Vertices");
            
            logWriter.WriteLine($"{Time.time:F2},{fps:F1},{cpu},{gpu},{memory},{batches},{vertices}");
            logWriter.Flush();
        }
        
        /// <summary>
        /// Get current profiler snapshot
        /// </summary>
        public ProfilerSnapshot GetSnapshot()
        {
            return new ProfilerSnapshot
            {
                Timestamp = Time.time,
                FPS = 1.0f / Time.unscaledDeltaTime,
                CPUTime = GetStat("Scripts.Update") + GetStat("Scripts.FixedUpdate"),
                GPUTime = GetStat("Rendering.Camera.Render"),
                Memory = Profiler.GetTotalAllocatedMemoryLong() / 1024 / 1024,
                DrawCalls = (int)GetStat("Rendering.DrawCalls"),
                Triangles = (int)GetStat("Rendering.Triangles"),
                Vertices = (int)GetStat("Rendering.Vertices"),
                PhysicsTime = GetStat("Physics.Processing")
            };
        }
        
        /// <summary>
        /// Take profiler snapshots over duration
        /// </summary>
        public List<ProfilerSnapshot> ProfileDuration(float duration)
        {
            List<ProfilerSnapshot> snapshots = new List<ProfilerSnapshot>();
            float startTime = Time.time;
            
            StartCoroutine(ProfileCoroutine(duration, snapshots));
            
            return snapshots;
        }
        
        private System.Collections.IEnumerator ProfileCoroutine(float duration, List<ProfilerSnapshot> snapshots)
        {
            float startTime = Time.time;
            
            while (Time.time - startTime < duration)
            {
                snapshots.Add(GetSnapshot());
                yield return new WaitForSeconds(0.1f);
            }
            
            Debug.Log($"Profiled {snapshots.Count} snapshots over {duration}s");
        }
        
        private void OnDestroy()
        {
            if (logWriter != null)
            {
                logWriter.Close();
                logWriter = null;
            }
        }
    }
    
    [System.Serializable]
    public struct ProfilerSnapshot
    {
        public float Timestamp;
        public float FPS;
        public long CPUTime;
        public long GPUTime;
        public long Memory;
        public int DrawCalls;
        public int Triangles;
        public int Vertices;
        public long PhysicsTime;
        
        public override string ToString()
        {
            return $"[{Timestamp:F1}s] FPS: {FPS:F1}, CPU: {CPUTime}ms, GPU: {GPUTime}ms, Mem: {Memory}MB";
        }
    }
}'''
    
    def generate_performance_analyzer(self) -> str:
        """
        Generate PerformanceAnalyzer for automated performance analysis
        
        Features:
        - Bottleneck detection
        - Performance recommendations
        - Automated testing
        - Report generation
        """
        
        return '''using UnityEngine;
using UnityEngine.Profiling;
using System.Collections.Generic;
using System.Text;
using System.Linq;

namespace Game.Performance
{
    /// <summary>
    /// Analyzes performance data and provides optimization recommendations
    /// </summary>
    public class PerformanceAnalyzer : MonoBehaviour
    {
        [Header("Analysis Settings")]
        [SerializeField] private float analysisInterval = 5f;
        [SerializeField] private int sampleSize = 100;
        [SerializeField] private bool autoAnalyze = true;
        
        private List<ProfilerSnapshot> samples = new List<ProfilerSnapshot>();
        private List<PerformanceIssue> issues = new List<PerformanceIssue>();
        private ProfilerIntegration profiler;
        private float lastAnalysisTime = 0f;
        
        public System.Action<List<PerformanceIssue>> OnAnalysisComplete;
        
        private void Start()
        {
            profiler = gameObject.AddComponent<ProfilerIntegration>();
        }
        
        private void Update()
        {
            // Collect samples
            samples.Add(profiler.GetSnapshot());
            
            if (samples.Count > sampleSize)
                samples.RemoveAt(0);
            
            // Periodic analysis
            if (autoAnalyze && Time.time - lastAnalysisTime > analysisInterval)
            {
                AnalyzePerformance();
                lastAnalysisTime = Time.time;
            }
        }
        
        /// <summary>
        /// Analyze collected performance data
        /// </summary>
        public void AnalyzePerformance()
        {
            issues.Clear();
            
            if (samples.Count < 10)
            {
                Debug.LogWarning("Not enough samples for analysis");
                return;
            }
            
            // Analyze FPS
            AnalyzeFPS();
            
            // Analyze CPU
            AnalyzeCPU();
            
            // Analyze GPU
            AnalyzeGPU();
            
            // Analyze Memory
            AnalyzeMemory();
            
            // Analyze Draw Calls
            AnalyzeDrawCalls();
            
            // Generate report
            string report = GenerateReport();
            Debug.Log(report);
            
            OnAnalysisComplete?.Invoke(issues);
        }
        
        private void AnalyzeFPS()
        {
            float avgFPS = samples.Average(s => s.FPS);
            float minFPS = samples.Min(s => s.FPS);
            
            if (avgFPS < 30)
            {
                issues.Add(new PerformanceIssue
                {
                    Severity = IssueSeverity.Critical,
                    Category = IssueCategory.FPS,
                    Description = $"Very low average FPS: {avgFPS:F1}",
                    Recommendation = "Optimize rendering, reduce draw calls, lower quality settings"
                });
            }
            else if (avgFPS < 45)
            {
                issues.Add(new PerformanceIssue
                {
                    Severity = IssueSeverity.Warning,
                    Category = IssueCategory.FPS,
                    Description = $"Low average FPS: {avgFPS:F1}",
                    Recommendation = "Consider reducing graphical effects or resolution"
                });
            }
            
            if (minFPS < 20)
            {
                issues.Add(new PerformanceIssue
                {
                    Severity = IssueSeverity.Critical,
                    Category = IssueCategory.FPS,
                    Description = $"FPS drops below 20: {minFPS:F1}",
                    Recommendation = "Investigate spikes in CPU/GPU usage or GC allocations"
                });
            }
        }
        
        private void AnalyzeCPU()
        {
            float avgCPU = samples.Average(s => s.CPUTime);
            float maxCPU = samples.Max(s => s.CPUTime);
            
            if (avgCPU > 16) // 16ms = 60 FPS budget
            {
                issues.Add(new PerformanceIssue
                {
                    Severity = IssueSeverity.Warning,
                    Category = IssueCategory.CPU,
                    Description = $"High CPU time: {avgCPU:F1}ms",
                    Recommendation = "Profile CPU-heavy scripts, reduce Update() calls, use object pooling"
                });
            }
            
            if (maxCPU > 33) // Spike above 30 FPS threshold
            {
                issues.Add(new PerformanceIssue
                {
                    Severity = IssueSeverity.Warning,
                    Category = IssueCategory.CPU,
                    Description = $"CPU spikes detected: {maxCPU:F1}ms",
                    Recommendation = "Check for GC allocations, expensive operations in Update()"
                });
            }
        }
        
        private void AnalyzeGPU()
        {
            float avgGPU = samples.Average(s => s.GPUTime);
            
            if (avgGPU > 16)
            {
                issues.Add(new PerformanceIssue
                {
                    Severity = IssueSeverity.Warning,
                    Category = IssueCategory.GPU,
                    Description = $"High GPU time: {avgGPU:F1}ms",
                    Recommendation = "Reduce overdraw, lower shader complexity, reduce resolution"
                });
            }
        }
        
        private void AnalyzeMemory()
        {
            long avgMemory = (long)samples.Average(s => s.Memory);
            long maxMemory = samples.Max(s => s.Memory);
            
            if (avgMemory > 512)
            {
                issues.Add(new PerformanceIssue
                {
                    Severity = IssueSeverity.Warning,
                    Category = IssueCategory.Memory,
                    Description = $"High memory usage: {avgMemory} MB",
                    Recommendation = "Reduce texture sizes, unload unused assets, use object pooling"
                });
            }
            
            long memoryGrowth = maxMemory - samples[0].Memory;
            if (memoryGrowth > 100)
            {
                issues.Add(new PerformanceIssue
                {
                    Severity = IssueSeverity.Critical,
                    Category = IssueCategory.Memory,
                    Description = $"Memory leak detected: +{memoryGrowth} MB",
                    Recommendation = "Check for unreleased resources, investigate memory allocations"
                });
            }
        }
        
        private void AnalyzeDrawCalls()
        {
            int avgDrawCalls = (int)samples.Average(s => s.DrawCalls);
            
            if (avgDrawCalls > 2000)
            {
                issues.Add(new PerformanceIssue
                {
                    Severity = IssueSeverity.Critical,
                    Category = IssueCategory.Rendering,
                    Description = $"Excessive draw calls: {avgDrawCalls}",
                    Recommendation = "Enable batching, reduce unique materials, use atlases"
                });
            }
            else if (avgDrawCalls > 1000)
            {
                issues.Add(new PerformanceIssue
                {
                    Severity = IssueSeverity.Warning,
                    Category = IssueCategory.Rendering,
                    Description = $"High draw calls: {avgDrawCalls}",
                    Recommendation = "Consider static/dynamic batching, reduce material count"
                });
            }
        }
        
        private string GenerateReport()
        {
            StringBuilder sb = new StringBuilder();
            
            sb.AppendLine("=== PERFORMANCE ANALYSIS REPORT ===");
            sb.AppendLine($"Samples: {samples.Count}");
            sb.AppendLine($"Duration: {analysisInterval}s");
            sb.AppendLine();
            
            // Statistics
            sb.AppendLine("STATISTICS:");
            sb.AppendLine($"  Avg FPS: {samples.Average(s => s.FPS):F1}");
            sb.AppendLine($"  Min FPS: {samples.Min(s => s.FPS):F1}");
            sb.AppendLine($"  Avg CPU: {samples.Average(s => s.CPUTime):F1} ms");
            sb.AppendLine($"  Avg GPU: {samples.Average(s => s.GPUTime):F1} ms");
            sb.AppendLine($"  Avg Memory: {samples.Average(s => s.Memory):F0} MB");
            sb.AppendLine($"  Avg Draw Calls: {samples.Average(s => s.DrawCalls):F0}");
            sb.AppendLine();
            
            // Issues
            if (issues.Count > 0)
            {
                sb.AppendLine($"ISSUES FOUND ({issues.Count}):");
                
                var critical = issues.Where(i => i.Severity == IssueSeverity.Critical).ToList();
                var warnings = issues.Where(i => i.Severity == IssueSeverity.Warning).ToList();
                var info = issues.Where(i => i.Severity == IssueSeverity.Info).ToList();
                
                if (critical.Count > 0)
                {
                    sb.AppendLine($"\nCRITICAL ({critical.Count}):");
                    foreach (var issue in critical)
                        sb.AppendLine($"  • {issue.Description}\n    → {issue.Recommendation}");
                }
                
                if (warnings.Count > 0)
                {
                    sb.AppendLine($"\nWARNINGS ({warnings.Count}):");
                    foreach (var issue in warnings)
                        sb.AppendLine($"  • {issue.Description}\n    → {issue.Recommendation}");
                }
                
                if (info.Count > 0)
                {
                    sb.AppendLine($"\nINFO ({info.Count}):");
                    foreach (var issue in info)
                        sb.AppendLine($"  • {issue.Description}\n    → {issue.Recommendation}");
                }
            }
            else
            {
                sb.AppendLine("✓ No performance issues detected!");
            }
            
            sb.AppendLine("\n=================================");
            
            return sb.ToString();
        }
        
        /// <summary>
        /// Get all detected issues
        /// </summary>
        public List<PerformanceIssue> GetIssues()
        {
            return new List<PerformanceIssue>(issues);
        }
        
        /// <summary>
        /// Clear samples and issues
        /// </summary>
        public void Reset()
        {
            samples.Clear();
            issues.Clear();
        }
    }
    
    public enum IssueSeverity
    {
        Info,
        Warning,
        Critical
    }
    
    public enum IssueCategory
    {
        FPS,
        CPU,
        GPU,
        Memory,
        Rendering,
        Physics,
        Other
    }
    
    [System.Serializable]
    public struct PerformanceIssue
    {
        public IssueSeverity Severity;
        public IssueCategory Category;
        public string Description;
        public string Recommendation;
        
        public override string ToString()
        {
            return $"[{Severity}] {Category}: {Description}";
        }
    }
}'''
    
    def generate_all_profiling(self) -> dict:
        """Generate all profiling and diagnostic systems"""
        
        return {
            "PerformanceMonitor.cs": self.generate_performance_monitor(),
            "ProfilerIntegration.cs": self.generate_profiler_integration(),
            "PerformanceAnalyzer.cs": self.generate_performance_analyzer()
        }


if __name__ == "__main__":
    generator = ProfilingGenerator()
    
    print("Unity Performance Optimization Intelligence - Profiling & Diagnostics")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. PerformanceMonitor - Real-time FPS/memory monitoring")
    print("  2. ProfilerIntegration - Unity Profiler API integration")
    print("  3. PerformanceAnalyzer - Automated performance analysis")
    print("\n" + "=" * 60)
