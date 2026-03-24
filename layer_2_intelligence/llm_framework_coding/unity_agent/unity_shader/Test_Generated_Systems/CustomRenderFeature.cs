using UnityEngine;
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
