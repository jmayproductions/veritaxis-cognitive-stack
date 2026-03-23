"""
Unity Particle & VFX Intelligence - VFX & Trail System Generators
Module #171

Generates Unity C# code for VFX and trail systems:
- Trail renderer controller
- Line renderer effects
- Beam/laser effects
- Ribbon effects
"""


class VFXTrailSystemGenerator:
    """Generate Unity C# code for VFX and trail systems"""
    
    def __init__(self):
        self.namespace = "Game.VFX"
    
    def generate_trail_controller(self) -> str:
        """
        Generate TrailController
        
        Features:
        - TrailRenderer control
        - Dynamic trail properties
        - Trail fading
        - Multi-trail support
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.VFX
{
    /// <summary>
    /// Advanced trail renderer controller
    /// </summary>
    [RequireComponent(typeof(TrailRenderer))]
    public class TrailController : MonoBehaviour
    {
        [Header("Trail Settings")]
        [SerializeField] private bool emitOnStart = true;
        [SerializeField] private float trailTime = 1f;
        [SerializeField] private float startWidth = 0.5f;
        [SerializeField] private float endWidth = 0.1f;
        
        [Header("Color")]
        [SerializeField] private Gradient colorGradient;
        [SerializeField] private bool fadeOverLifetime = true;
        
        [Header("Material")]
        [SerializeField] private Material trailMaterial;
        [SerializeField] private float textureScale = 1f;
        
        [Header("Dynamic Properties")]
        [SerializeField] private bool velocityBasedWidth = false;
        [SerializeField] private float minVelocityWidth = 0.1f;
        [SerializeField] private float maxVelocityWidth = 1f;
        [SerializeField] private float velocityThreshold = 10f;
        
        private TrailRenderer trailRenderer;
        private Vector3 lastPosition;
        private float currentVelocity;
        private bool isEmitting = false;
        
        private void Awake()
        {
            trailRenderer = GetComponent<TrailRenderer>();
            SetupTrail();
        }
        
        private void Start()
        {
            lastPosition = transform.position;
            
            if (emitOnStart)
            {
                StartTrail();
            }
            else
            {
                StopTrail();
            }
        }
        
        private void SetupTrail()
        {
            trailRenderer.time = trailTime;
            trailRenderer.startWidth = startWidth;
            trailRenderer.endWidth = endWidth;
            
            if (trailMaterial != null)
            {
                trailRenderer.material = trailMaterial;
            }
            
            if (colorGradient != null)
            {
                trailRenderer.colorGradient = colorGradient;
            }
            
            trailRenderer.textureMode = TrailTextureMode.Stretch;
        }
        
        private void Update()
        {
            if (isEmitting && velocityBasedWidth)
            {
                UpdateVelocityBasedWidth();
            }
        }
        
        private void UpdateVelocityBasedWidth()
        {
            // Calculate velocity
            currentVelocity = (transform.position - lastPosition).magnitude / Time.deltaTime;
            lastPosition = transform.position;
            
            // Map velocity to width
            float t = Mathf.Clamp01(currentVelocity / velocityThreshold);
            float width = Mathf.Lerp(minVelocityWidth, maxVelocityWidth, t);
            
            trailRenderer.startWidth = width;
            trailRenderer.endWidth = width * (endWidth / startWidth);
        }
        
        /// <summary>
        /// Start emitting trail
        /// </summary>
        public void StartTrail()
        {
            isEmitting = true;
            trailRenderer.emitting = true;
            trailRenderer.Clear();
        }
        
        /// <summary>
        /// Stop emitting trail
        /// </summary>
        public void StopTrail()
        {
            isEmitting = false;
            trailRenderer.emitting = false;
        }
        
        /// <summary>
        /// Clear trail immediately
        /// </summary>
        public void ClearTrail()
        {
            trailRenderer.Clear();
        }
        
        /// <summary>
        /// Set trail color
        /// </summary>
        public void SetColor(Color color)
        {
            Gradient gradient = new Gradient();
            gradient.SetKeys(
                new GradientColorKey[] { new GradientColorKey(color, 0f), new GradientColorKey(color, 1f) },
                new GradientAlphaKey[] { new GradientAlphaKey(1f, 0f), new GradientAlphaKey(0f, 1f) }
            );
            trailRenderer.colorGradient = gradient;
        }
        
        /// <summary>
        /// Set trail width
        /// </summary>
        public void SetWidth(float start, float end)
        {
            trailRenderer.startWidth = start;
            trailRenderer.endWidth = end;
        }
        
        /// <summary>
        /// Set trail time
        /// </summary>
        public void SetTrailTime(float time)
        {
            trailRenderer.time = time;
        }
        
        /// <summary>
        /// Fade out trail
        /// </summary>
        public void FadeOut(float duration)
        {
            StartCoroutine(FadeOutCoroutine(duration));
        }
        
        private System.Collections.IEnumerator FadeOutCoroutine(float duration)
        {
            float elapsed = 0f;
            float originalTime = trailRenderer.time;
            
            while (elapsed < duration)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / duration;
                
                trailRenderer.time = Mathf.Lerp(originalTime, 0f, t);
                
                yield return null;
            }
            
            trailRenderer.time = 0f;
            trailRenderer.Clear();
        }
    }
}'''
    
    def generate_line_effect(self) -> str:
        """
        Generate LineEffect
        
        Features:
        - LineRenderer effects
        - Point-to-point lines
        - Animated lines
        - Wave effects
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.VFX
{
    /// <summary>
    /// Line renderer effect system
    /// </summary>
    [RequireComponent(typeof(LineRenderer))]
    public class LineEffect : MonoBehaviour
    {
        public enum LineAnimation
        {
            None,
            Wave,
            Pulse,
            Flow,
            Lightning
        }
        
        [Header("Line Points")]
        [SerializeField] private Transform startPoint;
        [SerializeField] private Transform endPoint;
        [SerializeField] private int lineSegments = 10;
        
        [Header("Line Properties")]
        [SerializeField] private float lineWidth = 0.1f;
        [SerializeField] private Gradient colorGradient;
        [SerializeField] private Material lineMaterial;
        
        [Header("Animation")]
        [SerializeField] private LineAnimation animationType = LineAnimation.None;
        [SerializeField] private float animationSpeed = 1f;
        [SerializeField] private float waveAmplitude = 0.5f;
        [SerializeField] private float waveFrequency = 2f;
        
        [Header("Lightning")]
        [SerializeField] private float lightningJitter = 0.3f;
        [SerializeField] private float lightningUpdateRate = 0.1f;
        
        private LineRenderer lineRenderer;
        private Vector3[] basePositions;
        private float animationTime = 0f;
        private float lightningTimer = 0f;
        
        private void Awake()
        {
            lineRenderer = GetComponent<LineRenderer>();
            SetupLine();
        }
        
        private void SetupLine()
        {
            lineRenderer.positionCount = lineSegments + 1;
            lineRenderer.startWidth = lineWidth;
            lineRenderer.endWidth = lineWidth;
            
            if (lineMaterial != null)
            {
                lineRenderer.material = lineMaterial;
            }
            
            if (colorGradient != null)
            {
                lineRenderer.colorGradient = colorGradient;
            }
            
            basePositions = new Vector3[lineSegments + 1];
        }
        
        private void Update()
        {
            UpdateLinePoints();
            
            if (animationType != LineAnimation.None)
            {
                AnimateLine();
            }
        }
        
        private void UpdateLinePoints()
        {
            if (startPoint == null || endPoint == null)
                return;
            
            Vector3 start = startPoint.position;
            Vector3 end = endPoint.position;
            
            // Calculate base positions
            for (int i = 0; i <= lineSegments; i++)
            {
                float t = i / (float)lineSegments;
                basePositions[i] = Vector3.Lerp(start, end, t);
            }
        }
        
        private void AnimateLine()
        {
            animationTime += Time.deltaTime * animationSpeed;
            
            switch (animationType)
            {
                case LineAnimation.Wave:
                    ApplyWaveAnimation();
                    break;
                    
                case LineAnimation.Pulse:
                    ApplyPulseAnimation();
                    break;
                    
                case LineAnimation.Flow:
                    ApplyFlowAnimation();
                    break;
                    
                case LineAnimation.Lightning:
                    ApplyLightningAnimation();
                    break;
            }
        }
        
        private void ApplyWaveAnimation()
        {
            Vector3 perpendicular = Vector3.Cross(
                (endPoint.position - startPoint.position).normalized,
                Vector3.up
            ).normalized;
            
            for (int i = 0; i <= lineSegments; i++)
            {
                float t = i / (float)lineSegments;
                float wave = Mathf.Sin(t * waveFrequency * Mathf.PI * 2f + animationTime) * waveAmplitude;
                
                Vector3 pos = basePositions[i] + perpendicular * wave;
                lineRenderer.SetPosition(i, pos);
            }
        }
        
        private void ApplyPulseAnimation()
        {
            float pulse = Mathf.Sin(animationTime * Mathf.PI * 2f) * 0.5f + 0.5f;
            float width = lineWidth * (0.5f + pulse * 0.5f);
            
            lineRenderer.startWidth = width;
            lineRenderer.endWidth = width;
            
            // Update positions
            for (int i = 0; i <= lineSegments; i++)
            {
                lineRenderer.SetPosition(i, basePositions[i]);
            }
        }
        
        private void ApplyFlowAnimation()
        {
            // Animate texture offset
            if (lineMaterial != null)
            {
                float offset = animationTime % 1f;
                lineMaterial.SetTextureOffset("_MainTex", new Vector2(offset, 0f));
            }
            
            // Update positions
            for (int i = 0; i <= lineSegments; i++)
            {
                lineRenderer.SetPosition(i, basePositions[i]);
            }
        }
        
        private void ApplyLightningAnimation()
        {
            lightningTimer += Time.deltaTime;
            
            if (lightningTimer >= lightningUpdateRate)
            {
                lightningTimer = 0f;
                
                Vector3 perpendicular = Vector3.Cross(
                    (endPoint.position - startPoint.position).normalized,
                    Vector3.up
                ).normalized;
                
                for (int i = 1; i < lineSegments; i++)
                {
                    float jitter = Random.Range(-lightningJitter, lightningJitter);
                    Vector3 pos = basePositions[i] + perpendicular * jitter;
                    lineRenderer.SetPosition(i, pos);
                }
                
                // Keep start and end fixed
                lineRenderer.SetPosition(0, basePositions[0]);
                lineRenderer.SetPosition(lineSegments, basePositions[lineSegments]);
            }
        }
        
        /// <summary>
        /// Set line endpoints
        /// </summary>
        public void SetEndpoints(Vector3 start, Vector3 end)
        {
            if (startPoint == null)
            {
                GameObject startObj = new GameObject("LineStart");
                startPoint = startObj.transform;
                startPoint.SetParent(transform);
            }
            
            if (endPoint == null)
            {
                GameObject endObj = new GameObject("LineEnd");
                endPoint = endObj.transform;
                endPoint.SetParent(transform);
            }
            
            startPoint.position = start;
            endPoint.position = end;
        }
        
        /// <summary>
        /// Set line color
        /// </summary>
        public void SetColor(Color color)
        {
            Gradient gradient = new Gradient();
            gradient.SetKeys(
                new GradientColorKey[] { new GradientColorKey(color, 0f), new GradientColorKey(color, 1f) },
                new GradientAlphaKey[] { new GradientAlphaKey(1f, 0f), new GradientAlphaKey(1f, 1f) }
            );
            lineRenderer.colorGradient = gradient;
        }
        
        /// <summary>
        /// Set line width
        /// </summary>
        public void SetWidth(float width)
        {
            lineWidth = width;
            lineRenderer.startWidth = width;
            lineRenderer.endWidth = width;
        }
    }
}'''
    
    def generate_beam_effect(self) -> str:
        """
        Generate BeamEffect
        
        Features:
        - Laser/beam rendering
        - Hit detection
        - Beam impact effects
        - Scrolling texture
        """
        
        return '''using UnityEngine;

