"""
Unity RTS Intelligence - Fog of War & Minimap Systems
Module #163

Provides RTS visibility and minimap systems:
- Dynamic fog of war
- Unit vision radius
- Explored/unexplored areas
- Minimap rendering
- Minimap unit icons
- Minimap camera control
"""

import textwrap


class FogOfWarGenerator:
    """Generate Unity C# code for fog of war and minimap"""
    
    def __init__(self):
        self.namespace = "Game.RTS"
    
    def generate_fog_of_war(self) -> str:
        """
        Generate FogOfWar system with grid-based visibility
        
        Features:
        - Grid-based fog rendering
        - Unit vision radius
        - Explored/visible/hidden states
        - Dynamic updates
        - Team-based vision
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.RTS
{
    /// <summary>
    /// Grid-based fog of war system for RTS
    /// </summary>
    public class FogOfWar : MonoBehaviour
    {
        [Header("Grid Settings")]
        [SerializeField] private int gridWidth = 100;
        [SerializeField] private int gridHeight = 100;
        [SerializeField] private float cellSize = 1f;
        [SerializeField] private Vector3 gridOrigin = Vector3.zero;
        
        [Header("Fog Settings")]
        [SerializeField] private Material fogMaterial;
        [SerializeField] private float fogHeight = 0.1f;
        [SerializeField] private Color unexploredColor = new Color(0, 0, 0, 1f);
        [SerializeField] private Color exploredColor = new Color(0, 0, 0, 0.5f);
        [SerializeField] private Color visibleColor = new Color(0, 0, 0, 0f);
        
        [Header("Vision")]
        [SerializeField] private int playerTeamId = 0;
        [SerializeField] private float updateInterval = 0.1f;
        
        private FogCell[,] fogGrid;
        private Texture2D fogTexture;
        private GameObject fogPlane;
        private float nextUpdateTime;
        
        private List<VisionProvider> visionProviders = new List<VisionProvider>();
        
        private void Start()
        {
            InitializeFogGrid();
            CreateFogPlane();
            UpdateFogTexture();
        }
        
        private void Update()
        {
            if (Time.time >= nextUpdateTime)
            {
                UpdateVision();
                UpdateFogTexture();
                nextUpdateTime = Time.time + updateInterval;
            }
        }
        
        private void InitializeFogGrid()
        {
            fogGrid = new FogCell[gridWidth, gridHeight];
            
            for (int x = 0; x < gridWidth; x++)
            {
                for (int y = 0; y < gridHeight; y++)
                {
                    fogGrid[x, y] = new FogCell
                    {
                        state = FogState.Unexplored
                    };
                }
            }
            
            fogTexture = new Texture2D(gridWidth, gridHeight, TextureFormat.RGBA32, false);
            fogTexture.filterMode = FilterMode.Bilinear;
            fogTexture.wrapMode = TextureWrapMode.Clamp;
        }
        
        private void CreateFogPlane()
        {
            fogPlane = GameObject.CreatePrimitive(PrimitiveType.Plane);
            fogPlane.name = "FogOfWar";
            fogPlane.transform.position = gridOrigin + new Vector3(gridWidth * cellSize / 2f, fogHeight, gridHeight * cellSize / 2f);
            fogPlane.transform.localScale = new Vector3(gridWidth * cellSize / 10f, 1f, gridHeight * cellSize / 10f);
            
            Destroy(fogPlane.GetComponent<Collider>());
            
            if (fogMaterial != null)
            {
                MeshRenderer renderer = fogPlane.GetComponent<MeshRenderer>();
                renderer.material = new Material(fogMaterial);
                renderer.material.mainTexture = fogTexture;
            }
        }
        
        /// <summary>
        /// Register a vision provider (unit/building)
        /// </summary>
        public void RegisterVisionProvider(VisionProvider provider)
        {
            if (!visionProviders.Contains(provider))
            {
                visionProviders.Add(provider);
            }
        }
        
        /// <summary>
        /// Unregister vision provider
        /// </summary>
        public void UnregisterVisionProvider(VisionProvider provider)
        {
            visionProviders.Remove(provider);
        }
        
        private void UpdateVision()
        {
            // Reset all cells to explored (if previously visible)
            for (int x = 0; x < gridWidth; x++)
            {
                for (int y = 0; y < gridHeight; y++)
                {
                    if (fogGrid[x, y].state == FogState.Visible)
                    {
                        fogGrid[x, y].state = FogState.Explored;
                    }
                }
            }
            
            // Update vision from all providers
            foreach (VisionProvider provider in visionProviders)
            {
                if (provider == null || !provider.gameObject.activeInHierarchy)
                    continue;
                
                if (provider.TeamId == playerTeamId)
                {
                    RevealArea(provider.transform.position, provider.VisionRadius);
                }
            }
        }
        
        /// <summary>
        /// Reveal circular area around position
        /// </summary>
        public void RevealArea(Vector3 worldPosition, float radius)
        {
            Vector2Int gridPos = WorldToGrid(worldPosition);
            int cellRadius = Mathf.CeilToInt(radius / cellSize);
            
            for (int x = gridPos.x - cellRadius; x <= gridPos.x + cellRadius; x++)
            {
                for (int y = gridPos.y - cellRadius; y <= gridPos.y + cellRadius; y++)
                {
                    if (x < 0 || x >= gridWidth || y < 0 || y >= gridHeight)
                        continue;
                    
                    Vector3 cellWorldPos = GridToWorld(new Vector2Int(x, y));
                    float distance = Vector3.Distance(worldPosition, cellWorldPos);
                    
                    if (distance <= radius)
                    {
                        fogGrid[x, y].state = FogState.Visible;
                    }
                }
            }
        }
        
        private void UpdateFogTexture()
        {
            for (int x = 0; x < gridWidth; x++)
            {
                for (int y = 0; y < gridHeight; y++)
                {
                    Color color = GetFogColor(fogGrid[x, y].state);
                    fogTexture.SetPixel(x, y, color);
                }
            }
            
            fogTexture.Apply();
        }
        
        private Color GetFogColor(FogState state)
        {
            switch (state)
            {
                case FogState.Unexplored:
                    return unexploredColor;
                case FogState.Explored:
                    return exploredColor;
                case FogState.Visible:
                    return visibleColor;
                default:
                    return unexploredColor;
            }
        }
        
        /// <summary>
        /// Check if position is visible
        /// </summary>
        public bool IsVisible(Vector3 worldPosition)
        {
            Vector2Int gridPos = WorldToGrid(worldPosition);
            
            if (gridPos.x < 0 || gridPos.x >= gridWidth || gridPos.y < 0 || gridPos.y >= gridHeight)
                return false;
            
            return fogGrid[gridPos.x, gridPos.y].state == FogState.Visible;
        }
        
        /// <summary>
        /// Check if position has been explored
        /// </summary>
        public bool IsExplored(Vector3 worldPosition)
        {
            Vector2Int gridPos = WorldToGrid(worldPosition);
            
            if (gridPos.x < 0 || gridPos.x >= gridWidth || gridPos.y < 0 || gridPos.y >= gridHeight)
                return false;
            
            return fogGrid[gridPos.x, gridPos.y].state != FogState.Unexplored;
        }
        
        private Vector2Int WorldToGrid(Vector3 worldPosition)
        {
            Vector3 localPos = worldPosition - gridOrigin;
            int x = Mathf.FloorToInt(localPos.x / cellSize);
            int y = Mathf.FloorToInt(localPos.z / cellSize);
            return new Vector2Int(x, y);
        }
        
        private Vector3 GridToWorld(Vector2Int gridPosition)
        {
            return gridOrigin + new Vector3(gridPosition.x * cellSize, 0, gridPosition.y * cellSize);
        }
    }
    
    [System.Serializable]
    public class FogCell
    {
        public FogState state;
    }
    
    public enum FogState
    {
        Unexplored,
        Explored,
        Visible
    }
}'''
    
    def generate_vision_provider(self) -> str:
        """
        Generate VisionProvider component for units/buildings
        
        Features:
        - Vision radius
        - Team-based vision
        - Dynamic registration
        """
        
        return '''using UnityEngine;

namespace Game.RTS
{
    /// <summary>
    /// Provides vision for fog of war (attached to units/buildings)
    /// </summary>
    public class VisionProvider : MonoBehaviour
    {
        [Header("Vision Settings")]
        [SerializeField] private float visionRadius = 10f;
        [SerializeField] private int teamId = 0;
        [SerializeField] private bool showVisionGizmo = true;
        
        private FogOfWar fogOfWar;
        
        public float VisionRadius => visionRadius;
        public int TeamId => teamId;
        
        private void Start()
        {
            fogOfWar = FindObjectOfType<FogOfWar>();
            
            if (fogOfWar != null)
            {
                fogOfWar.RegisterVisionProvider(this);
            }
        }
        
        private void OnDestroy()
        {
            if (fogOfWar != null)
            {
                fogOfWar.UnregisterVisionProvider(this);
            }
        }
        
        /// <summary>
        /// Set vision radius dynamically
        /// </summary>
        public void SetVisionRadius(float radius)
        {
            visionRadius = radius;
        }
        
        private void OnDrawGizmosSelected()
        {
            if (!showVisionGizmo) return;
            
            Gizmos.color = new Color(1f, 1f, 0f, 0.3f);
            Gizmos.DrawSphere(transform.position, visionRadius);
            
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(transform.position, visionRadius);
        }
    }
}'''
    
    def generate_minimap_system(self) -> str:
        """
        Generate Minimap system with camera and UI
        
        Features:
        - Orthographic minimap camera
        - Unit icons on minimap
        - Click to move camera
        - Zoom controls
        - Team colors
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using System.Collections.Generic;

