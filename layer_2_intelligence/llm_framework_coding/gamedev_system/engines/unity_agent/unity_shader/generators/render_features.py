"""
Render Feature Generator - Module #184
Generates custom render pipeline features and passes
"""

class RenderFeatureGenerator:
    """Generates Unity render pipeline features"""
    
    @staticmethod
    def generate_custom_render_feature():
        """Generate custom render feature template"""
        return '''using UnityEngine;
using UnityEngine.Rendering;
#if UNITY_2019_3_OR_NEWER && UNITY_PIPELINE_URP
using UnityEngine.Rendering.Universal;
#endif

/// <summary>
/// Custom render feature for URP (Universal Render Pipeline)
/// Template for creating custom rendering effects
/// </summary>
#if UNITY_2019_3_OR_NEWER && UNITY_PIPELINE_URP
public class CustomRenderFeature : ScriptableRendererFeature
{
    [System.Serializable]
    public class Settings
    {
        public RenderPassEvent renderPassEvent = RenderPassEvent.AfterRenderingTransparents;
        public Material effectMaterial;
        public int materialPassIndex = 0;
        public LayerMask layerMask = -1;
    }

    public Settings settings = new Settings();
    private CustomRenderPass renderPass;

    public override void Create()
    {
        renderPass = new CustomRenderPass(settings);
    }

    public override void AddRenderPasses(ScriptableRenderer renderer, ref RenderingData renderingData)
    {
        if (settings.effectMaterial == null)
        {
            Debug.LogWarning("Effect material is null");
            return;
        }

        renderer.EnqueuePass(renderPass);
    }

    class CustomRenderPass : ScriptableRenderPass
    {
        private Settings settings;
        private RenderTargetIdentifier source;
        private RenderTargetHandle tempTexture;

        public CustomRenderPass(Settings settings)
        {
            this.settings = settings;
            this.renderPassEvent = settings.renderPassEvent;
            tempTexture.Init("_TempTexture");
        }

        public override void Execute(ScriptableRenderContext context, ref RenderingData renderingData)
        {
            if (settings.effectMaterial == null) return;

            CommandBuffer cmd = CommandBufferPool.Get("CustomRenderPass");

            RenderTextureDescriptor descriptor = renderingData.cameraData.cameraTargetDescriptor;
            descriptor.depthBufferBits = 0;

            // Get source
            source = renderingData.cameraData.renderer.cameraColorTarget;

            // Get temporary render texture
            cmd.GetTemporaryRT(tempTexture.id, descriptor);

            // Blit with effect material
            cmd.Blit(source, tempTexture.Identifier(), settings.effectMaterial, settings.materialPassIndex);
            cmd.Blit(tempTexture.Identifier(), source);

            context.ExecuteCommandBuffer(cmd);
            CommandBufferPool.Release(cmd);
        }

        public override void FrameCleanup(CommandBuffer cmd)
        {
            cmd.ReleaseTemporaryRT(tempTexture.id);
        }
    }
}
#else
public class CustomRenderFeature : MonoBehaviour
{
    private void Awake()
    {
        Debug.LogWarning("CustomRenderFeature requires URP (Universal Render Pipeline)");
    }
}
#endif
'''

    @staticmethod
    def generate_outline_render_feature():
        """Generate outline render feature"""
        return '''using UnityEngine;
using UnityEngine.Rendering;
#if UNITY_2019_3_OR_NEWER && UNITY_PIPELINE_URP
using UnityEngine.Rendering.Universal;
#endif

/// <summary>
/// Outline render feature for URP
/// Renders object outlines using edge detection or stencil buffer
/// </summary>
#if UNITY_2019_3_OR_NEWER && UNITY_PIPELINE_URP
public class OutlineRenderFeature : ScriptableRendererFeature
{
    [System.Serializable]
    public class Settings
    {
        public RenderPassEvent renderPassEvent = RenderPassEvent.AfterRenderingTransparents;
        public Material outlineMaterial;
        public Color outlineColor = Color.white;
        [Range(1, 10)] public float outlineWidth = 2f;
        public LayerMask outlineLayerMask = -1;
    }

    public Settings settings = new Settings();
    private OutlineRenderPass outlinePass;

    public override void Create()
    {
        outlinePass = new OutlineRenderPass(settings);
    }

    public override void AddRenderPasses(ScriptableRenderer renderer, ref RenderingData renderingData)
    {
        if (settings.outlineMaterial == null) return;
        renderer.EnqueuePass(outlinePass);
    }

    class OutlineRenderPass : ScriptableRenderPass
    {
        private Settings settings;
        private RenderTargetHandle tempTexture;
        private RenderTargetHandle outlineTexture;

        public OutlineRenderPass(Settings settings)
        {
            this.settings = settings;
            this.renderPassEvent = settings.renderPassEvent;
            tempTexture.Init("_TempOutlineTexture");
            outlineTexture.Init("_OutlineTexture");
        }

        public override void Execute(ScriptableRenderContext context, ref RenderingData renderingData)
        {
            if (settings.outlineMaterial == null) return;

            CommandBuffer cmd = CommandBufferPool.Get("OutlinePass");

            // Set material properties
            settings.outlineMaterial.SetColor("_OutlineColor", settings.outlineColor);
            settings.outlineMaterial.SetFloat("_OutlineWidth", settings.outlineWidth);

            RenderTextureDescriptor descriptor = renderingData.cameraData.cameraTargetDescriptor;
            descriptor.depthBufferBits = 0;

            RenderTargetIdentifier source = renderingData.cameraData.renderer.cameraColorTarget;

            // Get temporary textures
            cmd.GetTemporaryRT(tempTexture.id, descriptor);
            cmd.GetTemporaryRT(outlineTexture.id, descriptor);

            // Render outline
            cmd.Blit(source, outlineTexture.Identifier(), settings.outlineMaterial, 0);
            cmd.Blit(outlineTexture.Identifier(), source);

            context.ExecuteCommandBuffer(cmd);
            CommandBufferPool.Release(cmd);
        }

        public override void FrameCleanup(CommandBuffer cmd)
        {
            cmd.ReleaseTemporaryRT(tempTexture.id);
            cmd.ReleaseTemporaryRT(outlineTexture.id);
        }
    }
}
#else
public class OutlineRenderFeature : MonoBehaviour
{
    private void Awake()
    {
        Debug.LogWarning("OutlineRenderFeature requires URP");
    }
}
#endif
'''

    @staticmethod
    def generate_toon_render_feature():
        """Generate toon shading render feature"""
        return '''using UnityEngine;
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
'''

    @staticmethod
    def generate_all():
        """Generate all render feature systems"""
        return {
            'CustomRenderFeature.cs': RenderFeatureGenerator.generate_custom_render_feature(),
            'OutlineRenderFeature.cs': RenderFeatureGenerator.generate_outline_render_feature(),
            'ToonRenderFeature.cs': RenderFeatureGenerator.generate_toon_render_feature(),
        }
