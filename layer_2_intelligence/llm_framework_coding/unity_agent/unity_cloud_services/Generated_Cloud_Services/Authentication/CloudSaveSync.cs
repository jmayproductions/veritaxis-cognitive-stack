using UnityEngine;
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
}