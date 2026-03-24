using UnityEngine;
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
}