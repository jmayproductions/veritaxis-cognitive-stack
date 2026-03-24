"""Matchmaking Generator - Module #197"""
from pathlib import Path
from typing import Dict

class MatchmakingGenerator:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir / "Matchmaking"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_all(self) -> Dict[str, Path]:
        return {
            "BackendConnector": self._gen("BackendConnector.cs", """using UnityEngine;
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
}"""),
            "RESTClient": self._gen("RESTClient.cs", """using UnityEngine;
using System;
using System.Collections;
using UnityEngine.Networking;

namespace CloudServices.Matchmaking
{
    public class RESTClient : MonoBehaviour
    {
        public IEnumerator Get(string endpoint, Action<string> callback)
        {
            using (UnityWebRequest www = UnityWebRequest.Get(endpoint))
            {
                yield return www.SendWebRequest();
                if (www.result == UnityWebRequest.Result.Success)
                {
                    callback?.Invoke(www.downloadHandler.text);
                }
            }
        }

        public IEnumerator Post(string endpoint, string jsonData, Action<string> callback)
        {
            using (UnityWebRequest www = UnityWebRequest.Post(endpoint, jsonData))
            {
                www.SetRequestHeader("Content-Type", "application/json");
                yield return www.SendWebRequest();
                if (www.result == UnityWebRequest.Result.Success)
                {
                    callback?.Invoke(www.downloadHandler.text);
                }
            }
        }
    }
}"""),
            "WebSocketClient": self._gen("WebSocketClient.cs", """using UnityEngine;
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
}""")
        }
    
    def _gen(self, name: str, code: str) -> Path:
        path = self.output_dir / name
        path.write_text(code, encoding='utf-8')
        return path