namespace Game.RTS
{
    /// <summary>
    /// RTS Minimap system with camera and unit icons
    /// </summary>
    public class MinimapSystem : MonoBehaviour
    {
        [Header("Minimap Camera")]
        [SerializeField] private Camera minimapCamera;
        [SerializeField] private RawImage minimapImage;
        [SerializeField] private RectTransform minimapRect;
        
        [Header("Main Camera")]
        [SerializeField] private Camera mainCamera;
        [SerializeField] private float cameraHeight = 20f;
        
        [Header("Minimap Settings")]
        [SerializeField] private LayerMask minimapLayer;
        [SerializeField] private float mapSize = 100f;
        [SerializeField] private bool allowCameraControl = true;
        
        [Header("Unit Icons")]
        [SerializeField] private GameObject minimapIconPrefab;
        [SerializeField] private Color friendlyColor = Color.green;
        [SerializeField] private Color enemyColor = Color.red;
        [SerializeField] private Color neutralColor = Color.yellow;
        [SerializeField] private int playerTeamId = 0;
        
        private RenderTexture minimapTexture;
        private Dictionary<GameObject, GameObject> unitIcons = new Dictionary<GameObject, GameObject>();
        private Canvas minimapCanvas;
        
        private void Awake()
        {
            SetupMinimapCamera();
            SetupMinimapCanvas();
            
            if (mainCamera == null)
            {
                mainCamera = Camera.main;
            }
        }
        
