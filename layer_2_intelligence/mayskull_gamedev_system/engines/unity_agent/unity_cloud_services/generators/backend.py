"""Backend Generator - Module #197"""
from pathlib import Path
from typing import Dict

class BackendGenerator:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir / "Backend"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_all(self) -> Dict[str, Path]:
        return {
            "CloudConfig": self._gen("CloudConfig.cs", """using UnityEngine;
using System;
using System.Collections.Generic;

namespace CloudServices.Backend
{
    [Serializable]
    public class CloudConfig
    {
        public string apiUrl = "https://api.example.com";
        public string apiKey = "";
        public int timeout = 30;
        public Dictionary<string, string> customHeaders = new Dictionary<string, string>();

        public static CloudConfig Load()
        {
            return JsonUtility.FromJson<CloudConfig>(PlayerPrefs.GetString("CloudConfig", "{}"));
        }

        public void Save()
        {
            PlayerPrefs.SetString("CloudConfig", JsonUtility.ToJson(this));
        }
    }
}"""),
            "ServerBrowser": self._gen("ServerBrowser.cs", """using UnityEngine;
using System;
using System.Collections.Generic;

namespace CloudServices.Backend
{
    [Serializable]
    public class ServerInfo
    {
        public string serverId;
        public string serverName;
        public int currentPlayers;
        public int maxPlayers;
        public int ping;
    }

    public class ServerBrowser : MonoBehaviour
    {
        private List<ServerInfo> availableServers = new List<ServerInfo>();

        public void RefreshServerList()
        {
            availableServers.Clear();
            Debug.Log("[ServerBrowser] Refreshing server list...");
        }

        public List<ServerInfo> GetServers()
        {
            return availableServers;
        }

        public void JoinServer(string serverId)
        {
            Debug.Log($"[ServerBrowser] Joining server: {serverId}");
        }
    }
}"""),
            "PlayerStats": self._gen("PlayerStats.cs", """using UnityEngine;
using System;
using System.Collections.Generic;

namespace CloudServices.Backend
{
    [Serializable]
    public class PlayerStats
    {
        public string playerId;
        public int kills;
        public int deaths;
        public int wins;
        public int losses;
        public Dictionary<string, int> achievements = new Dictionary<string, int>();

        public float KDRatio => deaths > 0 ? (float)kills / deaths : kills;
        public float WinRate => (wins + losses) > 0 ? (float)wins / (wins + losses) : 0f;
    }

    public class PlayerStatsManager : MonoBehaviour
    {
        private PlayerStats currentStats;

        public void IncrementStat(string statName)
        {
            Debug.Log($"[PlayerStats] Incremented {statName}");
        }

        public PlayerStats GetStats()
        {
            return currentStats;
        }
    }
}""")
        }
    
    def _gen(self, name: str, code: str) -> Path:
        path = self.output_dir / name
        path.write_text(code, encoding='utf-8')
        return path
