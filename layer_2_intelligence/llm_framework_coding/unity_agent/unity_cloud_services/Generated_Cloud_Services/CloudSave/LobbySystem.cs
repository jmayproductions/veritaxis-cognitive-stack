using UnityEngine;
using System;
using System.Collections.Generic;

namespace CloudServices.CloudSave
{
    [Serializable]
    public class Lobby
    {
        public string lobbyId;
        public string hostId;
        public List<string> playerIds = new List<string>();
        public int maxPlayers = 4;
    }

    public class LobbySystem : MonoBehaviour
    {
        private Lobby currentLobby;

        public Lobby CreateLobby(int maxPlayers)
        {
            currentLobby = new Lobby {
                lobbyId = Guid.NewGuid().ToString(),
                maxPlayers = maxPlayers
            };
            Debug.Log($"[Lobby] Created: {currentLobby.lobbyId}");
            return currentLobby;
        }

        public void JoinLobby(string lobbyId)
        {
            Debug.Log($"[Lobby] Joined: {lobbyId}");
        }

        public void LeaveLobby()
        {
            currentLobby = null;
            Debug.Log("[Lobby] Left lobby");
        }
    }
}