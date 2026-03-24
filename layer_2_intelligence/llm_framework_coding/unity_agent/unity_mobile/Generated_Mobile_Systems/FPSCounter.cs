using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// FPS counter with color-coded performance indicators
/// </summary>
public class FPSCounter : MonoBehaviour
{
    [Header("References")]
    public Text fpsText;
    
    [Header("Settings")]
    public float updateInterval = 0.5f;
    public bool showMinMax = true;
    
    [Header("Color Thresholds")]
    public int goodFPS = 55;
    public int okFPS = 30;
    public Color goodColor = Color.green;
    public Color okColor = Color.yellow;
    public Color badColor = Color.red;
    
    private float accum = 0f;
    private int frames = 0;
    private float timeleft;
    private float fps;
    private float minFPS = float.MaxValue;
    private float maxFPS = 0f;
    
    void Start()
    {
        timeleft = updateInterval;
        
        if (fpsText == null)
        {
            fpsText = GetComponent<Text>();
        }
    }
    
    void Update()
    {
        timeleft -= Time.deltaTime;
        accum += Time.timeScale / Time.deltaTime;
        frames++;
        
        if (timeleft <= 0.0f)
        {
            fps = accum / frames;
            
            // Track min/max
            if (fps < minFPS) minFPS = fps;
            if (fps > maxFPS) maxFPS = fps;
            
            UpdateDisplay();
            
            timeleft = updateInterval;
            accum = 0.0f;
            frames = 0;
        }
    }
    
    void UpdateDisplay()
    {
        if (fpsText == null) return;
        
        string text = $"FPS: {fps:F0}";
        
        if (showMinMax)
        {
            text += $"\nMin: {minFPS:F0} | Max: {maxFPS:F0}";
        }
        
        fpsText.text = text;
        
        // Color code based on performance
        if (fps >= goodFPS)
            fpsText.color = goodColor;
        else if (fps >= okFPS)
            fpsText.color = okColor;
        else
            fpsText.color = badColor;
    }
    
    public void ResetMinMax()
    {
        minFPS = float.MaxValue;
        maxFPS = 0f;
    }
    
    public float GetCurrentFPS()
    {
        return fps;
    }
}
