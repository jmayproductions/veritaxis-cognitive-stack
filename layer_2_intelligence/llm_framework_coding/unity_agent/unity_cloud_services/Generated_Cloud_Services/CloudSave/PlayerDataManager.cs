using UnityEngine;
using System;
using System.Collections.Generic;

namespace CloudServices.CloudSave
{
    [Serializable]
    public class PlayerData
    {
        public string playerId;
        public int level;
        public int experience;
        public Dictionary<string, int> inventory = new Dictionary<string, int>();
    }

    public class PlayerDataManager : MonoBehaviour
    {
        private static PlayerDataManager instance;
        public static PlayerDataManager Instance {
            get {
                if (instance == null) {
                    var go = new GameObject("PlayerDataManager");
                    instance = go.AddComponent<PlayerDataManager>();
                    DontDestroyOnLoad(go);
                }
                return instance;
            }
        }

        private PlayerData currentPlayerData;

        public PlayerData GetPlayerData() => currentPlayerData;

        public void SetPlayerData(PlayerData data)
        {
            currentPlayerData = data;
        }

        public void UpdateLevel(int newLevel)
        {
            if (currentPlayerData != null)
            {
                currentPlayerData.level = newLevel;
                Save();
            }
        }

        public void Save()
        {
            // Save to cloud
            Debug.Log("[PlayerData] Saving to cloud...");
        }
    }
}