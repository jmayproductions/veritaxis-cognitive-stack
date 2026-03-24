using UnityEngine;
using System;

namespace CloudServices.Matchmaking
{
    public class WebSocketClient : MonoBehaviour
    {
        private bool isConnected;

        public void Connect(string url)
        {
            isConnected = true;
            Debug.Log($"[WebSocket] Connected to {url}");
        }

        public void Send(string message)
        {
            if (isConnected)
            {
                Debug.Log($"[WebSocket] Sent: {message}");
            }
        }

        public void Disconnect()
        {
            isConnected = false;
            Debug.Log("[WebSocket] Disconnected");
        }
    }
}