namespace Game.VFX
{
    /// <summary>
    /// Laser beam effect with impact
    /// </summary>
    public class BeamEffect : MonoBehaviour
    {
        [Header("Beam Settings")]
        [SerializeField] private Transform beamOrigin;
        [SerializeField] private float beamMaxDistance = 100f;
        [SerializeField] private float beamWidth = 0.2f;
        [SerializeField] private LayerMask hitLayers;
        
        [Header("Visual")]
        [SerializeField] private LineRenderer beamLine;
        [SerializeField] private GameObject impactEffect;
        [SerializeField] private Light beamLight;
        [SerializeField] private Color beamColor = Color.red;
        
        [Header("Animation")]
        [SerializeField] private float scrollSpeed = 2f;
        [SerializeField] private bool animateWidth = true;
        [SerializeField] private float widthPulseSpeed = 5f;
        
        [Header("Impact")]
        [SerializeField] private float impactForce = 10f;
        [SerializeField] private bool createBurnMark = true;
        
        private GameObject currentImpactEffect;
        private Vector3 beamEndPoint;
        private RaycastHit hitInfo;
        private bool isActive = false;
        private float animationTime = 0f;
        
        private void Awake()
        {
            if (beamLine == null)
            {
                beamLine = GetComponent<LineRenderer>();
            }
            
            if (beamLine != null)
            {
                beamLine.startColor = beamColor;
                beamLine.endColor = beamColor;
                beamLine.startWidth = beamWidth;
                beamLine.endWidth = beamWidth;
                beamLine.positionCount = 2;
            }
            
            if (beamLight != null)
            {
                beamLight.color = beamColor;
            }
        }
        
