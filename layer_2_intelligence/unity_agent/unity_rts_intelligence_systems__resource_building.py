"""
Unity RTS Intelligence - Resource & Building Systems
Module #163

Provides RTS resource management and building construction:
- Resource collection (gold, wood, food, etc.)
- Resource storage & limits
- Building placement system
- Build queues
- Building requirements
- Upgrade systems
"""


class ResourceBuildingGenerator:
    """Generate Unity C# code for RTS resources and buildings"""
    
    def __init__(self):
        self.namespace = "Game.RTS"
    
    def generate_resource_manager(self) -> str:
        """
        Generate ResourceManager for economy management
        
        Features:
        - Multiple resource types
        - Resource storage limits
        - Income/expense tracking
        - Team-based resources
        - Resource events
        """
        
        return '''using UnityEngine;
using UnityEngine.Events;
using System.Collections.Generic;

namespace Game.RTS
{
    /// <summary>
    /// Manages RTS resources (gold, wood, food, etc.)
    /// </summary>
    public class ResourceManager : MonoBehaviour
    {
        [Header("Starting Resources")]
        [SerializeField] private int startingGold = 500;
        [SerializeField] private int startingWood = 200;
        [SerializeField] private int startingFood = 100;
        [SerializeField] private int startingStone = 100;
        
        [Header("Resource Limits")]
        [SerializeField] private int maxGold = 10000;
        [SerializeField] private int maxWood = 10000;
        [SerializeField] private int maxFood = 200;
        [SerializeField] private int maxStone = 10000;
        
        [Header("Income")]
        [SerializeField] private bool enablePassiveIncome = false;
        [SerializeField] private float incomeInterval = 10f;
        [SerializeField] private int passiveGoldIncome = 10;
        
        [Header("Events")]
        public UnityEvent<ResourceType, int> onResourceChanged;
        public UnityEvent<ResourceType> onResourceLimitReached;
        public UnityEvent<ResourceType> onResourceDepleted;
        
        private Dictionary<ResourceType, int> resources = new Dictionary<ResourceType, int>();
        private Dictionary<ResourceType, int> resourceLimits = new Dictionary<ResourceType, int>();
        
        private float nextIncomeTime;
        
        public static ResourceManager Instance { get; private set; }
        
        private void Awake()
        {
            if (Instance == null)
            {
                Instance = this;
            }
            else
            {
                Destroy(gameObject);
                return;
            }
            
            InitializeResources();
        }
        
        private void InitializeResources()
        {
            resources[ResourceType.Gold] = startingGold;
            resources[ResourceType.Wood] = startingWood;
            resources[ResourceType.Food] = startingFood;
            resources[ResourceType.Stone] = startingStone;
            
            resourceLimits[ResourceType.Gold] = maxGold;
            resourceLimits[ResourceType.Wood] = maxWood;
            resourceLimits[ResourceType.Food] = maxFood;
            resourceLimits[ResourceType.Stone] = maxStone;
            
            nextIncomeTime = Time.time + incomeInterval;
        }
        
        private void Update()
        {
            if (enablePassiveIncome && Time.time >= nextIncomeTime)
            {
                AddResource(ResourceType.Gold, passiveGoldIncome);
                nextIncomeTime = Time.time + incomeInterval;
            }
        }
        
        /// <summary>
        /// Add resources
        /// </summary>
        public bool AddResource(ResourceType type, int amount)
        {
            if (amount <= 0) return false;
            
            int current = resources[type];
            int limit = resourceLimits[type];
            int newAmount = Mathf.Min(current + amount, limit);
            
            resources[type] = newAmount;
            onResourceChanged?.Invoke(type, newAmount);
            
            if (newAmount >= limit)
            {
                onResourceLimitReached?.Invoke(type);
            }
            
            return true;
        }
        
        /// <summary>
        /// Remove resources
        /// </summary>
        public bool RemoveResource(ResourceType type, int amount)
        {
            if (amount <= 0) return false;
            
            int current = resources[type];
            
            if (current < amount)
            {
                return false; // Not enough resources
            }
            
            resources[type] = current - amount;
            onResourceChanged?.Invoke(type, resources[type]);
            
            if (resources[type] == 0)
            {
                onResourceDepleted?.Invoke(type);
            }
            
            return true;
        }
        
        /// <summary>
        /// Check if player has enough resources
        /// </summary>
        public bool HasResources(ResourceCost cost)
        {
            if (cost.goldCost > 0 && resources[ResourceType.Gold] < cost.goldCost)
                return false;
            
            if (cost.woodCost > 0 && resources[ResourceType.Wood] < cost.woodCost)
                return false;
            
            if (cost.foodCost > 0 && resources[ResourceType.Food] < cost.foodCost)
                return false;
            
            if (cost.stoneCost > 0 && resources[ResourceType.Stone] < cost.stoneCost)
                return false;
            
            return true;
        }
        
        /// <summary>
        /// Spend resources (all or nothing)
        /// </summary>
        public bool SpendResources(ResourceCost cost)
        {
            if (!HasResources(cost))
            {
                return false;
            }
            
            if (cost.goldCost > 0) RemoveResource(ResourceType.Gold, cost.goldCost);
            if (cost.woodCost > 0) RemoveResource(ResourceType.Wood, cost.woodCost);
            if (cost.foodCost > 0) RemoveResource(ResourceType.Food, cost.foodCost);
            if (cost.stoneCost > 0) RemoveResource(ResourceType.Stone, cost.stoneCost);
            
            return true;
        }
        
        /// <summary>
        /// Get current resource amount
        /// </summary>
        public int GetResource(ResourceType type)
        {
            return resources[type];
        }
        
        /// <summary>
        /// Set resource limit
        /// </summary>
        public void SetResourceLimit(ResourceType type, int limit)
        {
            resourceLimits[type] = limit;
            
            // Cap current amount if over limit
            if (resources[type] > limit)
            {
                resources[type] = limit;
                onResourceChanged?.Invoke(type, resources[type]);
            }
        }
        
        /// <summary>
        /// Get resource limit
        /// </summary>
        public int GetResourceLimit(ResourceType type)
        {
            return resourceLimits[type];
        }
    }
    
    public enum ResourceType
    {
        Gold,
        Wood,
        Food,
        Stone
    }
    
    [System.Serializable]
    public class ResourceCost
    {
        public int goldCost;
        public int woodCost;
        public int foodCost;
        public int stoneCost;
        
        public ResourceCost(int gold = 0, int wood = 0, int food = 0, int stone = 0)
        {
            goldCost = gold;
            woodCost = wood;
            foodCost = food;
            stoneCost = stone;
        }
        
        public bool IsZero()
        {
            return goldCost == 0 && woodCost == 0 && foodCost == 0 && stoneCost == 0;
        }
    }
}'''
    
    def generate_resource_gatherer(self) -> str:
        """
        Generate ResourceGatherer for harvesting resources
        
        Features:
        - Gather from resource nodes
        - Carry capacity
        - Return to dropoff point
        - Auto-gather loop
        - Different gather rates per resource
        """
        
        return '''using UnityEngine;
using UnityEngine.AI;

namespace Game.RTS
{
    /// <summary>
    /// Worker unit that gathers resources
    /// </summary>
    public class ResourceGatherer : MonoBehaviour
    {
        [Header("Gathering")]
        [SerializeField] private float gatherRange = 2f;
        [SerializeField] private float gatherRate = 1f; // Per second
        [SerializeField] private int carryCapacity = 10;
        
        [Header("Movement")]
        [SerializeField] private NavMeshAgent agent;
        [SerializeField] private float dropoffRange = 3f;
        
        private ResourceNode targetNode;
        private Building dropoffBuilding;
        private int carriedAmount = 0;
        private ResourceType carriedType;
        private GathererState state = GathererState.Idle;
        
        private float nextGatherTime;
        
        public GathererState State => state;
        public int CarriedAmount => carriedAmount;
        
        private void Awake()
        {
            if (agent == null)
            {
                agent = GetComponent<NavMeshAgent>();
            }
        }
        
        private void Update()
        {
            switch (state)
            {
                case GathererState.MovingToResource:
                    UpdateMovingToResource();
                    break;
                case GathererState.Gathering:
                    UpdateGathering();
                    break;
                case GathererState.MovingToDropoff:
                    UpdateMovingToDropoff();
                    break;
                case GathererState.Dropping:
                    UpdateDropping();
                    break;
            }
        }
        
        /// <summary>
        /// Command to gather from resource node
        /// </summary>
        public void GatherResource(ResourceNode node, Building dropoff)
        {
            if (node == null || dropoff == null) return;
            
            targetNode = node;
            dropoffBuilding = dropoff;
            carriedType = node.ResourceType;
            
            state = GathererState.MovingToResource;
            agent.SetDestination(node.transform.position);
        }
        
        private void UpdateMovingToResource()
        {
            if (targetNode == null)
            {
                state = GathererState.Idle;
                return;
            }
            
            float distance = Vector3.Distance(transform.position, targetNode.transform.position);
            
            if (distance <= gatherRange)
            {
                state = GathererState.Gathering;
                agent.ResetPath();
                nextGatherTime = Time.time;
            }
        }
        
        private void UpdateGathering()
        {
            if (targetNode == null || targetNode.IsEmpty)
            {
                // Resource depleted, find new node or return
                if (carriedAmount > 0)
                {
                    ReturnToDropoff();
                }
                else
                {
                    state = GathererState.Idle;
                }
                return;
            }
            
            if (Time.time >= nextGatherTime)
            {
                int gathered = targetNode.Harvest(1);
                carriedAmount += gathered;
                nextGatherTime = Time.time + (1f / gatherRate);
                
                if (carriedAmount >= carryCapacity)
                {
                    ReturnToDropoff();
                }
            }
        }
        
        private void ReturnToDropoff()
        {
            if (dropoffBuilding == null)
            {
                state = GathererState.Idle;
                carriedAmount = 0;
                return;
            }
            
            state = GathererState.MovingToDropoff;
            agent.SetDestination(dropoffBuilding.transform.position);
        }
        
        private void UpdateMovingToDropoff()
        {
            if (dropoffBuilding == null)
            {
                state = GathererState.Idle;
                carriedAmount = 0;
                return;
            }
            
            float distance = Vector3.Distance(transform.position, dropoffBuilding.transform.position);
            
            if (distance <= dropoffRange)
            {
                state = GathererState.Dropping;
                agent.ResetPath();
                DropoffResources();
            }
        }
        
        private void UpdateDropping()
        {
            // After dropping, return to gathering
            if (targetNode != null && !targetNode.IsEmpty)
            {
                state = GathererState.MovingToResource;
                agent.SetDestination(targetNode.transform.position);
            }
            else
            {
                state = GathererState.Idle;
            }
        }
        
        private void DropoffResources()
        {
            ResourceManager.Instance.AddResource(carriedType, carriedAmount);
            carriedAmount = 0;
        }
    }
    
    public enum GathererState
    {
        Idle,
        MovingToResource,
        Gathering,
        MovingToDropoff,
        Dropping
    }
}'''
    
    def generate_resource_node(self) -> str:
        """
        Generate ResourceNode (minable resources)
        
        Features:
        - Resource type
        - Amount available
        - Regeneration
        - Depletion
        """
        
        return '''using UnityEngine;

namespace Game.RTS
{
    /// <summary>
    /// Resource node that can be harvested (gold mine, tree, etc.)
    /// </summary>
    public class ResourceNode : MonoBehaviour
    {
        [Header("Resource Settings")]
        [SerializeField] private ResourceType resourceType = ResourceType.Gold;
        [SerializeField] private int startingAmount = 1000;
        [SerializeField] private bool infiniteResource = false;
        
        [Header("Regeneration")]
        [SerializeField] private bool regenerates = false;
        [SerializeField] private float regenRate = 1f; // Per second
        [SerializeField] private int maxAmount = 1000;
        
        [Header("Visual")]
        [SerializeField] private GameObject depletedVisual;
        
        private int currentAmount;
        private float nextRegenTime;
        
        public ResourceType ResourceType => resourceType;
        public int CurrentAmount => currentAmount;
        public bool IsEmpty => currentAmount <= 0 && !infiniteResource;
        
        private void Start()
        {
            currentAmount = startingAmount;
            nextRegenTime = Time.time + 1f;
            
            if (depletedVisual != null)
            {
                depletedVisual.SetActive(false);
            }
        }
        
        private void Update()
        {
            if (regenerates && currentAmount < maxAmount && Time.time >= nextRegenTime)
            {
                currentAmount += Mathf.FloorToInt(regenRate);
                currentAmount = Mathf.Min(currentAmount, maxAmount);
                nextRegenTime = Time.time + 1f;
                
                UpdateVisuals();
            }
        }
        
        /// <summary>
        /// Harvest resources from this node
        /// </summary>
        public int Harvest(int amount)
        {
            if (infiniteResource)
            {
                return amount;
            }
            
            int harvested = Mathf.Min(amount, currentAmount);
            currentAmount -= harvested;
            
            UpdateVisuals();
            
            return harvested;
        }
        
        private void UpdateVisuals()
        {
            if (depletedVisual != null)
            {
                depletedVisual.SetActive(IsEmpty);
            }
        }
    }
}'''
    
    def generate_building_placer(self) -> str:
        """
        Generate BuildingPlacer for construction
        
        Features:
        - Ghost preview
        - Placement validation
        - Collision checking
        - Grid snapping
        - Build cost validation
        """
        
        return '''using UnityEngine;
using UnityEngine.EventSystems;

namespace Game.RTS
{
    /// <summary>
    /// Handles building placement in RTS
    /// </summary>
    public class BuildingPlacer : MonoBehaviour
    {
        [Header("Placement")]
        [SerializeField] private Camera mainCamera;
        [SerializeField] private LayerMask groundLayer;
        [SerializeField] private LayerMask obstructionLayer;
        
        [Header("Grid")]
        [SerializeField] private bool useGridSnapping = true;
        [SerializeField] private float gridSize = 1f;
        
        [Header("Preview")]
        [SerializeField] private Material validPlacementMaterial;
        [SerializeField] private Material invalidPlacementMaterial;
        
        private GameObject currentBuildingPreview;
        private BuildingData buildingToPlace;
        private bool isPlacing = false;
        private bool canPlace = false;
        
        public bool IsPlacing => isPlacing;
        
        private void Awake()
        {
            if (mainCamera == null)
            {
                mainCamera = Camera.main;
            }
        }
        
        private void Update()
        {
            if (isPlacing)
            {
                UpdateBuildingPreview();
                HandlePlacementInput();
            }
        }
        
        /// <summary>
        /// Start placing a building
        /// </summary>
        public void StartPlacing(BuildingData building)
        {
            if (building == null || building.prefab == null) return;
            
            // Check if player has resources
            if (!ResourceManager.Instance.HasResources(building.cost))
            {
                Debug.Log("Not enough resources!");
                return;
            }
            
            buildingToPlace = building;
            isPlacing = true;
            
            // Create preview
            currentBuildingPreview = Instantiate(building.prefab);
            
            // Make preview transparent
            SetupPreviewMaterials(currentBuildingPreview);
        }
        
        /// <summary>
        /// Cancel building placement
        /// </summary>
        public void CancelPlacement()
        {
            if (currentBuildingPreview != null)
            {
                Destroy(currentBuildingPreview);
            }
            
            isPlacing = false;
            buildingToPlace = null;
        }
        
        private void UpdateBuildingPreview()
        {
            if (currentBuildingPreview == null) return;
            
            Ray ray = mainCamera.ScreenPointToRay(Input.mousePosition);
            RaycastHit hit;
            
            if (Physics.Raycast(ray, out hit, 1000f, groundLayer))
            {
                Vector3 position = hit.point;
                
                // Snap to grid
                if (useGridSnapping)
                {
                    position.x = Mathf.Round(position.x / gridSize) * gridSize;
                    position.z = Mathf.Round(position.z / gridSize) * gridSize;
                }
                
                currentBuildingPreview.transform.position = position;
                
                // Check if placement is valid
                canPlace = IsValidPlacement(position);
                UpdatePreviewMaterial(canPlace);
            }
        }
        
        private bool IsValidPlacement(Vector3 position)
        {
            // Check for obstructions
            Collider[] colliders = Physics.OverlapBox(
                position + Vector3.up * 0.5f,
                buildingToPlace.size / 2f,
                Quaternion.identity,
                obstructionLayer
            );
            
            // Ignore preview collider
            foreach (Collider col in colliders)
            {
                if (col.gameObject != currentBuildingPreview)
                {
                    return false;
                }
            }
            
            // Check if on UI
            if (EventSystem.current != null && EventSystem.current.IsPointerOverGameObject())
            {
                return false;
            }
            
            return true;
        }
        
        private void HandlePlacementInput()
        {
            // Place building
            if (Input.GetMouseButtonDown(0) && canPlace)
            {
                PlaceBuilding();
            }
            
            // Cancel placement
            if (Input.GetMouseButtonDown(1) || Input.GetKeyDown(KeyCode.Escape))
            {
                CancelPlacement();
            }
            
            // Rotate building
            if (Input.GetKeyDown(KeyCode.R))
            {
                currentBuildingPreview.transform.Rotate(Vector3.up, 90f);
            }
        }
        
        private void PlaceBuilding()
        {
            // Spend resources
            if (!ResourceManager.Instance.SpendResources(buildingToPlace.cost))
            {
                Debug.Log("Not enough resources!");
                return;
            }
            
            // Create actual building
            Vector3 position = currentBuildingPreview.transform.position;
            Quaternion rotation = currentBuildingPreview.transform.rotation;
            
            GameObject building = Instantiate(buildingToPlace.prefab, position, rotation);
            
            // Initialize building component
            Building buildingComponent = building.GetComponent<Building>();
            if (buildingComponent != null)
            {
                buildingComponent.Initialize(buildingToPlace);
            }
            
            // Cleanup preview
            Destroy(currentBuildingPreview);
            currentBuildingPreview = null;
            
            // Continue placing if shift is held
            if (Input.GetKey(KeyCode.LeftShift))
            {
                StartPlacing(buildingToPlace);
            }
            else
            {
                isPlacing = false;
                buildingToPlace = null;
            }
        }
        
        private void SetupPreviewMaterials(GameObject preview)
        {
            Renderer[] renderers = preview.GetComponentsInChildren<Renderer>();
            foreach (Renderer renderer in renderers)
            {
                Material[] mats = renderer.materials;
                for (int i = 0; i < mats.Length; i++)
                {
                    mats[i] = validPlacementMaterial;
                }
                renderer.materials = mats;
            }
            
            // Disable colliders on preview
            Collider[] colliders = preview.GetComponentsInChildren<Collider>();
            foreach (Collider col in colliders)
            {
                col.enabled = false;
            }
        }
        
        private void UpdatePreviewMaterial(bool valid)
        {
            if (currentBuildingPreview == null) return;
            
            Material mat = valid ? validPlacementMaterial : invalidPlacementMaterial;
            
            Renderer[] renderers = currentBuildingPreview.GetComponentsInChildren<Renderer>();
            foreach (Renderer renderer in renderers)
            {
                Material[] mats = renderer.materials;
                for (int i = 0; i < mats.Length; i++)
                {
                    mats[i] = mat;
                }
                renderer.materials = mats;
            }
        }
    }
}'''
    
    def generate_building(self) -> str:
        """
        Generate Building component with build queue
        
        Features:
        - Construction time
        - Build queue
        - Unit production
        - Building upgrades
        - Health/destruction
        """
        
        return '''using UnityEngine;
using UnityEngine.Events;
using System.Collections.Generic;

namespace Game.RTS
{
    /// <summary>
    /// RTS building with construction and production
    /// </summary>
    public class Building : MonoBehaviour
    {
        [Header("Building Info")]
        [SerializeField] private string buildingName = "Building";
        [SerializeField] private int teamId = 0;
        [SerializeField] private BuildingType buildingType = BuildingType.Base;
        
        [Header("Construction")]
        [SerializeField] private float constructionTime = 10f;
        [SerializeField] private GameObject constructionVisual;
        [SerializeField] private GameObject completedVisual;
        
        [Header("Production")]
        [SerializeField] private bool canProduceUnits = false;
        [SerializeField] private int maxQueueSize = 5;
        [SerializeField] private Transform rallyPoint;
        
        [Header("Health")]
        [SerializeField] private float maxHealth = 1000f;
        [SerializeField] private bool invulnerableWhileBuilding = true;
        
        [Header("Events")]
        public UnityEvent onConstructionComplete;
        public UnityEvent onDestroyed;
        
        private BuildingData buildingData;
        private float currentHealth;
        private float constructionProgress = 0f;
        private bool isConstructed = false;
        
        private Queue<UnitData> productionQueue = new Queue<UnitData>();
        private UnitData currentProduction;
        private float productionProgress = 0f;
        
        public bool IsConstructed => isConstructed;
        public float ConstructionProgress => constructionProgress;
        public int QueueSize => productionQueue.Count;
        public string BuildingName => buildingName;
        
        private void Start()
        {
            currentHealth = maxHealth;
            UpdateVisuals();
        }
        
        private void Update()
        {
            if (!isConstructed)
            {
                UpdateConstruction();
            }
            else if (canProduceUnits)
            {
                UpdateProduction();
            }
        }
        
        /// <summary>
        /// Initialize building
        /// </summary>
        public void Initialize(BuildingData data)
        {
            buildingData = data;
            buildingName = data.buildingName;
            constructionTime = data.constructionTime;
        }
        
        private void UpdateConstruction()
        {
            constructionProgress += Time.deltaTime / constructionTime;
            
            if (constructionProgress >= 1f)
            {
                CompleteConstruction();
            }
        }
        
        private void CompleteConstruction()
        {
            isConstructed = true;
            constructionProgress = 1f;
            
            UpdateVisuals();
            onConstructionComplete?.Invoke();
        }
        
        private void UpdateVisuals()
        {
            if (constructionVisual != null)
            {
                constructionVisual.SetActive(!isConstructed);
            }
            
            if (completedVisual != null)
            {
                completedVisual.SetActive(isConstructed);
            }
        }
        
        /// <summary>
        /// Add unit to production queue
        /// </summary>
        public bool QueueUnit(UnitData unit)
        {
            if (!canProduceUnits || !isConstructed)
                return false;
            
            if (productionQueue.Count >= maxQueueSize)
                return false;
            
            // Check resources
            if (!ResourceManager.Instance.HasResources(unit.cost))
                return false;
            
            // Spend resources
            if (!ResourceManager.Instance.SpendResources(unit.cost))
                return false;
            
            productionQueue.Enqueue(unit);
            
            // Start production if idle
            if (currentProduction == null)
            {
                StartNextProduction();
            }
            
            return true;
        }
        
        private void UpdateProduction()
        {
            if (currentProduction == null) return;
            
            productionProgress += Time.deltaTime / currentProduction.productionTime;
            
            if (productionProgress >= 1f)
            {
                CompleteProduction();
            }
        }
        
        private void StartNextProduction()
        {
            if (productionQueue.Count == 0)
            {
                currentProduction = null;
                productionProgress = 0f;
                return;
            }
            
            currentProduction = productionQueue.Dequeue();
            productionProgress = 0f;
        }
        
        private void CompleteProduction()
        {
            // Spawn unit
            Vector3 spawnPos = rallyPoint != null ? rallyPoint.position : transform.position + transform.forward * 3f;
            
            GameObject unit = Instantiate(currentProduction.prefab, spawnPos, Quaternion.identity);
            
            // Set unit team
            SelectableUnit selectable = unit.GetComponent<SelectableUnit>();
            if (selectable != null)
            {
                // Team assignment would go here
            }
            
            // Start next production
            StartNextProduction();
        }
        
        /// <summary>
        /// Take damage
        /// </summary>
        public void TakeDamage(float damage)
        {
            if (invulnerableWhileBuilding && !isConstructed)
                return;
            
            currentHealth -= damage;
            
            if (currentHealth <= 0)
            {
                DestroyBuilding();
            }
        }
        
        private void DestroyBuilding()
        {
            onDestroyed?.Invoke();
            Destroy(gameObject);
        }
        
        /// <summary>
        /// Set rally point
        /// </summary>
        public void SetRallyPoint(Vector3 position)
        {
            if (rallyPoint == null)
            {
                GameObject rallyObj = new GameObject("RallyPoint");
                rallyPoint = rallyObj.transform;
                rallyPoint.SetParent(transform);
            }
            
            rallyPoint.position = position;
        }
    }
    
    public enum BuildingType
    {
        Base,
        Barracks,
        Factory,
        Defense,
        Resource,
        Tech
    }
    
    [System.Serializable]
    public class BuildingData
    {
        public string buildingName;
        public GameObject prefab;
        public ResourceCost cost;
        public float constructionTime;
        public Vector3 size;
    }
    
    [System.Serializable]
    public class UnitData
    {
        public string unitName;
        public GameObject prefab;
        public ResourceCost cost;
        public float productionTime;
    }
}'''
    
    def generate_all_resource_building_systems(self) -> dict:
        """Generate all resource and building systems"""
        
        return {
            "ResourceManager.cs": self.generate_resource_manager(),
            "ResourceGatherer.cs": self.generate_resource_gatherer(),
            "ResourceNode.cs": self.generate_resource_node(),
            "BuildingPlacer.cs": self.generate_building_placer(),
            "Building.cs": self.generate_building()
        }


if __name__ == "__main__":
    generator = ResourceBuildingGenerator()
    
    print("Unity RTS Intelligence - Resource & Building Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. ResourceManager - Economy management")
    print("  2. ResourceGatherer - Worker units")
    print("  3. ResourceNode - Harvestable resources")
    print("  4. BuildingPlacer - Construction placement")
    print("  5. Building - Building component with production")
    print("\n" + "=" * 60)
