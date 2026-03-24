using UnityEngine;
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
}