        private void Start()
        {
            if (beamOrigin == null)
            {
                beamOrigin = transform;
            }
            
            DisableBeam();
        }
        
        private void Update()
        {
            if (isActive)
            {
                UpdateBeam();
                AnimateBeam();
            }
        }
        
        private void UpdateBeam()
        {
            Vector3 start = beamOrigin.position;
            Vector3 direction = beamOrigin.forward;
            
            // Raycast for hit detection
            if (Physics.Raycast(start, direction, out hitInfo, beamMaxDistance, hitLayers))
            {
                beamEndPoint = hitInfo.point;
                UpdateImpactEffect(hitInfo.point, hitInfo.normal);
                
                // Apply force if rigidbody
                if (hitInfo.rigidbody != null)
                {
                    hitInfo.rigidbody.AddForceAtPosition(direction * impactForce, hitInfo.point);
                }
            }
            else
            {
                beamEndPoint = start + direction * beamMaxDistance;
                HideImpactEffect();
            }
            
            // Update line renderer
            if (beamLine != null)
            {
                beamLine.SetPosition(0, start);
                beamLine.SetPosition(1, beamEndPoint);
            }
            
            // Update light position
            if (beamLight != null)
            {
                beamLight.transform.position = beamEndPoint;
            }
        }
        
        private void AnimateBeam()
        {
            animationTime += Time.deltaTime;
            
            // Scroll texture
            if (beamLine != null && beamLine.material != null)
            {
                float offset = animationTime * scrollSpeed % 1f;
                beamLine.material.SetTextureOffset("_MainTex", new Vector2(0f, offset));
            }
            
            // Pulse width
            if (animateWidth && beamLine != null)
            {
                float pulse = Mathf.Sin(animationTime * widthPulseSpeed) * 0.5f + 0.5f;
                float width = beamWidth * (0.7f + pulse * 0.3f);
                beamLine.startWidth = width;
                beamLine.endWidth = width * 0.8f;
            }
        }
        
