using UnityEngine;
using UnityEngine.Rendering;
#if UNITY_2019_3_OR_NEWER && UNITY_PIPELINE_URP
using UnityEngine.Rendering.Universal;
#endif

/// <summary>
/// Toon/Cel-shading render feature for URP
/// Implements cel-shaded lighting with outline support
/// </summary>
#if UNITY_2019_3_OR_NEWER && UNITY_PIPELINE_URP
public class ToonRenderFeature : ScriptableRendererFeature
{
    [System.Serializable]
    public class Settings
    {
        public RenderPassEvent renderPassEvent = RenderPassEvent.BeforeRenderingOpaques;
        public Material toonMaterial;
        [Range(2, 10)] public int celShadingBands = 4;
        public Color shadowColor = new Color(0.3f, 0.3f, 0.4f);
        public Color highlightColor = Color.white;
        [Range(0, 1)] public float shadowThreshold = 0.5f;
        public bool enableOutline = true;
        public float outlineWidth = 2f;
        public Color outlineColor = Color.black;
    }

    public Settings settings = new Settings();
    private ToonRenderPass toonPass;

    public override void Create()
    {
        toonPass = new ToonRenderPass(settings);
    }

    public override void AddRenderPasses(ScriptableRenderer renderer, ref RenderingData renderingData)
    {
        if (settings.toonMaterial == null) return;
        renderer.EnqueuePass(toonPass);
    }

    class ToonRenderPass : ScriptableRenderPass
    {
        private Settings settings;

        public ToonRenderPass(Settings settings)
        {
            this.settings = settings;
            this.renderPassEvent = settings.renderPassEvent;
        }

        public override void Execute(ScriptableRenderContext context, ref RenderingData renderingData)
        {
            if (settings.toonMaterial == null) return;

            CommandBuffer cmd = CommandBufferPool.Get("ToonPass");

            // Set shader properties
            settings.toonMaterial.SetInt("_CelBands", settings.celShadingBands);
            settings.toonMaterial.SetColor("_ShadowColor", settings.shadowColor);
            settings.toonMaterial.SetColor("_HighlightColor", settings.highlightColor);
            settings.toonMaterial.SetFloat("_ShadowThreshold", settings.shadowThreshold);

            if (settings.enableOutline)
            {
                settings.toonMaterial.EnableKeyword("_OUTLINE_ON");
                settings.toonMaterial.SetFloat("_OutlineWidth", settings.outlineWidth);
                settings.toonMaterial.SetColor("_OutlineColor", settings.outlineColor);
            }
            else
            {
                settings.toonMaterial.DisableKeyword("_OUTLINE_ON");
            }

            context.ExecuteCommandBuffer(cmd);
            CommandBufferPool.Release(cmd);
        }
    }
}
#else
public class ToonRenderFeature : MonoBehaviour
{
    private void Awake()
    {
        Debug.LogWarning("ToonRenderFeature requires URP");
    }
}
#endif
