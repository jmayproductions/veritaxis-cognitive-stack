"""
VR Scene System Generator for Unity AR/VR

Generates complete VR scene systems:
- Room-scale VR environments
- Spatial audio systems
- Comfort settings (vignette, locomotion)
- Guardian/boundary systems
- Passthrough (MR) systems
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum

from ..generators.xr_generator import XRPlatform, XRScript


class SceneType(Enum):
    """VR scene types"""
    ROOM_SCALE = "room_scale"          # Room-scale VR (walking around)
    SEATED = "seated"                  # Seated VR experience
    STANDING = "standing"              # Standing stationary
    MIXED_REALITY = "mixed_reality"    # Passthrough MR


class LocomotionMode(Enum):
    """VR locomotion types"""
    TELEPORT = "teleport"
    CONTINUOUS = "continuous"
    SNAP_TURN = "snap_turn"
    SMOOTH_TURN = "smooth_turn"
    ARM_SWING = "arm_swing"


@dataclass
class SceneConfig:
    """Configuration for VR scene"""
    scene_type: SceneType = SceneType.ROOM_SCALE
    enable_boundary: bool = True
    enable_spatial_audio: bool = True
    enable_comfort_mode: bool = True
    locomotion_modes: List[LocomotionMode] = None
    enable_passthrough: bool = False


class VRSceneSystem:
    """Generates Unity VR scene systems"""
    
    def __init__(self, platform: XRPlatform = XRPlatform.UNIVERSAL):
        self.platform = platform
    
    def generate_room_scale_setup(self, project_name: str, config: SceneConfig) -> XRScript:
        """Generate room-scale VR setup with boundary system"""
        
        code = f'''    public class RoomScaleVRSetup : MonoBehaviour
    {{
        [Header("Room Scale Settings")]
        [SerializeField] private float playAreaSize = 2.0f;  // Minimum 2m x 2m
        [SerializeField] private bool enforcePlayArea = true;
        
        [Header("Boundary Visualization")]
        [SerializeField] private bool showBoundary = {str(config.enable_boundary).lower()};
        [SerializeField] private GameObject boundaryPrefab;
        [SerializeField] private Color boundaryColor = new Color(0, 1, 0, 0.5f);
        [SerializeField] private float boundaryFadeDistance = 0.5f;
        
        [Header("Guardian/Chaperone")]
        [SerializeField] private bool enableGuardian = true;
        [SerializeField] private float guardianDistance = 0.3f;
        
        [Header("References")]
        [SerializeField] private XROrigin xrOrigin;
        [SerializeField] private Camera xrCamera;
        
        private GameObject boundaryObject;
        private LineRenderer boundaryLineRenderer;
        private List<Vector3> boundaryPoints = new List<Vector3>();
        
        private void Start()
        {{
            SetupRoomScale();
            
            if (showBoundary)
            {{
                CreateBoundaryVisualization();
            }}
        }}
        
        private void Update()
        {{
            if (enforcePlayArea)
            {{
                CheckPlayerBounds();
            }}
            
            if (enableGuardian)
            {{
                UpdateGuardianVisibility();
            }}
        }}
        
        private void SetupRoomScale()
        {{
            if (xrOrigin == null)
            {{
                Debug.LogError("XROrigin not assigned!");
                return;
            }}
            
            // Set tracking origin to floor level
            xrOrigin.RequestedTrackingOriginMode = XROrigin.TrackingOriginMode.Floor;
            
            // Get play area boundary points
            if (TryGetBoundaryPoints(out boundaryPoints))
            {{
                Debug.Log($"Room-scale boundary detected: {{boundaryPoints.Count}} points");
                CalculatePlayAreaSize();
            }}
            else
            {{
                Debug.LogWarning("No play area boundary detected, using default size");
                CreateDefaultBoundary();
            }}
        }}
        
        private bool TryGetBoundaryPoints(out List<Vector3> points)
        {{
            points = new List<Vector3>();
            
            // Try to get boundary from XR subsystem
            #if UNITY_XR_MANAGEMENT
            var xrDisplay = XRDisplaySubsystem.GetCurrent();
            if (xrDisplay != null)
            {{
                List<Vector3> boundaryPointsTemp = new List<Vector3>();
                if (xrDisplay.TryGetBoundaryPoints(boundaryPointsTemp))
                {{
                    points = boundaryPointsTemp;
                    return true;
                }}
            }}
            #endif
            
            return false;
        }}
        
        private void CreateDefaultBoundary()
        {{
            // Create square boundary at default size
            float halfSize = playAreaSize / 2f;
            
            boundaryPoints.Clear();
            boundaryPoints.Add(new Vector3(-halfSize, 0, -halfSize));
            boundaryPoints.Add(new Vector3(halfSize, 0, -halfSize));
            boundaryPoints.Add(new Vector3(halfSize, 0, halfSize));
            boundaryPoints.Add(new Vector3(-halfSize, 0, halfSize));
        }}
        
        private void CalculatePlayAreaSize()
        {{
            if (boundaryPoints.Count < 3) return;
            
            // Calculate bounding box
            Vector3 min = boundaryPoints[0];
            Vector3 max = boundaryPoints[0];
            
            foreach (var point in boundaryPoints)
            {{
                min = Vector3.Min(min, point);
                max = Vector3.Max(max, point);
            }}
            
            Vector3 size = max - min;
            playAreaSize = Mathf.Min(size.x, size.z);
            
            Debug.Log($"Play area size: {{size.x:F2}}m x {{size.z:F2}}m");
        }}
        
        private void CreateBoundaryVisualization()
        {{
            if (boundaryPoints.Count == 0) return;
            
            // Create boundary object
            boundaryObject = new GameObject("RoomBoundary");
            boundaryObject.transform.SetParent(xrOrigin.transform);
            boundaryObject.transform.localPosition = Vector3.zero;
            
            // Add line renderer
            boundaryLineRenderer = boundaryObject.AddComponent<LineRenderer>();
            boundaryLineRenderer.positionCount = boundaryPoints.Count + 1;
            boundaryLineRenderer.loop = true;
            boundaryLineRenderer.startWidth = 0.05f;
            boundaryLineRenderer.endWidth = 0.05f;
            boundaryLineRenderer.material = new Material(Shader.Find("Sprites/Default"));
            boundaryLineRenderer.startColor = boundaryColor;
            boundaryLineRenderer.endColor = boundaryColor;
            
            // Set boundary points
            for (int i = 0; i < boundaryPoints.Count; i++)
            {{
                boundaryLineRenderer.SetPosition(i, boundaryPoints[i]);
            }}
            boundaryLineRenderer.SetPosition(boundaryPoints.Count, boundaryPoints[0]);
            
            // Initially hidden
            boundaryLineRenderer.enabled = false;
        }}
        
        private void CheckPlayerBounds()
        {{
            if (xrCamera == null || boundaryPoints.Count == 0) return;
            
            Vector3 playerPos = xrCamera.transform.position;
            Vector2 playerPos2D = new Vector2(playerPos.x, playerPos.z);
            
            // Check if player is within boundary
            if (!IsPointInPolygon(playerPos2D, boundaryPoints))
            {{
                Debug.LogWarning("Player outside play area!");
                // Could implement haptic feedback or warning here
            }}
        }}
        
        private void UpdateGuardianVisibility()
        {{
            if (xrCamera == null || boundaryLineRenderer == null) return;
            
            Vector3 playerPos = xrCamera.transform.position;
            float closestDistance = float.MaxValue;
            
            // Find closest distance to boundary
            for (int i = 0; i < boundaryPoints.Count; i++)
            {{
                Vector3 p1 = boundaryPoints[i];
                Vector3 p2 = boundaryPoints[(i + 1) % boundaryPoints.Count];
                
                float distance = DistanceToLineSegment(playerPos, p1, p2);
                closestDistance = Mathf.Min(closestDistance, distance);
            }}
            
            // Show boundary when close
            bool shouldShow = closestDistance < guardianDistance;
            
            if (boundaryLineRenderer.enabled != shouldShow)
            {{
                boundaryLineRenderer.enabled = shouldShow;
                
                // Fade based on distance
                if (shouldShow)
                {{
                    float alpha = 1f - (closestDistance / guardianDistance);
                    Color color = boundaryColor;
                    color.a = alpha;
                    boundaryLineRenderer.startColor = color;
                    boundaryLineRenderer.endColor = color;
                }}
            }}
        }}
        
        private bool IsPointInPolygon(Vector2 point, List<Vector3> polygon)
        {{
            int intersections = 0;
            
            for (int i = 0; i < polygon.Count; i++)
            {{
                Vector2 p1 = new Vector2(polygon[i].x, polygon[i].z);
                Vector2 p2 = new Vector2(polygon[(i + 1) % polygon.Count].x, 
                                        polygon[(i + 1) % polygon.Count].z);
                
                if (RayIntersectsSegment(point, p1, p2))
                {{
                    intersections++;
                }}
            }}
            
            return (intersections % 2) == 1;
        }}
        
        private bool RayIntersectsSegment(Vector2 point, Vector2 p1, Vector2 p2)
        {{
            if (p1.y > p2.y)
            {{
                var temp = p1;
                p1 = p2;
                p2 = temp;
            }}
            
            if (point.y < p1.y || point.y > p2.y || point.x > Mathf.Max(p1.x, p2.x))
            {{
                return false;
            }}
            
            if (point.x < Mathf.Min(p1.x, p2.x))
            {{
                return true;
            }}
            
            float m = (p2.x - p1.x) / (p2.y - p1.y);
            float x = p1.x + (point.y - p1.y) * m;
            
            return point.x <= x;
        }}
        
        private float DistanceToLineSegment(Vector3 point, Vector3 lineStart, Vector3 lineEnd)
        {{
            Vector3 lineDir = lineEnd - lineStart;
            float lineLengthSq = lineDir.sqrMagnitude;
            
            if (lineLengthSq == 0f)
                return Vector3.Distance(point, lineStart);
            
            float t = Mathf.Clamp01(Vector3.Dot(point - lineStart, lineDir) / lineLengthSq);
            Vector3 projection = lineStart + t * lineDir;
            
            return Vector3.Distance(point, projection);
        }}
        
        // Public API
        public void SetBoundaryVisible(bool visible)
        {{
            if (boundaryLineRenderer != null)
            {{
                showBoundary = visible;
                boundaryLineRenderer.enabled = visible;
            }}
        }}
        
        public float GetPlayAreaSize()
        {{
            return playAreaSize;
        }}
        
        public List<Vector3> GetBoundaryPoints()
        {{
            return new List<Vector3>(boundaryPoints);
        }}
    }}'''
        
        return XRScript(
            filename="RoomScaleVRSetup.cs",
            namespace=f"{project_name}.XR",
            class_name="RoomScaleVRSetup",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "UnityEngine.XR",
                "Unity.XR.CoreUtils",
                "System.Collections.Generic"
            ],
            platform=XRPlatform.UNIVERSAL
        )
    
    def generate_spatial_audio_system(self, project_name: str) -> XRScript:
        """Generate spatial audio system for VR"""
        
        code = '''    public class SpatialAudioSystem : MonoBehaviour
    {
        [Header("Audio Settings")]
        [SerializeField] private bool enableSpatialAudio = true;
        [SerializeField] private float maxDistance = 50f;
        [SerializeField] private float minDistance = 1f;
        
        [Header("Reverb")]
        [SerializeField] private bool enableReverb = true;
        [SerializeField] private AudioReverbPreset defaultReverb = AudioReverbPreset.Room;
        
        [Header("Occlusion")]
        [SerializeField] private bool enableOcclusion = true;
        [SerializeField] private LayerMask occlusionLayers;
        [SerializeField] private float occlusionCheckInterval = 0.1f;
        
        private Camera listenerCamera;
        private List<AudioSource> registeredSources = new List<AudioSource>();
        private Dictionary<AudioSource, float> occlusionValues = new Dictionary<AudioSource, float>();
        private float lastOcclusionCheck;
        
        private void Start()
        {
            SetupSpatialAudio();
        }
        
        private void SetupSpatialAudio()
        {
            // Get XR camera (audio listener)
            listenerCamera = Camera.main;
            if (listenerCamera == null)
            {
                listenerCamera = FindObjectOfType<Camera>();
            }
            
            if (listenerCamera == null)
            {
                Debug.LogError("No camera found for audio listener!");
                return;
            }
            
            // Ensure audio listener exists
            if (listenerCamera.GetComponent<AudioListener>() == null)
            {
                listenerCamera.gameObject.AddComponent<AudioListener>();
            }
            
            // Find all audio sources in scene
            RegisterAllAudioSources();
            
            Debug.Log($"Spatial audio initialized with {registeredSources.Count} sources");
        }
        
        private void Update()
        {
            if (!enableSpatialAudio || listenerCamera == null) return;
            
            // Update occlusion
            if (enableOcclusion && Time.time - lastOcclusionCheck > occlusionCheckInterval)
            {
                UpdateOcclusion();
                lastOcclusionCheck = Time.time;
            }
        }
        
        private void RegisterAllAudioSources()
        {
            AudioSource[] sources = FindObjectsOfType<AudioSource>();
            
            foreach (var source in sources)
            {
                RegisterAudioSource(source);
            }
        }
        
        public void RegisterAudioSource(AudioSource source)
        {
            if (registeredSources.Contains(source)) return;
            
            // Configure for spatial audio
            source.spatialBlend = 1f;  // Full 3D
            source.minDistance = minDistance;
            source.maxDistance = maxDistance;
            source.rolloffMode = AudioRolloffMode.Logarithmic;
            source.dopplerLevel = 1f;
            
            registeredSources.Add(source);
            occlusionValues[source] = 1f;
            
            Debug.Log($"Registered audio source: {source.gameObject.name}");
        }
        
        private void UpdateOcclusion()
        {
            Vector3 listenerPos = listenerCamera.transform.position;
            
            foreach (var source in registeredSources)
            {
                if (source == null) continue;
                
                Vector3 sourcePos = source.transform.position;
                Vector3 direction = sourcePos - listenerPos;
                float distance = direction.magnitude;
                
                // Raycast to check occlusion
                RaycastHit hit;
                bool isOccluded = Physics.Raycast(
                    listenerPos,
                    direction.normalized,
                    out hit,
                    distance,
                    occlusionLayers
                );
                
                // Update occlusion value
                float targetOcclusion = isOccluded ? 0.3f : 1f;
                occlusionValues[source] = Mathf.Lerp(
                    occlusionValues[source],
                    targetOcclusion,
                    Time.deltaTime * 5f
                );
                
                // Apply occlusion to volume
                source.volume = source.volume * occlusionValues[source];
            }
        }
        
        public void SetReverbZone(AudioReverbPreset preset)
        {
            // Create or update reverb zone
            AudioReverbZone reverbZone = FindObjectOfType<AudioReverbZone>();
            
            if (reverbZone == null && enableReverb)
            {
                GameObject reverbObj = new GameObject("AudioReverbZone");
                reverbObj.transform.SetParent(transform);
                reverbZone = reverbObj.AddComponent<AudioReverbZone>();
            }
            
            if (reverbZone != null)
            {
                reverbZone.reverbPreset = preset;
            }
        }
        
        public void PlaySpatialSound(AudioClip clip, Vector3 position, float volume = 1f)
        {
            GameObject tempObj = new GameObject("TempAudio");
            tempObj.transform.position = position;
            
            AudioSource source = tempObj.AddComponent<AudioSource>();
            source.clip = clip;
            source.volume = volume;
            source.spatialBlend = 1f;
            source.minDistance = minDistance;
            source.maxDistance = maxDistance;
            source.Play();
            
            Destroy(tempObj, clip.length);
        }
    }'''
        
        return XRScript(
            filename="SpatialAudioSystem.cs",
            namespace=f"{project_name}.XR",
            class_name="SpatialAudioSystem",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "System.Collections.Generic"
            ],
            platform=XRPlatform.UNIVERSAL
        )
    
    def generate_comfort_settings(self, project_name: str) -> XRScript:
        """Generate VR comfort settings (vignette, snap turn, etc.)"""
        
        code = '''    public class VRComfortSettings : MonoBehaviour
    {
        [Header("Vignette")]
        [SerializeField] private bool enableVignette = true;
        [SerializeField] private float vignetteIntensity = 0.5f;
        [SerializeField] private float vignetteSmoothness = 0.3f;
        
        [Header("Locomotion Comfort")]
        [SerializeField] private bool reduceAcceleration = true;
        [SerializeField] private float maxAcceleration = 5f;
        
        [Header("Tunnel Vision")]
        [SerializeField] private bool enableTunnelVision = false;
        [SerializeField] private float tunnelVisionFOV = 60f;
        
        [Header("References")]
        [SerializeField] private Camera xrCamera;
        [SerializeField] private Material vignetteMaterial;
        
        private float currentVelocity;
        private float previousVelocity;
        private GameObject vignetteObject;
        
        private void Start()
        {
            if (xrCamera == null)
            {
                xrCamera = Camera.main;
            }
            
            if (enableVignette)
            {
                SetupVignette();
            }
        }
        
        private void Update()
        {
            if (enableVignette)
            {
                UpdateVignette();
            }
        }
        
        private void SetupVignette()
        {
            // Create vignette overlay
            vignetteObject = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            vignetteObject.name = "VignetteOverlay";
            vignetteObject.transform.SetParent(xrCamera.transform);
            vignetteObject.transform.localPosition = Vector3.zero;
            vignetteObject.transform.localScale = Vector3.one * 0.5f;
            
            // Invert sphere to see inside
            MeshFilter meshFilter = vignetteObject.GetComponent<MeshFilter>();
            Mesh mesh = meshFilter.mesh;
            Vector3[] normals = mesh.normals;
            for (int i = 0; i < normals.Length; i++)
            {
                normals[i] = -normals[i];
            }
            mesh.normals = normals;
            
            // Setup material
            MeshRenderer renderer = vignetteObject.GetComponent<MeshRenderer>();
            if (vignetteMaterial != null)
            {
                renderer.material = vignetteMaterial;
            }
            else
            {
                renderer.material = new Material(Shader.Find("Unlit/Transparent"));
            }
            
            // Remove collider
            Destroy(vignetteObject.GetComponent<Collider>());
            
            // Set layer to avoid raycast
            vignetteObject.layer = LayerMask.NameToLayer("Ignore Raycast");
            
            // Initially invisible
            renderer.enabled = false;
        }
        
        private void UpdateVignette()
        {
            if (vignetteObject == null || xrCamera == null) return;
            
            // Get player velocity
            currentVelocity = CalculateVelocity();
            
            // Calculate vignette intensity based on movement
            float movementFactor = Mathf.Clamp01(currentVelocity / 5f);
            float acceleration = Mathf.Abs(currentVelocity - previousVelocity) / Time.deltaTime;
            float accelerationFactor = reduceAcceleration ? Mathf.Clamp01(acceleration / maxAcceleration) : 0f;
            
            float targetIntensity = Mathf.Max(movementFactor, accelerationFactor) * vignetteIntensity;
            
            // Apply vignette
            MeshRenderer renderer = vignetteObject.GetComponent<MeshRenderer>();
            
            if (targetIntensity > 0.01f)
            {
                renderer.enabled = true;
                Color color = renderer.material.color;
                color.a = targetIntensity;
                renderer.material.color = color;
            }
            else
            {
                renderer.enabled = false;
            }
            
            previousVelocity = currentVelocity;
        }
        
        private float CalculateVelocity()
        {
            // Get velocity from XR rig movement
            // This is simplified - would track actual movement in real implementation
            return 0f;  // Placeholder
        }
        
        public void SetVignetteEnabled(bool enabled)
        {
            enableVignette = enabled;
            
            if (vignetteObject != null)
            {
                vignetteObject.SetActive(enabled);
            }
        }
        
        public void SetVignetteIntensity(float intensity)
        {
            vignetteIntensity = Mathf.Clamp01(intensity);
        }
        
        public void SetTunnelVision(bool enabled, float fov = 60f)
        {
            enableTunnelVision = enabled;
            
            if (xrCamera != null && enabled)
            {
                xrCamera.fieldOfView = fov;
            }
            else if (xrCamera != null)
            {
                xrCamera.fieldOfView = 90f;  // Default FOV
            }
        }
    }'''
        
        return XRScript(
            filename="VRComfortSettings.cs",
            namespace=f"{project_name}.XR",
            class_name="VRComfortSettings",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine"
            ],
            platform=XRPlatform.UNIVERSAL
        )
    
    def generate_passthrough_system(self, project_name: str) -> XRScript:
        """Generate passthrough/mixed reality system"""
        
        code = '''    public class PassthroughSystem : MonoBehaviour
    {
        [Header("Passthrough Settings")]
        [SerializeField] private bool enablePassthrough = false;
        [SerializeField] private float passthroughOpacity = 1f;
        
        [Header("Mixed Reality")]
        [SerializeField] private bool enableDepthOcclusion = true;
        [SerializeField] private bool enableColorPassthrough = true;
        
        [Header("Environment Blending")]
        [SerializeField] private Color environmentTint = Color.white;
        
        private Camera xrCamera;
        private OVRPassthroughLayer passthroughLayer;  // Oculus/Meta
        
        private void Start()
        {
            xrCamera = Camera.main;
            
            if (enablePassthrough)
            {
                InitializePassthrough();
            }
        }
        
        private void InitializePassthrough()
        {
            // Meta Quest passthrough setup
            #if OCULUS_SDK || META_XR_SDK
            GameObject passthroughObj = new GameObject("PassthroughLayer");
            passthroughObj.transform.SetParent(transform);
            
            passthroughLayer = passthroughObj.AddComponent<OVRPassthroughLayer>();
            passthroughLayer.textureOpacity = passthroughOpacity;
            passthroughLayer.enabled = enablePassthrough;
            
            Debug.Log("Meta Quest passthrough initialized");
            #endif
            
            // Apple Vision Pro - uses native passthrough
            #if VISIONOS
            // visionOS handles passthrough automatically
            Debug.Log("visionOS native passthrough active");
            #endif
            
            // Set camera to transparent background for MR
            if (xrCamera != null)
            {
                xrCamera.clearFlags = CameraClearFlags.SolidColor;
                xrCamera.backgroundColor = new Color(0, 0, 0, 0);
            }
        }
        
        public void SetPassthroughEnabled(bool enabled)
        {
            enablePassthrough = enabled;
            
            if (passthroughLayer != null)
            {
                passthroughLayer.enabled = enabled;
            }
            
            // Update camera background
            if (xrCamera != null)
            {
                if (enabled)
                {
                    xrCamera.clearFlags = CameraClearFlags.SolidColor;
                    xrCamera.backgroundColor = new Color(0, 0, 0, 0);
                }
                else
                {
                    xrCamera.clearFlags = CameraClearFlags.Skybox;
                }
            }
        }
        
        public void SetPassthroughOpacity(float opacity)
        {
            passthroughOpacity = Mathf.Clamp01(opacity);
            
            if (passthroughLayer != null)
            {
                passthroughLayer.textureOpacity = passthroughOpacity;
            }
        }
        
        public void SetEnvironmentTint(Color tint)
        {
            environmentTint = tint;
            
            // Apply tint to passthrough
            // Implementation depends on platform
        }
        
        public bool IsPassthroughActive()
        {
            return enablePassthrough && (passthroughLayer == null || passthroughLayer.enabled);
        }
    }'''
        
        return XRScript(
            filename="PassthroughSystem.cs",
            namespace=f"{project_name}.XR",
            class_name="PassthroughSystem",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine"
            ],
            platform=XRPlatform.QUEST
        )
    
    def generate_locomotion_system(self, project_name: str, modes: List[LocomotionMode]) -> XRScript:
        """Generate locomotion system with multiple modes"""
        
        has_teleport = LocomotionMode.TELEPORT in modes
        has_continuous = LocomotionMode.CONTINUOUS in modes
        has_snap_turn = LocomotionMode.SNAP_TURN in modes
        
        code = f'''    public class LocomotionSystem : MonoBehaviour
    {{
        [Header("Locomotion Modes")]
        [SerializeField] private bool enableTeleport = {str(has_teleport).lower()};
        [SerializeField] private bool enableContinuousMove = {str(has_continuous).lower()};
        [SerializeField] private bool enableSnapTurn = {str(has_snap_turn).lower()};
        
        [Header("Teleport Settings")]
        [SerializeField] private float teleportMaxDistance = 10f;
        [SerializeField] private GameObject teleportReticlePrefab;
        [SerializeField] private LayerMask teleportMask;
        
        [Header("Continuous Move Settings")]
        [SerializeField] private float moveSpeed = 2f;
        [SerializeField] private bool useHeadDirection = false;
        
        [Header("Turn Settings")]
        [SerializeField] private float snapTurnAngle = 45f;
        
        [Header("References")]
        [SerializeField] private XROrigin xrOrigin;
        [SerializeField] private Camera xrCamera;
        [SerializeField] private ActionBasedController leftController;
        [SerializeField] private ActionBasedController rightController;
        
        private GameObject teleportReticle;
        private Vector3 teleportTarget;
        private bool isTeleportValid = false;
        
        private void Start()
        {{
            SetupLocomotion();
        }}
        
        private void SetupLocomotion()
        {{
            if (enableTeleport)
            {{
                SetupTeleport();
            }}
        }}
        
        private void Update()
        {{
            if (enableTeleport)
            {{
                UpdateTeleport();
            }}
            
            if (enableContinuousMove)
            {{
                UpdateContinuousMovement();
            }}
            
            if (enableSnapTurn)
            {{
                UpdateSnapTurn();
            }}
        }}
        
        private void SetupTeleport()
        {{
            if (teleportReticlePrefab != null)
            {{
                teleportReticle = Instantiate(teleportReticlePrefab);
                teleportReticle.SetActive(false);
            }}
        }}
        
        private void UpdateTeleport()
        {{
            // Check for teleport input (simplified)
            bool teleportPressed = Input.GetButton("Jump");  // Placeholder
            
            if (teleportPressed)
            {{
                ShowTeleportReticle();
            }}
            else if (isTeleportValid)
            {{
                ExecuteTeleport();
            }}
        }}
        
        private void ShowTeleportReticle()
        {{
            Vector3 origin = xrCamera.transform.position;
            Vector3 direction = xrCamera.transform.forward;
            
            RaycastHit hit;
            if (Physics.Raycast(origin, direction, out hit, teleportMaxDistance, teleportMask))
            {{
                teleportTarget = hit.point;
                isTeleportValid = true;
                
                if (teleportReticle != null)
                {{
                    teleportReticle.SetActive(true);
                    teleportReticle.transform.position = hit.point;
                }}
            }}
            else
            {{
                isTeleportValid = false;
                
                if (teleportReticle != null)
                {{
                    teleportReticle.SetActive(false);
                }}
            }}
        }}
        
        private void ExecuteTeleport()
        {{
            if (!isTeleportValid || xrOrigin == null) return;
            
            // Calculate offset
            Vector3 cameraOffset = xrCamera.transform.position - xrOrigin.transform.position;
            cameraOffset.y = 0;  // Keep vertical
            
            // Teleport XR Origin
            xrOrigin.transform.position = teleportTarget - cameraOffset;
            
            // Hide reticle
            if (teleportReticle != null)
            {{
                teleportReticle.SetActive(false);
            }}
            
            isTeleportValid = false;
            
            Debug.Log($"Teleported to {{teleportTarget}}");
        }}
        
        private void UpdateContinuousMovement()
        {{
            // Get input from controller thumbstick
            Vector2 input = Vector2.zero;
            
            // Simplified input - would use XR Input System
            input.x = Input.GetAxis("Horizontal");
            input.y = Input.GetAxis("Vertical");
            
            if (input.sqrMagnitude < 0.01f) return;
            
            // Get direction
            Vector3 direction;
            if (useHeadDirection)
            {{
                direction = xrCamera.transform.forward;
            }}
            else
            {{
                direction = xrOrigin.transform.forward;
            }}
            
            direction.y = 0;  // Flatten
            direction.Normalize();
            
            Vector3 rightDir = Vector3.Cross(Vector3.up, direction);
            
            // Calculate movement
            Vector3 movement = (direction * input.y + rightDir * input.x) * moveSpeed * Time.deltaTime;
            
            // Apply to XR Origin
            xrOrigin.transform.position += movement;
        }}
        
        private void UpdateSnapTurn()
        {{
            // Get turn input
            float turnInput = Input.GetAxis("Mouse X");  // Placeholder
            
            if (Mathf.Abs(turnInput) > 0.5f)
            {{
                float angle = Mathf.Sign(turnInput) * snapTurnAngle;
                xrOrigin.transform.Rotate(Vector3.up, angle);
                
                // Add small delay to prevent multiple snaps
                // (simplified - would use input cooldown)
            }}
        }}
        
        // Public API
        public void SetLocomotionMode(string mode)
        {{
            enableTeleport = mode.ToLower().Contains("teleport");
            enableContinuousMove = mode.ToLower().Contains("continuous");
            enableSnapTurn = mode.ToLower().Contains("turn");
        }}
        
        public void SetMoveSpeed(float speed)
        {{
            moveSpeed = Mathf.Max(0f, speed);
        }}
    }}'''
        
        return XRScript(
            filename="LocomotionSystem.cs",
            namespace=f"{project_name}.XR",
            class_name="LocomotionSystem",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "UnityEngine.XR.Interaction.Toolkit",
                "Unity.XR.CoreUtils"
            ],
            platform=XRPlatform.UNIVERSAL
        )
