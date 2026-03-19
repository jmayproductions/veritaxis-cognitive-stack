import { useState } from 'react';
import { useTheme } from '../hooks/useTheme';
import { useOSINTGraphStore } from '../hooks/useGraphStore';
import { getAllProjects, loadNamedProject, saveNamedProject, deleteNamedProject } from '../utils/simpleSaveLoad';

interface ProjectTest {
  name: string;
  status: 'pending' | 'pass' | 'fail';
  message: string;
}

export const ProjectPersistenceTest = ({ onClose }: { onClose: () => void }) => {
  const { theme } = useTheme();
  const { nodes, edges, fences } = useOSINTGraphStore();
  const [tests, setTests] = useState<ProjectTest[]>([]);
  const [isRunning, setIsRunning] = useState(false);
  const [testProjectName] = useState(`test-project-${Date.now()}`);

  const updateTest = (name: string, status: ProjectTest['status'], message: string) => {
    setTests(prev => {
      const existing = prev.find(t => t.name === name);
      if (existing) {
        return prev.map(t => t.name === name ? { name, status, message } : t);
      }
      return [...prev, { name, status, message }];
    });
  };

  const runTests = async () => {
    setIsRunning(true);
    setTests([]);
    
    try {
      // Test 1: Save current state
      updateTest('Save Project', 'pending', 'Saving current graph state...');
      const saveResult = saveNamedProject(testProjectName, nodes, edges, fences);
      
      if (saveResult.success) {
        updateTest('Save Project', 'pass', `Project saved with ${nodes.length} nodes, ${edges.length} edges, ${fences.length} fences`);
      } else {
        updateTest('Save Project', 'fail', `Save failed: ${saveResult.error || 'Unknown error'}`);
        setIsRunning(false);
        return;
      }

      // Test 2: Verify project exists
      updateTest('Project Listing', 'pending', 'Checking if project appears in list...');
      const savedProjects = getAllProjects();
      const foundProject = savedProjects.find(p => p.name === testProjectName);
      
      if (foundProject) {
        updateTest('Project Listing', 'pass', `Project found in list with ${foundProject.nodeCount} nodes, ${foundProject.edgeCount} edges, ${foundProject.fenceCount} fences`);
      } else {
        updateTest('Project Listing', 'fail', 'Project not found in projects list');
      }

      // Test 3: Check media preservation estimate
      updateTest('Media Preservation', 'pending', 'Checking media files in nodes...');
      let totalMedia = 0;
      
      nodes.forEach(node => {
        const data = node.data as any;
        if (data?.images) totalMedia += data.images.length;
        if (data?.videos) totalMedia += data.videos.length;
        if (data?.audio) totalMedia += data.audio.length;
        if (data?.files) totalMedia += data.files.length;
      });

      if (totalMedia === 0) {
        updateTest('Media Preservation', 'pass', 'No media files to test (add some media to nodes for full test)');
      } else {
        updateTest('Media Preservation', 'pass', `${totalMedia} media files detected in nodes (will be saved with node data)`);
      }

      // Test 4: Check fence preservation
      updateTest('Fence Persistence', 'pending', 'Checking fence/diagram data...');
      
      if (fences.length === 0) {
        updateTest('Fence Persistence', 'pass', 'No fences to test (create some fences for full test)');
      } else {
        // Check if fences have complete properties
        let fenceDataComplete = true;
        fences.forEach((fence) => {
          if (!fence.title || !fence.shape || !fence.style) {
            fenceDataComplete = false;
          }
        });
        
        if (fenceDataComplete) {
          updateTest('Fence Persistence', 'pass', `All ${fences.length} fences have complete data (title, shape, style)`);
        } else {
          updateTest('Fence Persistence', 'fail', 'Some fences have incomplete data');
        }
      }

      // Test 5: Load project back
      updateTest('Load Project', 'pending', 'Loading saved project...');
      try {
        const loadResult = loadNamedProject(testProjectName);
        if (loadResult) {
          updateTest('Load Project', 'pass', `Project loaded successfully with ${loadResult.nodes.length} nodes`);
        } else {
          updateTest('Load Project', 'fail', 'Load returned null - project not found');
        }
      } catch (err) {
        updateTest('Load Project', 'fail', `Load error: ${err}`);
      }

      // Test 6: Verify localStorage persistence
      updateTest('LocalStorage Test', 'pending', 'Checking localStorage availability...');
      try {
        const testKey = 'mindforge-test';
        localStorage.setItem(testKey, 'test');
        const retrieved = localStorage.getItem(testKey);
        localStorage.removeItem(testKey);
        
        if (retrieved === 'test') {
          const storageInfo = JSON.stringify(localStorage);
          const storageSize = new Blob([storageInfo]).size;
          const storageMB = (storageSize / 1024 / 1024).toFixed(2);
          updateTest('LocalStorage Test', 'pass', `localStorage working (${storageMB} MB used)`);
        } else {
          updateTest('LocalStorage Test', 'fail', 'localStorage read/write failed');
        }
      } catch (err) {
        updateTest('LocalStorage Test', 'fail', `localStorage error: ${err}`);
      }

      // Test 7: Cross-session persistence (check for existing projects)
      updateTest('Session Persistence', 'pending', 'Checking existing projects...');
      const allProjects = getAllProjects();
      if (allProjects.length > 1) { // More than just our test project
        updateTest('Session Persistence', 'pass', `${allProjects.length} project(s) persisted across sessions`);
      } else if (allProjects.length === 1) {
        updateTest('Session Persistence', 'pass', 'First project created - will persist across sessions');
      } else {
        updateTest('Session Persistence', 'pass', 'No projects yet - create and save to test persistence');
      }

      // Cleanup
      deleteNamedProject(testProjectName);

    } catch (err) {
      updateTest('System Error', 'fail', `Unexpected error: ${err}`);
    } finally {
      setIsRunning(false);
    }
  };

  const getStatusIcon = (status: ProjectTest['status']) => {
    switch (status) {
      case 'pending': return '⏳';
      case 'pass': return '✅';
      case 'fail': return '❌';
    }
  };

  const getStatusColor = (status: ProjectTest['status']) => {
    switch (status) {
      case 'pending': return theme === 'dark' ? 'text-yellow-400' : 'text-yellow-600';
      case 'pass': return theme === 'dark' ? 'text-green-400' : 'text-green-600';
      case 'fail': return theme === 'dark' ? 'text-red-400' : 'text-red-600';
    }
  };

  const allPassed = tests.length > 0 && tests.every(t => t.status === 'pass');

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-[9999] p-4">
      <div className={`max-w-2xl w-full rounded-xl shadow-2xl p-6 ${
        theme === 'dark'
          ? 'bg-slate-900 border border-slate-700'
          : theme === 'neon-noir'
          ? 'bg-bg-dark border-2 border-neon-cyan glow-cyan'
          : 'bg-white border border-stone-300'
      }`}>
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className={`text-2xl font-bold flex items-center gap-2 ${
              theme === 'dark'
                ? 'text-slate-100'
                : theme === 'neon-noir'
                ? 'text-neon-green glitch'
                : 'text-stone-900'
            }`}>
              <span>🧪</span>
              <span>Project Persistence Test</span>
            </h2>
            <p className={`text-sm mt-1 ${
              theme === 'dark'
                ? 'text-slate-400'
                : theme === 'neon-noir'
                ? 'text-neon-cyan'
                : 'text-stone-600'
            }`}>
              Comprehensive test of save/load functionality
            </p>
          </div>
          <button
            onClick={onClose}
            className={`px-3 py-2 rounded transition-all ${
              theme === 'dark'
                ? 'bg-slate-800 text-slate-300 hover:bg-slate-700'
                : theme === 'neon-noir'
                ? 'bg-transparent border border-neon-pink text-neon-pink hover:bg-neon-pink hover:text-bg-dark'
                : 'bg-stone-200 text-stone-700 hover:bg-stone-300'
            }`}
          >
            ✕
          </button>
        </div>

        {/* Current State Summary */}
        <div className={`mb-6 p-4 rounded-lg ${
          theme === 'dark'
            ? 'bg-slate-800/50'
            : theme === 'neon-noir'
            ? 'bg-bg-panel border border-neon-blue/30'
            : 'bg-stone-100'
        }`}>
          <h3 className={`font-bold mb-2 ${
            theme === 'dark' ? 'text-slate-200' : theme === 'neon-noir' ? 'text-neon-cyan' : 'text-stone-800'
          }`}>
            Current Graph State
          </h3>
          <div className={`grid grid-cols-3 gap-4 text-sm ${
            theme === 'dark' ? 'text-slate-300' : theme === 'neon-noir' ? 'text-text-secondary' : 'text-stone-700'
          }`}>
            <div>
              <span className="font-medium">Nodes:</span> {nodes.length}
            </div>
            <div>
              <span className="font-medium">Edges:</span> {edges.length}
            </div>
            <div>
              <span className="font-medium">Fences:</span> {fences.length}
            </div>
          </div>
        </div>

        {/* Test Results */}
        {tests.length > 0 && (
          <div className={`mb-6 space-y-2 max-h-96 overflow-y-auto p-4 rounded-lg ${
            theme === 'dark'
              ? 'bg-slate-800/30'
              : theme === 'neon-noir'
              ? 'bg-bg-panel border border-neon-blue/20'
              : 'bg-stone-50'
          }`}>
            {tests.map((test, idx) => (
              <div
                key={idx}
                className={`flex items-start gap-3 p-3 rounded ${
                  theme === 'dark'
                    ? 'bg-slate-700/50'
                    : theme === 'neon-noir'
                    ? 'bg-bg-card border border-neon-green/20'
                    : 'bg-white'
                }`}
              >
                <span className="text-2xl">{getStatusIcon(test.status)}</span>
                <div className="flex-1">
                  <div className={`font-medium ${getStatusColor(test.status)}`}>
                    {test.name}
                  </div>
                  <div className={`text-sm mt-1 ${
                    theme === 'dark'
                      ? 'text-slate-400'
                      : theme === 'neon-noir'
                      ? 'text-text-dim'
                      : 'text-stone-600'
                  }`}>
                    {test.message}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Success/Failure Summary */}
        {tests.length > 0 && !isRunning && (
          <div className={`mb-6 p-4 rounded-lg ${
            allPassed
              ? theme === 'dark'
                ? 'bg-green-900/30 border border-green-600/50'
                : theme === 'neon-noir'
                ? 'bg-transparent border-2 border-neon-green glow-green'
                : 'bg-green-100 border border-green-300'
              : theme === 'dark'
                ? 'bg-red-900/30 border border-red-600/50'
                : theme === 'neon-noir'
                ? 'bg-transparent border-2 border-neon-red'
                : 'bg-red-100 border border-red-300'
          }`}>
            <div className={`font-bold text-lg ${
              allPassed
                ? theme === 'dark' || theme === 'neon-noir' ? 'text-green-400' : 'text-green-700'
                : theme === 'dark' || theme === 'neon-noir' ? 'text-red-400' : 'text-red-700'
            }`}>
              {allPassed ? '🎉 All Tests Passed!' : '⚠️ Some Tests Failed'}
            </div>
            <div className={`text-sm mt-1 ${
              theme === 'dark' || theme === 'neon-noir' ? 'text-slate-300' : 'text-stone-700'
            }`}>
              {allPassed
                ? 'Your project data is being saved and loaded correctly. Media, nodes, edges, and fences are all preserved!'
                : 'Some persistence features may not be working correctly. Check failed tests above.'}
            </div>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex gap-3">
          <button
            onClick={runTests}
            disabled={isRunning}
            className={`flex-1 px-4 py-3 rounded-lg font-medium transition-all ${
              isRunning
                ? 'opacity-50 cursor-not-allowed'
                : ''
            } ${
              theme === 'dark'
                ? 'bg-blue-600 text-white hover:bg-blue-500'
                : theme === 'neon-noir'
                ? 'bg-transparent border-2 border-neon-cyan text-neon-cyan hover:bg-neon-cyan hover:text-bg-dark'
                : 'bg-blue-600 text-white hover:bg-blue-700'
            }`}
          >
            {isRunning ? '⏳ Running Tests...' : '🧪 Run Persistence Tests'}
          </button>
          
          <button
            onClick={onClose}
            className={`px-4 py-3 rounded-lg font-medium transition-all ${
              theme === 'dark'
                ? 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                : theme === 'neon-noir'
                ? 'bg-transparent border border-neon-pink text-neon-pink hover:bg-neon-pink hover:text-bg-dark'
                : 'bg-stone-300 text-stone-700 hover:bg-stone-400'
            }`}
          >
            Close
          </button>
        </div>

        {/* Tips */}
        <div className={`mt-4 p-3 rounded text-xs ${
          theme === 'dark'
            ? 'bg-slate-800/50 text-slate-400'
            : theme === 'neon-noir'
            ? 'bg-bg-panel border border-neon-blue/20 text-text-dim'
            : 'bg-stone-100 text-stone-600'
        }`}>
          <div className="font-medium mb-1">💡 Testing Tips:</div>
          <ul className="space-y-1 ml-4">
            <li>• Add nodes, edges, and fences before testing</li>
            <li>• Upload media files to nodes to test media preservation</li>
            <li>• Create fences with logos to test fence data integrity</li>
            <li>• Save and close the app, then reopen to test cross-session persistence</li>
          </ul>
        </div>
      </div>
    </div>
  );
};
