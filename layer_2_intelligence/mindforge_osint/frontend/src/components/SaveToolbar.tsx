import { useCallback, useState, useMemo, useEffect } from "react";
import { useOSINTGraphStore } from "../hooks/useGraphStore";
import { useTheme } from "../hooks/useTheme";
import { Save, Upload, FolderOpen, Database } from "lucide-react";
import { useFileBasedStorage, generateProjectId } from "../hooks/useFileBasedStorage";

const SaveToolbar = () => {
  const { nodes, edges, fences } = useOSINTGraphStore();
  const { theme } = useTheme();
  const [loadingSave, setLoadingSave] = useState(false);
  const [status, setStatus] = useState<string | null>(null);
  const [projectName, setProjectName] = useState("My Investigation");
  const [lastSaved, setLastSaved] = useState<Date | null>(null);

  const { 
    projects, 
    loading, 
    error, 
    saveProject, 
    loadProject, 
    listProjects,
    getStats 
  } = useFileBasedStorage();

  const [stats, setStats] = useState<any>(null);

  // Load stats on mount
  useEffect(() => {
    const fetchStats = async () => {
      try {
        const statsData = await getStats();
        setStats(statsData);
      } catch (err) {
        console.error('Failed to fetch storage stats:', err);
      }
    };
    fetchStats();
  }, [getStats]);

  const panelClasses = useMemo(
    () =>
      theme === "dark"
        ? "absolute bottom-4 right-4 z-20 backdrop-blur-sm rounded-lg p-3 border bg-slate-800/80 border-slate-600/60"
        : "absolute bottom-4 right-4 z-20 backdrop-blur-sm rounded-lg p-3 border bg-white/80 border-slate-300/60",
    [theme]
  );

  const textClasses = useMemo(
    () => (theme === "dark" ? "text-slate-100" : "text-slate-800"),
    [theme]
  );

  const handleSave = useCallback(async () => {
    try {
      setLoadingSave(true);
      setStatus(null);

      // Generate a unique project ID
      const projectId = generateProjectId();

      // Save the project
      const result = await saveProject(
        projectId,
        projectName,
        `OSINT Investigation - ${nodes.length} nodes, ${edges.length} connections`,
        { nodes, edges, fences }
      );

      setLastSaved(new Date());
      setStatus(`✅ Saved! ${nodes.length} nodes → ${result.filePath}`);
      
      // Refresh stats
      const newStats = await getStats();
      setStats(newStats);
      
      console.log('✅ Project saved to disk:', result);
    } catch (error) {
      console.error("Save failed:", error);
      setStatus("❌ Save failed - check console");
    } finally {
      setLoadingSave(false);
      // Clear status after 5 seconds
      setTimeout(() => setStatus(null), 5000);
    }
  }, [projectName, nodes, edges, fences, saveProject, getStats]);

  const handleQuickLoad = useCallback(async () => {
    try {
      if (projects.length === 0) {
        setStatus("⚠️ No saved projects found");
        setTimeout(() => setStatus(null), 3000);
        return;
      }

      setLoadingSave(true);
      setStatus("Loading most recent project...");

      // Load the most recent project (last in the array)
      const latestProject = projects[projects.length - 1];
      const loadedProject = await loadProject(latestProject.id);

      // Update the graph
      const { updateGraph } = useOSINTGraphStore.getState();
      updateGraph(loadedProject.data);

      setProjectName(loadedProject.metadata.name);
      setStatus(`✅ Loaded: ${loadedProject.metadata.name} (${loadedProject.data.nodes.length} nodes)`);
      
      console.log('✅ Project loaded from disk:', loadedProject.metadata);
    } catch (error) {
      console.error("Load failed:", error);
      setStatus("❌ Load failed - check console");
    } finally {
      setLoadingSave(false);
      setTimeout(() => setStatus(null), 5000);
    }
  }, [projects, loadProject]);

  const handleNameChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    setProjectName(e.target.value);
  }, []);

  return (
    <div className={panelClasses}>
      <div className="flex flex-col gap-2">
        <div className="flex items-center justify-between mb-2">
          <h3 className={`text-sm font-semibold ${textClasses}`}>
            💾 File-Based Storage
          </h3>
          {stats && (
            <span className={`text-xs ${theme === "dark" ? "text-slate-400" : "text-slate-600"}`}>
              {stats.totalProjects} saved
            </span>
          )}
        </div>

        {/* Project Name Input */}
        <input
          type="text"
          value={projectName}
          onChange={handleNameChange}
          placeholder="Project Name"
          className={`px-2 py-1 text-xs rounded border ${
            theme === "dark"
              ? "bg-slate-700/50 border-slate-600 text-slate-200 placeholder-slate-500"
              : "bg-white border-slate-300 text-slate-800 placeholder-slate-400"
          } focus:outline-none focus:ring-2 focus:ring-blue-500/50`}
        />

        {/* Save and Load Buttons */}
        <div className="grid grid-cols-2 gap-2">
          <button
            onClick={handleSave}
            disabled={loadingSave || nodes.length === 0}
            className="px-3 py-2 bg-green-500/20 text-green-300 border border-green-500/30 rounded-md text-xs font-medium hover:bg-green-500/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 flex items-center justify-center gap-1"
            title="Save current graph to disk as JSON file"
          >
            <Save size={14} />
            Save to Disk
          </button>

          <button
            onClick={handleQuickLoad}
            disabled={loadingSave || loading || projects.length === 0}
            className="px-3 py-2 bg-blue-500/20 text-blue-300 border border-blue-500/30 rounded-md text-xs font-medium hover:bg-blue-500/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 flex items-center justify-center gap-1"
            title={projects.length === 0 ? "No saved projects" : "Load most recent project"}
          >
            <FolderOpen size={14} />
            Load Latest
          </button>
        </div>

        {/* Node Count Info */}
        <div className={`flex justify-between items-center text-xs ${theme === "dark" ? "text-slate-400" : "text-slate-600"}`}>
          <span>📊 {nodes.length} nodes, {edges.length} edges</span>
          {lastSaved && (
            <span className="text-green-400">
              ✓ {lastSaved.toLocaleTimeString()}
            </span>
          )}
        </div>

        {/* Status Messages */}
        {loadingSave && (
          <div
            className={`text-xs text-center py-1 ${
              theme === "dark" ? "text-yellow-300" : "text-yellow-600"
            }`}
          >
            {status || "Processing..."}
          </div>
        )}

        {!loadingSave && status && (
          <div
            className={`text-xs text-center py-1 rounded ${
              status.includes("❌")
                ? theme === "dark"
                  ? "text-red-300 bg-red-500/10"
                  : "text-red-600 bg-red-500/20"
                : status.includes("⚠️")
                ? theme === "dark"
                  ? "text-yellow-300 bg-yellow-500/10"
                  : "text-yellow-600 bg-yellow-500/20"
                : theme === "dark"
                ? "text-green-300 bg-green-500/10"
                : "text-green-600 bg-green-500/20"
            }`}
          >
            {status}
          </div>
        )}

        {/* Error Display */}
        {error && (
          <div className="text-xs text-center py-1 rounded text-red-300 bg-red-500/10">
            ❌ {error}
          </div>
        )}

        {/* Storage Location Info */}
        {stats && (
          <div className={`text-xs ${theme === "dark" ? "text-slate-500" : "text-slate-500"} mt-1`}>
            <Database size={12} className="inline mr-1" />
            {stats.totalSizeMB.toFixed(2)} MB used
          </div>
        )}
      </div>
    </div>
  );
};

export default SaveToolbar;
