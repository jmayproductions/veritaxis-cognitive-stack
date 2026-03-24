"""
Animation & Procedural Systems Generator for Unity

Generates advanced animation & procedural systems:
- IK (Inverse Kinematics)
- Procedural animation
- Animation blending
- Look-at systems
- Procedural generation (terrain, dungeons, etc.)
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum


class AnimationSystemType(Enum):
    """Animation system types"""
    IK = "ik"
    PROCEDURAL_ANIM = "procedural_anim"
    LOOK_AT = "look_at"
    FOOT_IK = "foot_ik"
    PROCEDURAL_TERRAIN = "procedural_terrain"
    DUNGEON_GENERATOR = "dungeon_generator"


@dataclass
class AnimationScript:
    """Generated animation script"""
    filename: str
    namespace: str
    class_name: str
    base_class: str
    code: str
    dependencies: List[str]


class AnimationProceduralGenerator:
    """Generates Unity animation & procedural systems"""
    
    def __init__(self):
        pass
    
    def generate_ik_system(self, project_name: str) -> AnimationScript:
        """Generate IK (Inverse Kinematics) system"""
        
        code = '''    public class IKSystem : MonoBehaviour
    {
        [Header("IK Targets")]
        [SerializeField] private Transform leftHandTarget;
        [SerializeField] private Transform rightHandTarget;
        [SerializeField] private Transform leftFootTarget;
        [SerializeField] private Transform rightFootTarget;
        [SerializeField] private Transform lookAtTarget;
        
        [Header("IK Weights")]
        [Range(0, 1)]
        [SerializeField] private float leftHandWeight = 1f;
        [Range(0, 1)]
        [SerializeField] private float rightHandWeight = 1f;
        [Range(0, 1)]
        [SerializeField] private float leftFootWeight = 1f;
        [Range(0, 1)]
        [SerializeField] private float rightFootWeight = 1f;
        [Range(0, 1)]
        [SerializeField] private float lookAtWeight = 1f;
        
        [Header("Body IK")]
        [Range(0, 1)]
        [SerializeField] private float bodyWeight = 0.5f;
        [Range(0, 1)]
        [SerializeField] private float headWeight = 1f;
        [Range(0, 1)]
        [SerializeField] private float eyesWeight = 1f;
        [Range(0, 1)]
        [SerializeField] private float clampWeight = 0.5f;
        
        private Animator animator;
        
        private void Start()
        {
            animator = GetComponent<Animator>();
        }
        
        private void OnAnimatorIK(int layerIndex)
        {
            if (animator == null) return;
            
            // Hand IK
            if (leftHandTarget != null)
            {
                animator.SetIKPositionWeight(AvatarIKGoal.LeftHand, leftHandWeight);
                animator.SetIKRotationWeight(AvatarIKGoal.LeftHand, leftHandWeight);
                animator.SetIKPosition(AvatarIKGoal.LeftHand, leftHandTarget.position);
                animator.SetIKRotation(AvatarIKGoal.LeftHand, leftHandTarget.rotation);
            }
            
            if (rightHandTarget != null)
            {
                animator.SetIKPositionWeight(AvatarIKGoal.RightHand, rightHandWeight);
                animator.SetIKRotationWeight(AvatarIKGoal.RightHand, rightHandWeight);
                animator.SetIKPosition(AvatarIKGoal.RightHand, rightHandTarget.position);
                animator.SetIKRotation(AvatarIKGoal.RightHand, rightHandTarget.rotation);
            }
            
            // Foot IK
            if (leftFootTarget != null)
            {
                animator.SetIKPositionWeight(AvatarIKGoal.LeftFoot, leftFootWeight);
                animator.SetIKRotationWeight(AvatarIKGoal.LeftFoot, leftFootWeight);
                animator.SetIKPosition(AvatarIKGoal.LeftFoot, leftFootTarget.position);
                animator.SetIKRotation(AvatarIKGoal.LeftFoot, leftFootTarget.rotation);
            }
            
            if (rightFootTarget != null)
            {
                animator.SetIKPositionWeight(AvatarIKGoal.RightFoot, rightFootWeight);
                animator.SetIKRotationWeight(AvatarIKGoal.RightFoot, rightFootWeight);
                animator.SetIKPosition(AvatarIKGoal.RightFoot, rightFootTarget.position);
                animator.SetIKRotation(AvatarIKGoal.RightFoot, rightFootTarget.rotation);
            }
            
            // Look At IK
            if (lookAtTarget != null)
            {
                animator.SetLookAtWeight(lookAtWeight, bodyWeight, headWeight, eyesWeight, clampWeight);
                animator.SetLookAtPosition(lookAtTarget.position);
            }
        }
        
        // Public API
        public void SetHandTarget(bool isLeft, Transform target, float weight = 1f)
        {
            if (isLeft)
            {
                leftHandTarget = target;
                leftHandWeight = weight;
            }
            else
            {
                rightHandTarget = target;
                rightHandWeight = weight;
            }
        }
        
        public void SetFootTarget(bool isLeft, Transform target, float weight = 1f)
        {
            if (isLeft)
            {
                leftFootTarget = target;
                leftFootWeight = weight;
            }
            else
            {
                rightFootTarget = target;
                rightFootWeight = weight;
            }
        }
        
        public void SetLookAtTarget(Transform target, float weight = 1f)
        {
            lookAtTarget = target;
            lookAtWeight = weight;
        }
    }'''
        
        return AnimationScript(
            filename="IKSystem.cs",
            namespace=f"{project_name}.Animation",
            class_name="IKSystem",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine"
            ]
        )
    
    def generate_foot_ik(self, project_name: str) -> AnimationScript:
        """Generate procedural foot IK for terrain adaptation"""
        
        code = '''    public class FootIK : MonoBehaviour
    {
        [Header("Foot Settings")]
        [SerializeField] private LayerMask groundLayer;
        [SerializeField] private float raycastDistance = 1.5f;
        [SerializeField] private float footHeight = 0.1f;
        [SerializeField] private float smoothSpeed = 5f;
        
        [Header("IK Weights")]
        [Range(0, 1)]
        [SerializeField] private float ikWeight = 1f;
        
        private Animator animator;
        private Vector3 leftFootPosition, rightFootPosition;
        private Quaternion leftFootRotation, rightFootRotation;
        private float leftFootIKWeight, rightFootIKWeight;
        
        private void Start()
        {
            animator = GetComponent<Animator>();
        }
        
        private void Update()
        {
            if (animator == null) return;
            
            // Get foot bone positions
            Vector3 leftFootPos = animator.GetBoneTransform(HumanBodyBones.LeftFoot).position;
            Vector3 rightFootPos = animator.GetBoneTransform(HumanBodyBones.RightFoot).position;
            
            // Raycast to find ground
            RaycastHit leftHit, rightHit;
            bool leftGrounded = Physics.Raycast(leftFootPos + Vector3.up, Vector3.down, out leftHit, raycastDistance, groundLayer);
            bool rightGrounded = Physics.Raycast(rightFootPos + Vector3.up, Vector3.down, out rightHit, raycastDistance, groundLayer);
            
            // Update left foot
            if (leftGrounded)
            {
                leftFootPosition = Vector3.Lerp(leftFootPosition, leftHit.point + Vector3.up * footHeight, Time.deltaTime * smoothSpeed);
                leftFootRotation = Quaternion.Lerp(leftFootRotation, Quaternion.LookRotation(transform.forward, leftHit.normal), Time.deltaTime * smoothSpeed);
                leftFootIKWeight = Mathf.Lerp(leftFootIKWeight, ikWeight, Time.deltaTime * smoothSpeed);
            }
            else
            {
                leftFootIKWeight = Mathf.Lerp(leftFootIKWeight, 0f, Time.deltaTime * smoothSpeed);
            }
            
            // Update right foot
            if (rightGrounded)
            {
                rightFootPosition = Vector3.Lerp(rightFootPosition, rightHit.point + Vector3.up * footHeight, Time.deltaTime * smoothSpeed);
                rightFootRotation = Quaternion.Lerp(rightFootRotation, Quaternion.LookRotation(transform.forward, rightHit.normal), Time.deltaTime * smoothSpeed);
                rightFootIKWeight = Mathf.Lerp(rightFootIKWeight, ikWeight, Time.deltaTime * smoothSpeed);
            }
            else
            {
                rightFootIKWeight = Mathf.Lerp(rightFootIKWeight, 0f, Time.deltaTime * smoothSpeed);
            }
        }
        
        private void OnAnimatorIK(int layerIndex)
        {
            if (animator == null) return;
            
            // Apply left foot IK
            animator.SetIKPositionWeight(AvatarIKGoal.LeftFoot, leftFootIKWeight);
            animator.SetIKRotationWeight(AvatarIKGoal.LeftFoot, leftFootIKWeight);
            animator.SetIKPosition(AvatarIKGoal.LeftFoot, leftFootPosition);
            animator.SetIKRotation(AvatarIKGoal.LeftFoot, leftFootRotation);
            
            // Apply right foot IK
            animator.SetIKPositionWeight(AvatarIKGoal.RightFoot, rightFootIKWeight);
            animator.SetIKRotationWeight(AvatarIKGoal.RightFoot, rightFootIKWeight);
            animator.SetIKPosition(AvatarIKGoal.RightFoot, rightFootPosition);
            animator.SetIKRotation(AvatarIKGoal.RightFoot, rightFootRotation);
        }
    }'''
        
        return AnimationScript(
            filename="FootIK.cs",
            namespace=f"{project_name}.Animation",
            class_name="FootIK",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine"
            ]
        )
    
    def generate_look_at_system(self, project_name: str) -> AnimationScript:
        """Generate smooth look-at system"""
        
        code = '''    public class LookAtSystem : MonoBehaviour
    {
        [Header("Target")]
        [SerializeField] private Transform lookAtTarget;
        [SerializeField] private bool autoFindPlayer = true;
        
        [Header("Settings")]
        [SerializeField] private float rotationSpeed = 5f;
        [SerializeField] private float maxAngle = 80f;
        [SerializeField] private bool headOnly = false;
        
        [Header("Constraints")]
        [SerializeField] private bool constrainHorizontal = false;
        [SerializeField] private bool constrainVertical = false;
        [Range(-180, 180)]
        [SerializeField] private float minHorizontalAngle = -90f;
        [Range(-180, 180)]
        [SerializeField] private float maxHorizontalAngle = 90f;
        [Range(-90, 90)]
        [SerializeField] private float minVerticalAngle = -45f;
        [Range(-90, 90)]
        [SerializeField] private float maxVerticalAngle = 45f;
        
        private Transform headTransform;
        private Animator animator;
        private Quaternion initialRotation;
        
        private void Start()
        {
            animator = GetComponent<Animator>();
            
            if (animator != null)
            {
                headTransform = animator.GetBoneTransform(HumanBodyBones.Head);
            }
            
            if (headTransform != null)
            {
                initialRotation = headTransform.localRotation;
            }
            
            if (autoFindPlayer && lookAtTarget == null)
            {
                GameObject player = GameObject.FindGameObjectWithTag("Player");
                if (player != null)
                {
                    lookAtTarget = player.transform;
                }
            }
        }
        
        private void LateUpdate()
        {
            if (lookAtTarget == null) return;
            
            Transform targetTransform = headOnly && headTransform != null ? headTransform : transform;
            
            // Calculate direction to target
            Vector3 direction = lookAtTarget.position - targetTransform.position;
            
            // Check if target is within angle limit
            float angle = Vector3.Angle(transform.forward, direction);
            if (angle > maxAngle) return;
            
            // Calculate target rotation
            Quaternion targetRotation = Quaternion.LookRotation(direction);
            
            // Apply constraints
            if (constrainHorizontal || constrainVertical)
            {
                Vector3 eulerAngles = targetRotation.eulerAngles;
                
                if (constrainHorizontal)
                {
                    float yAngle = eulerAngles.y;
                    if (yAngle > 180f) yAngle -= 360f;
                    yAngle = Mathf.Clamp(yAngle, minHorizontalAngle, maxHorizontalAngle);
                    eulerAngles.y = yAngle;
                }
                
                if (constrainVertical)
                {
                    float xAngle = eulerAngles.x;
                    if (xAngle > 180f) xAngle -= 360f;
                    xAngle = Mathf.Clamp(xAngle, minVerticalAngle, maxVerticalAngle);
                    eulerAngles.x = xAngle;
                }
                
                targetRotation = Quaternion.Euler(eulerAngles);
            }
            
            // Smoothly rotate towards target
            if (headOnly && headTransform != null)
            {
                headTransform.rotation = Quaternion.Slerp(
                    headTransform.rotation,
                    targetRotation,
                    Time.deltaTime * rotationSpeed
                );
            }
            else
            {
                transform.rotation = Quaternion.Slerp(
                    transform.rotation,
                    targetRotation,
                    Time.deltaTime * rotationSpeed
                );
            }
        }
        
        public void SetTarget(Transform target)
        {
            lookAtTarget = target;
        }
        
        public void ClearTarget()
        {
            lookAtTarget = null;
            
            if (headTransform != null)
            {
                headTransform.localRotation = initialRotation;
            }
        }
    }'''
        
        return AnimationScript(
            filename="LookAtSystem.cs",
            namespace=f"{project_name}.Animation",
            class_name="LookAtSystem",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine"
            ]
        )
    
    def generate_procedural_terrain(self, project_name: str) -> AnimationScript:
        """Generate procedural terrain generator using Perlin noise"""
        
        code = '''    public class ProceduralTerrain : MonoBehaviour
    {
        [Header("Terrain Settings")]
        [SerializeField] private int width = 256;
        [SerializeField] private int height = 256;
        [SerializeField] private float scale = 20f;
        [SerializeField] private float heightMultiplier = 10f;
        
        [Header("Noise Settings")]
        [SerializeField] private int octaves = 4;
        [SerializeField] private float persistence = 0.5f;
        [SerializeField] private float lacunarity = 2f;
        [SerializeField] private int seed = 0;
        [SerializeField] private Vector2 offset = Vector2.zero;
        
        [Header("Material")]
        [SerializeField] private Material terrainMaterial;
        
        private Terrain terrain;
        private TerrainData terrainData;
        
        private void Start()
        {
            GenerateTerrain();
        }
        
        public void GenerateTerrain()
        {
            // Create terrain data
            terrainData = new TerrainData();
            terrainData.heightmapResolution = width + 1;
            terrainData.size = new Vector3(width, heightMultiplier, height);
            
            // Generate height map
            float[,] heights = GenerateHeights();
            terrainData.SetHeights(0, 0, heights);
            
            // Create terrain GameObject
            GameObject terrainObj = Terrain.CreateTerrainGameObject(terrainData);
            terrainObj.transform.SetParent(transform);
            terrainObj.transform.localPosition = Vector3.zero;
            
            terrain = terrainObj.GetComponent<Terrain>();
            
            if (terrainMaterial != null)
            {
                terrain.materialTemplate = terrainMaterial;
            }
            
            Debug.Log($"Generated terrain: {width}x{height}");
        }
        
        private float[,] GenerateHeights()
        {
            float[,] heights = new float[width, height];
            
            System.Random prng = new System.Random(seed);
            Vector2[] octaveOffsets = new Vector2[octaves];
            
            for (int i = 0; i < octaves; i++)
            {
                float offsetX = prng.Next(-100000, 100000) + offset.x;
                float offsetY = prng.Next(-100000, 100000) + offset.y;
                octaveOffsets[i] = new Vector2(offsetX, offsetY);
            }
            
            float maxHeight = float.MinValue;
            float minHeight = float.MaxValue;
            
            for (int y = 0; y < height; y++)
            {
                for (int x = 0; x < width; x++)
                {
                    float amplitude = 1f;
                    float frequency = 1f;
                    float noiseHeight = 0f;
                    
                    for (int i = 0; i < octaves; i++)
                    {
                        float sampleX = (x / scale) * frequency + octaveOffsets[i].x;
                        float sampleY = (y / scale) * frequency + octaveOffsets[i].y;
                        
                        float perlinValue = Mathf.PerlinNoise(sampleX, sampleY) * 2 - 1;
                        noiseHeight += perlinValue * amplitude;
                        
                        amplitude *= persistence;
                        frequency *= lacunarity;
                    }
                    
                    heights[x, y] = noiseHeight;
                    
                    if (noiseHeight > maxHeight) maxHeight = noiseHeight;
                    if (noiseHeight < minHeight) minHeight = noiseHeight;
                }
            }
            
            // Normalize heights to 0-1
            for (int y = 0; y < height; y++)
            {
                for (int x = 0; x < width; x++)
                {
                    heights[x, y] = Mathf.InverseLerp(minHeight, maxHeight, heights[x, y]);
                }
            }
            
            return heights;
        }
        
        public void Regenerate()
        {
            if (terrain != null)
            {
                DestroyImmediate(terrain.gameObject);
            }
            
            GenerateTerrain();
        }
        
        public float GetHeightAtPosition(Vector3 worldPosition)
        {
            if (terrain == null) return 0f;
            
            Vector3 localPos = worldPosition - terrain.transform.position;
            Vector3 normalizedPos = new Vector3(
                localPos.x / terrainData.size.x,
                0,
                localPos.z / terrainData.size.z
            );
            
            return terrain.SampleHeight(worldPosition);
        }
    }'''
        
        return AnimationScript(
            filename="ProceduralTerrain.cs",
            namespace=f"{project_name}.Procedural",
            class_name="ProceduralTerrain",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine"
            ]
        )
    
    def generate_dungeon_generator(self, project_name: str) -> AnimationScript:
        """Generate procedural dungeon generator"""
        
        code = '''    public class Room
    {
        public Vector2Int position;
        public Vector2Int size;
        public List<Room> connectedRooms = new List<Room>();
        
        public Room(Vector2Int pos, Vector2Int size)
        {
            this.position = pos;
            this.size = size;
        }
        
        public Vector2Int Center => position + size / 2;
    }
    
    public class DungeonGenerator : MonoBehaviour
    {
        [Header("Dungeon Settings")]
        [SerializeField] private int dungeonWidth = 50;
        [SerializeField] private int dungeonHeight = 50;
        [SerializeField] private int roomCount = 10;
        [SerializeField] private Vector2Int minRoomSize = new Vector2Int(5, 5);
        [SerializeField] private Vector2Int maxRoomSize = new Vector2Int(10, 10);
        
        [Header("Prefabs")]
        [SerializeField] private GameObject floorPrefab;
        [SerializeField] private GameObject wallPrefab;
        [SerializeField] private GameObject doorPrefab;
        
        [Header("Generation")]
        [SerializeField] private int seed = 0;
        [SerializeField] private bool generateOnStart = true;
        
        private List<Room> rooms = new List<Room>();
        private bool[,] dungeonGrid;
        
        private void Start()
        {
            if (generateOnStart)
            {
                GenerateDungeon();
            }
        }
        
        public void GenerateDungeon()
        {
            Random.InitState(seed);
            
            rooms.Clear();
            dungeonGrid = new bool[dungeonWidth, dungeonHeight];
            
            // Generate rooms
            GenerateRooms();
            
            // Connect rooms with corridors
            ConnectRooms();
            
            // Build dungeon mesh/objects
            BuildDungeon();
            
            Debug.Log($"Generated dungeon with {rooms.Count} rooms");
        }
        
        private void GenerateRooms()
        {
            int attempts = 0;
            int maxAttempts = roomCount * 10;
            
            while (rooms.Count < roomCount && attempts < maxAttempts)
            {
                attempts++;
                
                // Random room size
                int width = Random.Range(minRoomSize.x, maxRoomSize.x + 1);
                int height = Random.Range(minRoomSize.y, maxRoomSize.y + 1);
                
                // Random position
                int x = Random.Range(1, dungeonWidth - width - 1);
                int y = Random.Range(1, dungeonHeight - height - 1);
                
                Room newRoom = new Room(new Vector2Int(x, y), new Vector2Int(width, height));
                
                // Check for overlap
                bool overlaps = false;
                foreach (var room in rooms)
                {
                    if (RoomsOverlap(newRoom, room))
                    {
                        overlaps = true;
                        break;
                    }
                }
                
                if (!overlaps)
                {
                    rooms.Add(newRoom);
                    
                    // Mark room in grid
                    for (int ry = 0; ry < height; ry++)
                    {
                        for (int rx = 0; rx < width; rx++)
                        {
                            dungeonGrid[x + rx, y + ry] = true;
                        }
                    }
                }
            }
        }
        
        private bool RoomsOverlap(Room a, Room b)
        {
            return !(a.position.x + a.size.x + 1 < b.position.x ||
                    b.position.x + b.size.x + 1 < a.position.x ||
                    a.position.y + a.size.y + 1 < b.position.y ||
                    b.position.y + b.size.y + 1 < a.position.y);
        }
        
        private void ConnectRooms()
        {
            for (int i = 0; i < rooms.Count - 1; i++)
            {
                Room roomA = rooms[i];
                Room roomB = rooms[i + 1];
                
                CreateCorridor(roomA.Center, roomB.Center);
                
                roomA.connectedRooms.Add(roomB);
                roomB.connectedRooms.Add(roomA);
            }
        }
        
        private void CreateCorridor(Vector2Int start, Vector2Int end)
        {
            Vector2Int current = start;
            
            // Horizontal corridor
            while (current.x != end.x)
            {
                current.x += current.x < end.x ? 1 : -1;
                
                if (current.x >= 0 && current.x < dungeonWidth &&
                    current.y >= 0 && current.y < dungeonHeight)
                {
                    dungeonGrid[current.x, current.y] = true;
                }
            }
            
            // Vertical corridor
            while (current.y != end.y)
            {
                current.y += current.y < end.y ? 1 : -1;
                
                if (current.x >= 0 && current.x < dungeonWidth &&
                    current.y >= 0 && current.y < dungeonHeight)
                {
                    dungeonGrid[current.x, current.y] = true;
                }
            }
        }
        
        private void BuildDungeon()
        {
            // Clear existing dungeon
            foreach (Transform child in transform)
            {
                Destroy(child.gameObject);
            }
            
            // Create floor and walls
            for (int y = 0; y < dungeonHeight; y++)
            {
                for (int x = 0; x < dungeonWidth; x++)
                {
                    if (dungeonGrid[x, y])
                    {
                        // Floor
                        if (floorPrefab != null)
                        {
                            Vector3 pos = new Vector3(x, 0, y);
                            Instantiate(floorPrefab, pos, Quaternion.identity, transform);
                        }
                        
                        // Walls (check neighbors)
                        if (wallPrefab != null)
                        {
                            CheckAndPlaceWall(x, y);
                        }
                    }
                }
            }
        }
        
        private void CheckAndPlaceWall(int x, int y)
        {
            // Check each direction for wall placement
            Vector2Int[] directions = {
                new Vector2Int(0, 1),   // North
                new Vector2Int(1, 0),   // East
                new Vector2Int(0, -1),  // South
                new Vector2Int(-1, 0)   // West
            };
            
            foreach (var dir in directions)
            {
                int nx = x + dir.x;
                int ny = y + dir.y;
                
                if (nx < 0 || nx >= dungeonWidth || ny < 0 || ny >= dungeonHeight || !dungeonGrid[nx, ny])
                {
                    // Place wall
                    Vector3 pos = new Vector3(x, 0, y) + new Vector3(dir.x * 0.5f, 1, dir.y * 0.5f);
                    Quaternion rot = Quaternion.LookRotation(new Vector3(dir.x, 0, dir.y));
                    Instantiate(wallPrefab, pos, rot, transform);
                }
            }
        }
        
        public List<Room> GetRooms() => rooms;
        
        public Room GetRandomRoom()
        {
            if (rooms.Count == 0) return null;
            return rooms[Random.Range(0, rooms.Count)];
        }
    }'''
        
        return AnimationScript(
            filename="DungeonGenerator.cs",
            namespace=f"{project_name}.Procedural",
            class_name="DungeonGenerator",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "System.Collections.Generic"
            ]
        )
