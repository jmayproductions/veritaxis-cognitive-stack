using UnityEngine;

/// <summary>
/// Adapter pattern for legacy systems
/// </summary>
public interface IModernAudioSystem
{
    void PlaySound(string soundName, float volume);
    void StopSound(string soundName);
    void SetMasterVolume(float volume);
}

/// <summary>
/// Legacy audio system
/// </summary>
public class LegacyAudioSystem
{
    public void Play(int soundID)
    {
        Debug.Log($"Legacy: Playing sound {soundID}");
    }
    
    public void Stop(int soundID)
    {
        Debug.Log($"Legacy: Stopping sound {soundID}");
    }
    
    public void ChangeVolume(int volumeLevel)
    {
        Debug.Log($"Legacy: Volume set to {volumeLevel}");
    }
}

/// <summary>
/// Adapter for legacy audio system
/// </summary>
public class AudioSystemAdapter : IModernAudioSystem
{
    private LegacyAudioSystem legacySystem;
    private System.Collections.Generic.Dictionary<string, int> soundMapping;
    
    public AudioSystemAdapter()
    {
        legacySystem = new LegacyAudioSystem();
        soundMapping = new System.Collections.Generic.Dictionary<string, int>
        {
            { "Explosion", 1 },
            { "Gunshot", 2 },
            { "Music", 3 }
        };
    }
    
    public void PlaySound(string soundName, float volume)
    {
        if (soundMapping.ContainsKey(soundName))
        {
            int soundID = soundMapping[soundName];
            legacySystem.Play(soundID);
        }
    }
    
    public void StopSound(string soundName)
    {
        if (soundMapping.ContainsKey(soundName))
        {
            int soundID = soundMapping[soundName];
            legacySystem.Stop(soundID);
        }
    }
    
    public void SetMasterVolume(float volume)
    {
        int volumeLevel = Mathf.RoundToInt(volume * 100);
        legacySystem.ChangeVolume(volumeLevel);
    }
}

/// <summary>
/// Example Usage
/// </summary>
public class AudioManager : MonoBehaviour
{
    private IModernAudioSystem audioSystem;
    
    void Start()
    {
        audioSystem = new AudioSystemAdapter();
        audioSystem.PlaySound("Explosion", 0.8f);
    }
}