        private void UpdateImpactEffect(Vector3 position, Vector3 normal)
        {
            if (impactEffect == null)
                return;
            
            if (currentImpactEffect == null)
            {
                currentImpactEffect = Instantiate(impactEffect);
            }
            
            if (!currentImpactEffect.activeSelf)
            {
                currentImpactEffect.SetActive(true);
            }
            
            currentImpactEffect.transform.position = position;
            currentImpactEffect.transform.rotation = Quaternion.LookRotation(normal);
        }
        
        private void HideImpactEffect()
        {
            if (currentImpactEffect != null)
            {
                currentImpactEffect.SetActive(false);
            }
        }
        
        /// <summary>
        /// Enable beam effect
        /// </summary>
        public void EnableBeam()
        {
            isActive = true;
            
            if (beamLine != null)
            {
                beamLine.enabled = true;
            }
            
            if (beamLight != null)
            {
                beamLight.enabled = true;
            }
        }
        
        /// <summary>
        /// Disable beam effect
        /// </summary>
        public void DisableBeam()
        {
            isActive = false;
            
            if (beamLine != null)
            {
                beamLine.enabled = false;
            }
            
            if (beamLight != null)
            {
                beamLight.enabled = false;
            }
            
            HideImpactEffect();
        }
        
        /// <summary>
        /// Set beam color
        /// </summary>
        public void SetColor(Color color)
        {
            beamColor = color;
            
            if (beamLine != null)
            {
                beamLine.startColor = color;
                beamLine.endColor = color;
            }
            
            if (beamLight != null)
            {
                beamLight.color = color;
            }
        }
        