        private void SetupMinimapCamera()
        {
            if (minimapCamera == null)
            {
                GameObject camObj = new GameObject("MinimapCamera");
                minimapCamera = camObj.AddComponent<Camera>();
            }
            
            minimapCamera.orthographic = true;
            minimapCamera.orthographicSize = mapSize / 2f;
            minimapCamera.transform.position = new Vector3(mapSize / 2f, 100f, mapSize / 2f);
            minimapCamera.transform.rotation = Quaternion.Euler(90f, 0, 0);
            minimapCamera.cullingMask = minimapLayer;
            minimapCamera.clearFlags = CameraClearFlags.SolidColor;
            minimapCamera.backgroundColor = Color.black;
            
            // Create render texture
            minimapTexture = new RenderTexture(512, 512, 16);
            minimapCamera.targetTexture = minimapTexture;
            
            if (minimapImage != null)
            {
                minimapImage.texture = minimapTexture;
            }
        }
        
        private void SetupMinimapCanvas()
        {
            if (minimapRect != null)
            {
                minimapCanvas = minimapRect.GetComponentInParent<Canvas>();
            }
        }
        
        private void Update()
        {
            UpdateUnitIcons();
            HandleMinimapInput();
        }
        
        private void HandleMinimapInput()
        {
            if (!allowCameraControl || minimapRect == null) return;
            
            if (Input.GetMouseButtonDown(0) || Input.GetMouseButton(0))
            {
                if (RectTransformUtility.RectangleContainsScreenPoint(minimapRect, Input.mousePosition, minimapCanvas?.worldCamera))
                {
                    Vector2 localPoint;
                    RectTransformUtility.ScreenPointToLocalPointInRectangle(
                        minimapRect, Input.mousePosition, minimapCanvas?.worldCamera, out localPoint);
                    
                    // Convert to world position
                    Vector2 normalizedPos = new Vector2(
                        (localPoint.x / minimapRect.rect.width) + 0.5f,
                        (localPoint.y / minimapRect.rect.height) + 0.5f
                    );
                    
                    Vector3 worldPos = new Vector3(
                        normalizedPos.x * mapSize,
                        cameraHeight,
                        normalizedPos.y * mapSize
                    );
                    
                    MoveCameraToPosition(worldPos);
                }
            }
        }
        
        private void MoveCameraToPosition(Vector3 worldPos)
        {
            if (mainCamera != null)
            {
                Vector3 currentPos = mainCamera.transform.position;
                mainCamera.transform.position = new Vector3(worldPos.x, currentPos.y, worldPos.z);
            }
        }
        
