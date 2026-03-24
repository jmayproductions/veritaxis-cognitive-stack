using UnityEngine;
using System;

namespace CloudServices.Matchmaking
{
    public class BackendConnector : MonoBehaviour
    {
        [SerializeField] private string apiUrl = "https://api.example.com";
        private bool isConnected;

        public void Connect()
        {
            isConnected = true;
            Debug.Log($"[Backend] Connected to {apiUrl}");
        }

        public void Disconnect()
        {
            isConnected = false;
            Debug.Log("[Backend] Disconnected");
        }
    }
}