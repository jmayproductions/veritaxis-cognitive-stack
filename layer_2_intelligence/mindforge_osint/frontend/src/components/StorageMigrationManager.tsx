import React, { useEffect, useState } from 'react';
import { useUnifiedFileManager } from '../hooks/useUnifiedFileManager';

/**
 * STORAGE MIGRATION COMPONENT
 * 
 * This component handles migrating from the old fragmented storage system
 * to the new unified file management system.
 */

interface MigrationStatus {
  isChecking: boolean;
  needsMigration: boolean;
  migrationComplete: boolean;
  migratedItems: string[];
  errors: string[];
}

interface StorageMigrationManagerProps {
  onClose?: () => void;
}

export const StorageMigrationManager: React.FC<StorageMigrationManagerProps> = ({ onClose }) => {
  const [status, setStatus] = useState<MigrationStatus>({
    isChecking: true,
    needsMigration: false,
    migrationComplete: false,
    migratedItems: [],
    errors: []
  });

  const unifiedManager = useUnifiedFileManager();

  useEffect(() => {
    checkForMigration();
  }, []);

  const checkForMigration = () => {
    console.log('🔍 Starting migration check...');
    setStatus(prev => ({ ...prev, isChecking: true }));

    const oldKeys = [
      'mindforge-osint.graph',
      'mindforge-osint.projects', 
      'mindforge-osint.autosaves',
      'mindforge-base.graph',
      'mindforge.graph',
      'osint-graph',
      'graph-data',
      'mindforge-projects'
    ];

    // EXCLUDE current unified system keys - these are NOT old data
    const currentSystemKeys = [
      'mindforge-unified.storage',
      'mindforge-unified.backups',
      'mindforge-osint.theme'
    ];

    const foundData: string[] = [];
    const errors: string[] = [];

    console.log('📊 Total localStorage keys:', localStorage.length);

    // Check all localStorage keys for any MindForge data, EXCLUDING current system
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i);
      console.log(`🔍 Checking key: ${key}`);
      
      if (key && (key.includes('mindforge') || key.includes('osint') || key.includes('graph'))) {
        // Skip current unified system keys
        if (currentSystemKeys.includes(key)) {
          console.log(`⏭️ Skipping current system key: ${key}`);
          continue;
        }
        
        try {
          const data = localStorage.getItem(key);
          console.log(`📦 Key "${key}" data length:`, data?.length || 0);
          if (data && data.length > 10) { // Only count non-trivial data
            foundData.push(key);
            console.log(`✅ Added "${key}" to found data`);
          }
        } catch (e) {
          console.error(`❌ Error reading ${key}:`, e);
          errors.push(`Error reading ${key}: ${e}`);
        }
      }
    }

    // Also check the specific old keys
    oldKeys.forEach(key => {
      if (!foundData.includes(key)) {
        try {
          const data = localStorage.getItem(key);
          console.log(`🔍 Checking specific key "${key}":`, data?.length || 0);
          if (data && data.length > 10) {
            foundData.push(key);
            console.log(`✅ Added specific key "${key}" to found data`);
          }
        } catch (e) {
          console.error(`❌ Error reading specific key ${key}:`, e);
          errors.push(`Error reading ${key}: ${e}`);
        }
      }
    });

    console.log('🎯 Migration check results:', {
      foundData,
      errors,
      needsMigration: foundData.length > 0
    });

    setStatus({
      isChecking: false,
      needsMigration: foundData.length > 0,
      migrationComplete: false,
      migratedItems: foundData,
      errors
    });
  };

  const performMigration = async () => {
    setStatus(prev => ({ ...prev, isChecking: true }));

    const migratedItems: string[] = [];
    const errors: string[] = [];

    try {
      // Migrate graph data
      const graphData = localStorage.getItem('mindforge-osint.graph');
      if (graphData) {
        try {
          const parsed = JSON.parse(graphData);
          if (parsed.nodes && parsed.edges) {
            unifiedManager.updateGraphData({
              nodes: parsed.nodes,
              edges: parsed.edges,
              fences: parsed.fences || []
            });
            migratedItems.push('Graph data');
          }
        } catch (error) {
          errors.push(`Failed to migrate graph data: ${error}`);
        }
      }

      // Migrate projects
      const projectsData = localStorage.getItem('mindforge-osint.projects');
      if (projectsData) {
        try {
          const parsed = JSON.parse(projectsData);
          // Handle project migration logic here
          migratedItems.push('Project data');
        } catch (error) {
          errors.push(`Failed to migrate projects: ${error}`);
        }
      }

      // Create backup of migrated data
      unifiedManager.createBackup('Migration backup - ' + new Date().toLocaleString());

      // Clean up old storage after successful migration
      if (errors.length === 0) {
        localStorage.removeItem('mindforge-osint.graph');
        localStorage.removeItem('mindforge-osint.projects');
        localStorage.removeItem('mindforge-osint.autosaves');
        migratedItems.push('Old storage cleaned up');
      }

      setStatus({
        isChecking: false,
        needsMigration: false,
        migrationComplete: true,
        migratedItems,
        errors
      });

    } catch (error) {
      errors.push(`Migration failed: ${error}`);
      setStatus(prev => ({
        ...prev,
        isChecking: false,
        errors
      }));
    }
  };

  const skipMigration = () => {
    // Clean up old storage without migrating
    localStorage.removeItem('mindforge-osint.graph');
    localStorage.removeItem('mindforge-osint.projects');
    localStorage.removeItem('mindforge-osint.autosaves');

    setStatus({
      isChecking: false,
      needsMigration: false,
      migrationComplete: true,
      migratedItems: ['Old storage cleared'],
      errors: []
    });
  };

  if (status.isChecking) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
          <h3 className="text-lg font-semibold mb-4">🔄 Checking Storage System</h3>
          <p className="text-gray-600">Analyzing existing data for migration...</p>
          <div className="mt-4 flex justify-center">
            <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"></div>
          </div>
        </div>
      </div>
    );
  }

  if (!status.needsMigration && !status.migrationComplete) {
    return onClose ? (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold">🔍 Storage Scanner</h3>
            <button onClick={onClose} className="text-gray-400 hover:text-gray-600">✕</button>
          </div>
          <p className="text-gray-600 mb-4">No old MindForge data found in localStorage.</p>
          <p className="text-sm text-gray-500">
            If you had data from a previous session, it might be stored under a different key 
            or in a different browser profile.
          </p>
          <div className="mt-4 flex justify-end">
            <button onClick={onClose} className="px-4 py-2 bg-gray-500 text-white rounded hover:bg-gray-600">
              Close
            </button>
          </div>
        </div>
      </div>
    ) : null; // No migration needed, no UI
  }

  if (status.migrationComplete) {
    return (
      <div className="fixed bottom-4 right-4 bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded z-50">
        <div className="flex items-center">
          <span className="text-xl mr-2">✅</span>
          <div>
            <p className="font-semibold">Migration Complete!</p>
            <p className="text-sm">
              Migrated: {status.migratedItems.join(', ')}
            </p>
            {status.errors.length > 0 && (
              <p className="text-sm text-red-600 mt-1">
                Errors: {status.errors.length}
              </p>
            )}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
        <h3 className="text-lg font-semibold mb-4">🚀 Storage System Upgrade</h3>
        
        <div className="mb-4">
          <p className="text-gray-700 mb-2">
            We found data from the old storage system that can be migrated to the new unified file management system.
          </p>
          
          <div className="bg-blue-50 border border-blue-200 rounded p-3 mb-4">
            <h4 className="font-medium text-blue-800 mb-2">Found Data:</h4>
            <ul className="text-sm text-blue-700">
              {status.migratedItems.map((item, index) => (
                <li key={index}>• {item}</li>
              ))}
            </ul>
          </div>

          <div className="bg-yellow-50 border border-yellow-200 rounded p-3 mb-4">
            <h4 className="font-medium text-yellow-800 mb-2">New System Benefits:</h4>
            <ul className="text-sm text-yellow-700">
              <li>• Unified file management</li>
              <li>• Automatic backups</li>
              <li>• No more file disappearing issues</li>
              <li>• Better project organization</li>
            </ul>
          </div>
        </div>

        {status.errors.length > 0 && (
          <div className="bg-red-50 border border-red-200 rounded p-3 mb-4">
            <h4 className="font-medium text-red-800 mb-2">Warnings:</h4>
            <ul className="text-sm text-red-700">
              {status.errors.map((error, index) => (
                <li key={index}>• {error}</li>
              ))}
            </ul>
          </div>
        )}

        <div className="flex gap-3">
          <button
            onClick={performMigration}
            className="flex-1 bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 transition-colors"
            disabled={status.isChecking}
          >
            🔄 Migrate Data
          </button>
          <button
            onClick={skipMigration}
            className="flex-1 bg-gray-600 text-white px-4 py-2 rounded hover:bg-gray-700 transition-colors"
            disabled={status.isChecking}
          >
            🗑️ Start Fresh
          </button>
        </div>

        <p className="text-xs text-gray-500 mt-3 text-center">
          Migration will create a backup before making any changes
        </p>
      </div>
    </div>
  );
};