        /// <summary>
        /// Register unit to show on minimap
        /// </summary>
        public void RegisterUnit(GameObject unit, int teamId)
        {
            if (unitIcons.ContainsKey(unit) || minimapIconPrefab == null || minimapRect == null)
                return;
            
            GameObject icon = Instantiate(minimapIconPrefab, minimapRect);
            Image iconImage = icon.GetComponent<Image>();
            
            if (iconImage != null)
            {
                iconImage.color = GetTeamColor(teamId);
            }
            
            unitIcons[unit] = icon;
        }
        
        /// <summary>
        /// Unregister unit from minimap
        /// </summary>
        public void UnregisterUnit(GameObject unit)
        {
            if (unitIcons.ContainsKey(unit))
            {
                Destroy(unitIcons[unit]);
                unitIcons.Remove(unit);
            }
        }
        
        private void UpdateUnitIcons()
        {
            List<GameObject> toRemove = new List<GameObject>();
            
            foreach (var kvp in unitIcons)
            {
                GameObject unit = kvp.Key;
                GameObject icon = kvp.Value;
                
                if (unit == null)
                {
                    toRemove.Add(unit);
                    if (icon != null) Destroy(icon);
                    continue;
                }
                
                // Convert world position to minimap position
                Vector3 worldPos = unit.transform.position;
                Vector2 normalizedPos = new Vector2(
                    worldPos.x / mapSize,
                    worldPos.z / mapSize
                );
                
                Vector2 minimapPos = new Vector2(
                    (normalizedPos.x - 0.5f) * minimapRect.rect.width,
                    (normalizedPos.y - 0.5f) * minimapRect.rect.height
                );
                
                RectTransform iconRect = icon.GetComponent<RectTransform>();
                if (iconRect != null)
                {
                    iconRect.anchoredPosition = minimapPos;
                }
            }
            
            // Clean up destroyed units
            foreach (GameObject unit in toRemove)
            {
                unitIcons.Remove(unit);
            }
        }
        
        private Color GetTeamColor(int teamId)
        {
            if (teamId == playerTeamId)
                return friendlyColor;
            else if (teamId < 0)
                return neutralColor;
            else
                return enemyColor;
        }
        
        /// <summary>
        /// Set map size dynamically
        /// </summary>
        public void SetMapSize(float size)
        {
            mapSize = size;
            if (minimapCamera != null)
            {
                minimapCamera.orthographicSize = mapSize / 2f;
                minimapCamera.transform.position = new Vector3(mapSize / 2f, 100f, mapSize / 2f);
            }
        }
    }
}'''
    
    def generate_minimap_icon(self) -> str:
        """
        Generate MinimapIcon component for units
        
        Features:
        - Auto-register with minimap
        - Team color
        - Icon size
        """
        
        return '''using UnityEngine;

namespace Game.RTS
{
    /// <summary>
    /// Component to show unit on minimap
    /// </summary>
    public class MinimapIcon : MonoBehaviour
    {
        [Header("Settings")]
        [SerializeField] private int teamId = 0;
        [SerializeField] private bool registerOnStart = true;
        
        private MinimapSystem minimap;
        
        public int TeamId => teamId;
        
        private void Start()
        {
            if (registerOnStart)
            {
                RegisterWithMinimap();
            }
        }
        
        /// <summary>
        /// Register this unit with the minimap
        /// </summary>
        public void RegisterWithMinimap()
        {
            if (minimap == null)
            {
                minimap = FindObjectOfType<MinimapSystem>();
            }
            
            if (minimap != null)
            {
                minimap.RegisterUnit(gameObject, teamId);
            }
        }
        
        private void OnDestroy()
        {
            if (minimap != null)
            {
                minimap.UnregisterUnit(gameObject);
            }
        }
    }
}'''
    
    def generate_all_fog_minimap_systems(self) -> dict:
        """Generate all fog of war and minimap systems"""
        
        return {
            "FogOfWar.cs": self.generate_fog_of_war(),
            "VisionProvider.cs": self.generate_vision_provider(),
            "MinimapSystem.cs": self.generate_minimap_system(),
            "MinimapIcon.cs": self.generate_minimap_icon()
        }


if __name__ == "__main__":
    generator = FogOfWarGenerator()
    
    print("Unity RTS Intelligence - Fog of War & Minimap Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. FogOfWar - Grid-based visibility")
    print("  2. VisionProvider - Unit/building vision")
    print("  3. MinimapSystem - Minimap camera & UI")
    print("  4. MinimapIcon - Unit icons on minimap")
    print("\n" + "=" * 60)
