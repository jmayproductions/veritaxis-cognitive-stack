"""Authentication Generator - Module #197"""
from pathlib import Path
from typing import Dict

class AuthenticationGenerator:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir / "Authentication"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_all(self) -> Dict[str, Path]:
        return {
            "AuthManager": self._gen("AuthManager.cs", """using UnityEngine;
using System;
using UnityEngine.Networking;
using System.Collections;

namespace CloudServices.Authentication
{
    public class AuthManager : MonoBehaviour
    {
        private static AuthManager instance;
        public static AuthManager Instance {
            get {
                if (instance == null) {
                    var go = new GameObject("AuthManager");
                    instance = go.AddComponent<AuthManager>();
                    DontDestroyOnLoad(go);
                }
                return instance;
            }
        }

        public string UserId { get; private set; }
        public string AccessToken { get; private set; }
        public bool IsAuthenticated { get; private set; }

        public event Action<bool> OnAuthStateChanged;

        public IEnumerator Login(string username, string password, Action<bool> callback)
        {
            var form = new WWWForm();
            form.AddField("username", username);
            form.AddField("password", password);

            using (UnityWebRequest www = UnityWebRequest.Post("https://api.example.com/auth/login", form))
            {
                yield return www.SendWebRequest();

                if (www.result == UnityWebRequest.Result.Success)
                {
                    var response = JsonUtility.FromJson<LoginResponse>(www.downloadHandler.text);
                    AccessToken = response.token;
                    UserId = response.userId;
                    IsAuthenticated = true;
                    OnAuthStateChanged?.Invoke(true);
                    callback?.Invoke(true);
                }
                else
                {
                    Debug.LogError($"Login failed: {www.error}");
                    callback?.Invoke(false);
                }
            }
        }

        public void Logout()
        {
            AccessToken = null;
            UserId = null;
            IsAuthenticated = false;
            OnAuthStateChanged?.Invoke(false);
        }

        [Serializable]
        private class LoginResponse
        {
            public string token;
            public string userId;
        }
    }
}"""),
            "OAuth2Login": self._gen("OAuth2Login.cs", """using UnityEngine;
using System;

namespace CloudServices.Authentication
{
    public class OAuth2Login : MonoBehaviour
    {
        [SerializeField] private string clientId = "your_client_id";
        [SerializeField] private string redirectUri = "http://localhost:8080/callback";

        public void LoginWithGoogle()
        {
            var authUrl = $"https://accounts.google.com/o/oauth2/v2/auth?client_id={clientId}&redirect_uri={redirectUri}&response_type=code&scope=email profile";
            Application.OpenURL(authUrl);
        }

        public void LoginWithFacebook()
        {
            Debug.Log("[OAuth2] Facebook login initiated");
        }

        public void HandleCallback(string code)
        {
            Debug.Log($"[OAuth2] Received authorization code: {code}");
        }
    }
}"""),
            "CloudSaveSync": self._gen("CloudSaveSync.cs", """using UnityEngine;
using System;
using System.Collections;
using UnityEngine.Networking;

namespace CloudServices.Authentication
{
    public class CloudSaveSync : MonoBehaviour
    {
        public IEnumerator UploadSave(string saveData, Action<bool> callback)
        {
            var form = new WWWForm();
            form.AddField("data", saveData);
            form.AddField("userId", AuthManager.Instance.UserId);

            using (UnityWebRequest www = UnityWebRequest.Post("https://api.example.com/saves/upload", form))
            {
                www.SetRequestHeader("Authorization", $"Bearer {AuthManager.Instance.AccessToken}");
                yield return www.SendWebRequest();

                callback?.Invoke(www.result == UnityWebRequest.Result.Success);
            }
        }

        public IEnumerator DownloadSave(Action<string> callback)
        {
            using (UnityWebRequest www = UnityWebRequest.Get($"https://api.example.com/saves/{AuthManager.Instance.UserId}"))
            {
                www.SetRequestHeader("Authorization", $"Bearer {AuthManager.Instance.AccessToken}");
                yield return www.SendWebRequest();

                if (www.result == UnityWebRequest.Result.Success)
                {
                    callback?.Invoke(www.downloadHandler.text);
                }
            }
        }
    }
}""")
        }
    
    def _gen(self, name: str, code: str) -> Path:
        path = self.output_dir / name
        path.write_text(code, encoding='utf-8')
        return path