        /// <summary>
        /// Set beam width
        /// </summary>
        public void SetWidth(float width)
        {
            beamWidth = width;
            
            if (beamLine != null)
            {
                beamLine.startWidth = width;
                beamLine.endWidth = width;
            }
        }
        
        /// <summary>
        /// Get current hit info
        /// </summary>
        public RaycastHit GetHitInfo()
        {
            return hitInfo;
        }
    }
}'''
    
    def generate_ribbon_effect(self) -> str:
        """
        Generate RibbonEffect
        
        Features:
        - Procedural ribbon mesh
        - Follow transform
        - Twist and bend
        - UV animation
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.VFX
{
    /// <summary>
    /// Procedural ribbon trail effect
    /// </summary>
    [RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
    public class RibbonEffect : MonoBehaviour
    {
        [Header("Ribbon Settings")]
        [SerializeField] private Transform target;
        [SerializeField] private int maxPoints = 50;
        [SerializeField] private float ribbonWidth = 1f;
        [SerializeField] private float minDistance = 0.1f;
        [SerializeField] private float lifetime = 2f;
        
        [Header("Visual")]
        [SerializeField] private Material ribbonMaterial;
        [SerializeField] private Color startColor = Color.white;
        [SerializeField] private Color endColor = Color.clear;
        
        [Header("Animation")]
        [SerializeField] private float uvScrollSpeed = 1f;
        [SerializeField] private float twistAmount = 0f;
        
        private MeshFilter meshFilter;
        private MeshRenderer meshRenderer;
        private Mesh ribbonMesh;
        
        private List<RibbonPoint> points = new List<RibbonPoint>();
        private Vector3 lastPosition;
        
        private class RibbonPoint
        {
            public Vector3 position;
            public Quaternion rotation;
            public float time;
            public float width;
        }
        
        private void Awake()
        {
            meshFilter = GetComponent<MeshFilter>();
            meshRenderer = GetComponent<MeshRenderer>();
            
            ribbonMesh = new Mesh();
            ribbonMesh.name = "RibbonMesh";
            meshFilter.mesh = ribbonMesh;
            
            if (ribbonMaterial != null)
            {
                meshRenderer.material = ribbonMaterial;
            }
        }
        
        private void Start()
        {
            if (target == null)
            {
                target = transform;
            }
            
            lastPosition = target.position;
        }
        
        private void Update()
        {
            UpdateRibbon();
            UpdateMesh();
        }
        
        private void UpdateRibbon()
        {
            // Add new point if moved enough
            if (Vector3.Distance(target.position, lastPosition) >= minDistance)
            {
                AddPoint(target.position, target.rotation);
                lastPosition = target.position;
            }
            
            // Remove old points
            for (int i = points.Count - 1; i >= 0; i--)
            {
                points[i].time += Time.deltaTime;
                
                if (points[i].time >= lifetime)
                {
                    points.RemoveAt(i);
                }
            }
            
            // Limit max points
            while (points.Count > maxPoints)
            {
                points.RemoveAt(0);
            }
        }
        
        private void AddPoint(Vector3 position, Quaternion rotation)
        {
            RibbonPoint point = new RibbonPoint
            {
                position = position,
                rotation = rotation,
                time = 0f,
                width = ribbonWidth
            };
            
            points.Add(point);
        }
        
        private void UpdateMesh()
        {
            if (points.Count < 2)
            {
                ribbonMesh.Clear();
                return;
            }
            
            int pointCount = points.Count;
            int vertexCount = pointCount * 2;
            int triangleCount = (pointCount - 1) * 6;
            
            Vector3[] vertices = new Vector3[vertexCount];
            Vector2[] uvs = new Vector2[vertexCount];
            Color[] colors = new Color[vertexCount];
            int[] triangles = new int[triangleCount];
            
            // Build mesh
            for (int i = 0; i < pointCount; i++)
            {
                RibbonPoint point = points[i];
                
                float t = i / (float)(pointCount - 1);
                float agePercent = point.time / lifetime;
                
                // Calculate perpendicular direction
                Vector3 forward = Vector3.forward;
                if (i < pointCount - 1)
                {
                    forward = (points[i + 1].position - point.position).normalized;
                }
                else if (i > 0)
                {
                    forward = (point.position - points[i - 1].position).normalized;
                }
                
                // Apply twist
                float twist = twistAmount * t * Mathf.PI * 2f;
                Vector3 right = Quaternion.AngleAxis(twist * Mathf.Rad2Deg, forward) * Vector3.right;
                
                // Create vertices
                float halfWidth = point.width * 0.5f * (1f - agePercent);
                vertices[i * 2] = point.position - right * halfWidth;
                vertices[i * 2 + 1] = point.position + right * halfWidth;
                
                // UVs
                uvs[i * 2] = new Vector2(t + Time.time * uvScrollSpeed, 0f);
                uvs[i * 2 + 1] = new Vector2(t + Time.time * uvScrollSpeed, 1f);
                
                // Colors
                Color color = Color.Lerp(startColor, endColor, agePercent);
                colors[i * 2] = color;
                colors[i * 2 + 1] = color;
            }
            
            // Build triangles
            for (int i = 0; i < pointCount - 1; i++)
            {
                int baseIndex = i * 6;
                int vertIndex = i * 2;
                
                triangles[baseIndex] = vertIndex;
                triangles[baseIndex + 1] = vertIndex + 2;
                triangles[baseIndex + 2] = vertIndex + 1;
                
                triangles[baseIndex + 3] = vertIndex + 1;
                triangles[baseIndex + 4] = vertIndex + 2;
                triangles[baseIndex + 5] = vertIndex + 3;
            }
            
            // Update mesh
            ribbonMesh.Clear();
            ribbonMesh.vertices = vertices;
            ribbonMesh.uv = uvs;
            ribbonMesh.colors = colors;
            ribbonMesh.triangles = triangles;
            ribbonMesh.RecalculateNormals();
            ribbonMesh.RecalculateBounds();
        }
        
        /// <summary>
        /// Clear ribbon
        /// </summary>
        public void Clear()
        {
            points.Clear();
            ribbonMesh.Clear();
        }
        
        /// <summary>
        /// Set ribbon width
        /// </summary>
        public void SetWidth(float width)
        {
            ribbonWidth = width;
        }
        
        /// <summary>
        /// Set ribbon colors
        /// </summary>
        public void SetColors(Color start, Color end)
        {
            startColor = start;
            endColor = end;
        }
    }
}'''
    
    def generate_all_vfx_trail_systems(self) -> dict:
        """Generate all VFX and trail systems"""
        
        return {
            "TrailController.cs": self.generate_trail_controller(),
            "LineEffect.cs": self.generate_line_effect(),
            "BeamEffect.cs": self.generate_beam_effect(),
            "RibbonEffect.cs": self.generate_ribbon_effect()
        }


if __name__ == "__main__":
    generator = VFXTrailSystemGenerator()
    
    print("Unity Particle & VFX Intelligence - VFX & Trail Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. TrailController - Advanced trail renderer control")
    print("  2. LineEffect - Line renderer with animations")
    print("  3. BeamEffect - Laser beam with impact")
    print("  4. RibbonEffect - Procedural ribbon mesh")
    print("\n" + "=" * 60)
