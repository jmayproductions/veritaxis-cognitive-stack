using UnityEngine;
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
}