import { useCallback, useState, useMemo } from "react";
import { useOSINTGraphStore } from "../hooks/useGraphStore";
import { useTheme } from "../hooks/useTheme";
import {
  exportAsPNG,
  exportAsSVG,
  exportAsJSON,
  copyIFrameEmbedCode
} from "../utils/exportUtils";

const ExportToolbar = () => {
  const { nodes, edges } = useOSINTGraphStore();
  const { theme } = useTheme();
  const [loadingExport, setLoadingExport] = useState(false);
  const [status, setStatus] = useState<string | null>(null);

  const panelClasses = useMemo(
    () =>
      theme === "dark"
        ? "absolute bottom-4 left-4 z-20 backdrop-blur-sm rounded-lg p-3 border bg-slate-800/80 border-slate-600/60"
        : "absolute bottom-4 left-4 z-20 backdrop-blur-sm rounded-lg p-3 border bg-white/80 border-slate-300/60",
    [theme]
  );

  const textClasses = useMemo(
    () =>
      theme === "dark" ? "text-slate-100" : "text-slate-800",
    [theme]
  );

  const handleExport = useCallback(
    async (type: "png" | "svg" | "json" | "iframe") => {
      try {
        setLoadingExport(true);
        setStatus(null);
        
        if (type === "png") {
          await exportAsPNG("react-flow-container");
          setStatus("PNG exported successfully");
        } else if (type === "svg") {
          await exportAsSVG("react-flow-container");
          setStatus("SVG exported successfully");
        } else if (type === "json") {
          exportAsJSON(nodes, edges);
          setStatus("OSINT data exported as JSON");
        } else if (type === "iframe") {
          await copyIFrameEmbedCode();
          setStatus("IFrame embed code copied to clipboard");
        }
      } catch (error) {
        console.error("Export failed:", error);
        setStatus("Export failed - please try again");
      } finally {
        setLoadingExport(false);
        // Clear status after 3 seconds
        setTimeout(() => setStatus(null), 3000);
      }
    },
    [nodes, edges]
  );

  return (
    <div className={panelClasses}>
      <div className="flex flex-col gap-2">
        <h3 className={`text-sm font-semibold mb-2 ${textClasses}`}>📤 Export Tools</h3>
        
        <div className="grid grid-cols-2 gap-2">
          <button
            onClick={() => handleExport("png")}
            disabled={loadingExport}
            className="px-3 py-2 bg-blue-500/20 text-blue-300 border border-blue-500/30 rounded-md text-xs font-medium hover:bg-blue-500/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
          >
            🖼️ PNG
          </button>
          
          <button
            onClick={() => handleExport("svg")}
            disabled={loadingExport}
            className="px-3 py-2 bg-green-500/20 text-green-300 border border-green-500/30 rounded-md text-xs font-medium hover:bg-green-500/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
          >
            📊 SVG
          </button>
          
          <button
            onClick={() => handleExport("json")}
            disabled={loadingExport}
            className="px-3 py-2 bg-purple-500/20 text-purple-300 border border-purple-500/30 rounded-md text-xs font-medium hover:bg-purple-500/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
          >
            📋 JSON
          </button>
          
          <button
            onClick={() => handleExport("iframe")}
            disabled={loadingExport}
            className="px-3 py-2 bg-orange-500/20 text-orange-300 border border-orange-500/30 rounded-md text-xs font-medium hover:bg-orange-500/30 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
          >
            🔗 Embed
          </button>
        </div>
        
        {loadingExport && (
          <div className={`text-xs text-center py-1 ${
            theme === "dark" ? "text-yellow-300" : "text-yellow-600"
          }`}>
            Exporting...
          </div>
        )}
        
        {status && (
          <div className={`text-xs text-center py-1 rounded ${
            status.includes("failed") 
              ? theme === "dark" 
                ? "text-red-300 bg-red-500/10" 
                : "text-red-600 bg-red-500/20"
              : theme === "dark"
                ? "text-green-300 bg-green-500/10"
                : "text-green-600 bg-green-500/20"
          }`}>
            {status}
          </div>
        )}
      </div>
    </div>
  );
};

export default ExportToolbar;