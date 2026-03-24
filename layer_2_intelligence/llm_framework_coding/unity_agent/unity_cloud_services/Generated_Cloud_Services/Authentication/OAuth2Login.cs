using UnityEngine;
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
}