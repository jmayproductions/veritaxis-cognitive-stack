import React, { useState, useEffect } from 'react';

const LocalStorageDebugger: React.FC = () => {
  const [storageData, setStorageData] = useState<{[key: string]: string}>({});
  const [isOpen, setIsOpen] = useState(false);

  const scanStorage = () => {
    const data: {[key: string]: string} = {};
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i);
      if (key) {
        const value = localStorage.getItem(key);
        data[key] = value ? `${value.substring(0, 100)}...` : 'null';
      }
    }
    setStorageData(data);
  };

  useEffect(() => {
    if (isOpen) {
      scanStorage();
    }
  }, [isOpen]);

  if (!isOpen) {
    return (
      <button
        onClick={() => setIsOpen(true)}
        className="fixed bottom-4 right-20 px-3 py-2 bg-purple-500 text-white rounded-lg shadow-lg hover:bg-purple-600 text-sm font-medium z-40"
        title="Debug localStorage"
      >
        🐛 Debug Storage
      </button>
    );
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        <div className="p-4 border-b border-gray-200 flex items-center justify-between">
          <h2 className="text-xl font-bold">LocalStorage Debugger</h2>
          <button
            onClick={() => setIsOpen(false)}
            className="text-gray-400 hover:text-gray-600"
          >
            ✕
          </button>
        </div>
        
        <div className="p-4">
          <div className="mb-4">
            <button
              onClick={scanStorage}
              className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
            >
              🔄 Refresh Storage
            </button>
            <span className="ml-4 text-gray-600">
              Found {Object.keys(storageData).length} keys
            </span>
          </div>

          <div className="space-y-3">
            {Object.entries(storageData).map(([key, value]) => (
              <div key={key} className="border border-gray-200 rounded p-3">
                <div className="flex items-center justify-between mb-2">
                  <h3 className="font-medium text-gray-900">{key}</h3>
                  <div className="space-x-2">
                    <button
                      onClick={() => {
                        const fullValue = localStorage.getItem(key);
                        if (fullValue) {
                          navigator.clipboard.writeText(fullValue);
                          alert('Copied to clipboard!');
                        }
                      }}
                      className="px-2 py-1 text-xs bg-blue-100 text-blue-700 rounded hover:bg-blue-200"
                    >
                      Copy
                    </button>
                    <button
                      onClick={() => {
                        const fullValue = localStorage.getItem(key);
                        if (fullValue) {
                          try {
                            const parsed = JSON.parse(fullValue);
                            const formatted = JSON.stringify(parsed, null, 2);
                            const newWindow = window.open();
                            if (newWindow) {
                              newWindow.document.write(`
                                <html>
                                  <head><title>Storage Data: ${key}</title></head>
                                  <body style="font-family: monospace; padding: 20px;">
                                    <h2>Storage Key: ${key}</h2>
                                    <pre style="background: #f5f5f5; padding: 15px; border-radius: 5px; overflow: auto;">${formatted}</pre>
                                  </body>
                                </html>
                              `);
                            }
                          } catch (e) {
                            alert('Error parsing JSON data');
                          }
                        }
                      }}
                      className="px-2 py-1 text-xs bg-green-100 text-green-700 rounded hover:bg-green-200"
                    >
                      View
                    </button>
                    {key === 'mindforge-unified.backups' && (
                      <button
                        onClick={() => {
                          const backupData = localStorage.getItem('mindforge-unified.backups');
                          if (backupData) {
                            try {
                              const parsed = JSON.parse(backupData);
                              console.log('🗂️ Backup data structure:', parsed);
                              alert(`Found ${Object.keys(parsed).length} backup entries. Check console for details.`);
                            } catch (e) {
                              alert('Error parsing backup data');
                            }
                          }
                        }}
                        className="px-2 py-1 text-xs bg-orange-100 text-orange-700 rounded hover:bg-orange-200"
                      >
                        Analyze Backups
                      </button>
                    )}
                  </div>
                </div>
                <div className="text-sm text-gray-600 font-mono bg-gray-50 p-2 rounded">
                  {value}
                </div>
              </div>
            ))}
          </div>

          {Object.keys(storageData).length === 0 && (
            <div className="text-center py-8 text-gray-500">
              No data found in localStorage
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default LocalStorageDebugger;