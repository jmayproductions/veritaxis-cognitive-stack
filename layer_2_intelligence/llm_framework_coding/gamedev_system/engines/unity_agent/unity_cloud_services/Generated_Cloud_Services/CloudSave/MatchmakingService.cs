using UnityEngine;
using System;
using System.Collections;

namespace CloudServices.CloudSave
{
    public class MatchmakingService : MonoBehaviour
    {
        public IEnumerator FindMatch(Action<string> onMatchFound)
        {
            Debug.Log("[Matchmaking] Searching for match...");
            yield return new WaitForSeconds(2f);
            onMatchFound?.Invoke("match_12345");
        }

        public void CancelMatchmaking()
        {
            Debug.Log("[Matchmaking] Cancelled");
        }
    }
}