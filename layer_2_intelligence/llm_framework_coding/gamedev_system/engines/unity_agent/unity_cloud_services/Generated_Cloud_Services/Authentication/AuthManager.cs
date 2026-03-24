using UnityEngine;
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
}