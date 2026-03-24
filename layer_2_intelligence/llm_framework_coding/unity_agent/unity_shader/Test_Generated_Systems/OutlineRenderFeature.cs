using UnityEngine;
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
