using UnityEngine;
using System;
using System.Collections.Generic;

namespace CloudServices.Backend
{
    [Serializable]
    public class CloudConfig
    {
        public string apiUrl = "https://api.example.com";
        public string apiKey = "";
        public int timeout = 30;
        public Dictionary<string, string> customHeaders = new Dictionary<string, string>();

        public static CloudConfig Load()
        {
            return JsonUtility.FromJson<CloudConfig>(PlayerPrefs.GetString("CloudConfig", "{}"));
        }

        public void Save()
        {
            PlayerPrefs.SetString("CloudConfig", JsonUtility.ToJson(this));
        }
    }
}