"""
Unity RTS Intelligence - Unit Selection & Formation Systems
Module #163

Provides RTS-specific unit selection and formation systems:
- Single and multi-unit selection
- Drag-box selection
- Unit formation patterns
- Group selection
- Selection UI/feedback
"""


class UnitSelectionGenerator:
    """Generate Unity C# code for RTS unit selection and formations"""
    
    def __init__(self):
        self.namespace = "Game.RTS"
    
    def generate_selectable_unit(self) -> str:
        """
        Generate SelectableUnit component for RTS units
        
        Features:
        - Selectable by mouse click
        - Selection highlight
        - Selection callbacks
        - Team/faction support
        """
        
        return '''using UnityEngine;
using UnityEngine.Events;

namespace Game.RTS
{
    /// <summary>
    /// Makes a unit selectable in RTS gameplay
    /// </summary>
    public class SelectableUnit : MonoBehaviour
    {
        [Header("Selection Settings")]
        [SerializeField] private GameObject selectionIndicator;
        [SerializeField] private Material highlightMaterial;
        [SerializeField] private bool isSelectable = true;
        [SerializeField] private int teamId = 0;
        
        [Header("Unit Info")]
        [SerializeField] private string unitName = "Unit";
        [SerializeField] private Sprite unitIcon;
        [SerializeField] private UnitType unitType = UnitType.Infantry;
        
        [Header("Events")]
        public UnityEvent onSelected;
        public UnityEvent onDeselected;
        public UnityEvent onHover;
        
        private bool isSelected = false;
        private bool isHovered = false;
        private Material originalMaterial;
        private Renderer unitRenderer;
        
        public bool IsSelected => isSelected;
        public bool IsSelectable => isSelectable;
        public int TeamId => teamId;
        public string UnitName => unitName;
        public UnitType UnitType => unitType;
        
        private void Awake()
        {
            unitRenderer = GetComponentInChildren<Renderer>();
            if (unitRenderer != null)
            {
                originalMaterial = unitRenderer.material;
            }
            
            if (selectionIndicator != null)
            {
                selectionIndicator.SetActive(false);
            }
        }
        
        /// <summary>
        /// Select this unit
        /// </summary>
        public void Select()
        {
            if (!isSelectable || isSelected) return;
            
            isSelected = true;
            
            if (selectionIndicator != null)
            {
                selectionIndicator.SetActive(true);
            }
            
            onSelected?.Invoke();
        }
        
        /// <summary>
        /// Deselect this unit
        /// </summary>
        public void Deselect()
        {
            if (!isSelected) return;
            
            isSelected = false;
            
            if (selectionIndicator != null)
            {
                selectionIndicator.SetActive(false);
            }
            
            if (unitRenderer != null && originalMaterial != null)
            {
                unitRenderer.material = originalMaterial;
            }
            
            onDeselected?.Invoke();
        }
        
        /// <summary>
        /// Highlight unit on hover
        /// </summary>
        public void Highlight()
        {
            if (isHovered) return;
            
            isHovered = true;
            
            if (unitRenderer != null && highlightMaterial != null && !isSelected)
            {
                unitRenderer.material = highlightMaterial;
            }
            
            onHover?.Invoke();
        }
        
        /// <summary>
        /// Remove highlight
        /// </summary>
        public void Unhighlight()
        {
            if (!isHovered) return;
            
            isHovered = false;
            
            if (unitRenderer != null && originalMaterial != null && !isSelected)
            {
                unitRenderer.material = originalMaterial;
            }
        }
        
        /// <summary>
        /// Check if unit is on the same team
        /// </summary>
        public bool IsSameTeam(int otherTeamId)
        {
            return teamId == otherTeamId;
        }
    }
    
    public enum UnitType
    {
        Infantry,
        Vehicle,
        Air,
        Building,
        Hero
    }
}'''
    
    def generate_selection_manager(self) -> str:
        """
        Generate RTSSelectionManager for handling unit selection
        
        Features:
        - Single click selection
        - Drag-box selection
        - Multi-select with Shift
        - Deselect all
        - Selection groups (1-9 keys)
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.RTS
{
    /// <summary>
    /// Manages RTS unit selection with drag-box and multi-select
    /// </summary>
    public class RTSSelectionManager : MonoBehaviour
    {
        [Header("Selection Settings")]
        [SerializeField] private LayerMask selectableLayer;
        [SerializeField] private Camera mainCamera;
        [SerializeField] private bool allowMultiSelect = true;
        [SerializeField] private int playerTeamId = 0;
        
        [Header("Drag Box")]
        [SerializeField] private RectTransform selectionBox;
        [SerializeField] private Canvas selectionCanvas;
        
        [Header("Selection Groups")]
        [SerializeField] private bool enableSelectionGroups = true;
        
        private List<SelectableUnit> selectedUnits = new List<SelectableUnit>();
        private Dictionary<int, List<SelectableUnit>> selectionGroups = new Dictionary<int, List<SelectableUnit>>();
        
        private Vector2 dragStartPos;
        private bool isDragging = false;
        
        public List<SelectableUnit> SelectedUnits => selectedUnits;
        public int SelectedCount => selectedUnits.Count;
        
        private void Awake()
        {
            if (mainCamera == null)
            {
                mainCamera = Camera.main;
            }
            
            if (selectionBox != null)
            {
                selectionBox.gameObject.SetActive(false);
            }
            
            // Initialize selection groups
            for (int i = 0; i < 10; i++)
            {
                selectionGroups[i] = new List<SelectableUnit>();
            }
        }
        
        private void Update()
        {
            HandleMouseSelection();
            HandleSelectionGroups();
        }
        
        private void HandleMouseSelection()
        {
            // Start drag selection
            if (Input.GetMouseButtonDown(0))
            {
                dragStartPos = Input.mousePosition;
                isDragging = false;
            }
            
            // Update drag box
            if (Input.GetMouseButton(0))
            {
                Vector2 currentPos = Input.mousePosition;
                float dragDistance = Vector2.Distance(dragStartPos, currentPos);
                
                if (dragDistance > 10f) // Threshold to start drag
                {
                    isDragging = true;
                    UpdateSelectionBox(dragStartPos, currentPos);
                }
            }
            
            // Complete selection
            if (Input.GetMouseButtonUp(0))
            {
                if (isDragging)
                {
                    // Drag box selection
                    SelectUnitsInBox(dragStartPos, Input.mousePosition);
                }
                else
                {
                    // Single click selection
                    SelectUnitAtMousePosition();
                }
                
                isDragging = false;
                if (selectionBox != null)
                {
                    selectionBox.gameObject.SetActive(false);
                }
            }
            
            // Right click - deselect all
            if (Input.GetMouseButtonDown(1) && Input.GetKey(KeyCode.LeftControl))
            {
                DeselectAll();
            }
        }
        
        private void SelectUnitAtMousePosition()
        {
            Ray ray = mainCamera.ScreenPointToRay(Input.mousePosition);
            RaycastHit hit;
            
            if (Physics.Raycast(ray, out hit, 1000f, selectableLayer))
            {
                SelectableUnit unit = hit.collider.GetComponent<SelectableUnit>();
                
                if (unit != null && unit.IsSelectable && unit.IsSameTeam(playerTeamId))
                {
                    bool isShiftHeld = Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift);
                    
                    if (allowMultiSelect && isShiftHeld)
                    {
                        // Add to selection
                        if (!selectedUnits.Contains(unit))
                        {
                            unit.Select();
                            selectedUnits.Add(unit);
                        }
                        else
                        {
                            // Deselect if already selected
                            unit.Deselect();
                            selectedUnits.Remove(unit);
                        }
                    }
                    else
                    {
                        // Replace selection
                        DeselectAll();
                        unit.Select();
                        selectedUnits.Add(unit);
                    }
                }
            }
        }
        
        private void SelectUnitsInBox(Vector2 start, Vector2 end)
        {
            bool isShiftHeld = Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift);
            
            if (!isShiftHeld)
            {
                DeselectAll();
            }
            
            Rect selectionRect = GetScreenRect(start, end);
            
            SelectableUnit[] allUnits = FindObjectsOfType<SelectableUnit>();
            
            foreach (SelectableUnit unit in allUnits)
            {
                if (!unit.IsSelectable || !unit.IsSameTeam(playerTeamId))
                    continue;
                
                Vector2 screenPos = mainCamera.WorldToScreenPoint(unit.transform.position);
                
                if (selectionRect.Contains(screenPos))
                {
                    if (!selectedUnits.Contains(unit))
                    {
                        unit.Select();
                        selectedUnits.Add(unit);
                    }
                }
            }
        }
        
        private void UpdateSelectionBox(Vector2 start, Vector2 end)
        {
            if (selectionBox == null) return;
            
            selectionBox.gameObject.SetActive(true);
            
            Vector2 boxStart = start;
            Vector2 boxEnd = end;
            
            Vector2 center = (boxStart + boxEnd) / 2f;
            Vector2 size = new Vector2(Mathf.Abs(boxEnd.x - boxStart.x), Mathf.Abs(boxEnd.y - boxStart.y));
            
            selectionBox.position = center;
            selectionBox.sizeDelta = size;
        }
        
        private Rect GetScreenRect(Vector2 start, Vector2 end)
        {
            float minX = Mathf.Min(start.x, end.x);
            float maxX = Mathf.Max(start.x, end.x);
            float minY = Mathf.Min(start.y, end.y);
            float maxY = Mathf.Max(start.y, end.y);
            
            return new Rect(minX, minY, maxX - minX, maxY - minY);
        }
        
        private void HandleSelectionGroups()
        {
            if (!enableSelectionGroups) return;
            
            bool isCtrlHeld = Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl);
            
            // Save selection group (Ctrl + 1-9)
            if (isCtrlHeld)
            {
                for (int i = 1; i <= 9; i++)
                {
                    if (Input.GetKeyDown(KeyCode.Alpha0 + i))
                    {
                        SaveSelectionGroup(i);
                    }
                }
            }
            else
            {
                // Recall selection group (1-9)
                for (int i = 1; i <= 9; i++)
                {
                    if (Input.GetKeyDown(KeyCode.Alpha0 + i))
                    {
                        RecallSelectionGroup(i);
                    }
                }
            }
        }
        
        /// <summary>
        /// Save current selection to group
        /// </summary>
        public void SaveSelectionGroup(int groupNumber)
        {
            if (groupNumber < 0 || groupNumber > 9) return;
            
            selectionGroups[groupNumber] = new List<SelectableUnit>(selectedUnits);
            Debug.Log($"Saved {selectedUnits.Count} units to group {groupNumber}");
        }
        
        /// <summary>
        /// Recall selection group
        /// </summary>
        public void RecallSelectionGroup(int groupNumber)
        {
            if (groupNumber < 0 || groupNumber > 9) return;
            
            List<SelectableUnit> group = selectionGroups[groupNumber];
            
            if (group.Count == 0) return;
            
            DeselectAll();
            
            foreach (SelectableUnit unit in group)
            {
                if (unit != null && unit.IsSelectable)
                {
                    unit.Select();
                    selectedUnits.Add(unit);
                }
            }
            
            // Clean up destroyed units
            selectionGroups[groupNumber] = group.Where(u => u != null).ToList();
        }
        
        /// <summary>
        /// Deselect all units
        /// </summary>
        public void DeselectAll()
        {
            foreach (SelectableUnit unit in selectedUnits)
            {
                if (unit != null)
                {
                    unit.Deselect();
                }
            }
            
            selectedUnits.Clear();
        }
        
        /// <summary>
        /// Get units of specific type from selection
        /// </summary>
        public List<SelectableUnit> GetSelectedUnitsOfType(UnitType type)
        {
            return selectedUnits.Where(u => u.UnitType == type).ToList();
        }
    }
}'''
    
    def generate_formation_system(self) -> str:
        """
        Generate FormationSystem for unit formations
        
        Features:
        - Line formation
        - Box formation
        - Circle formation
        - Wedge formation
        - Custom spacing
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.RTS
{
    /// <summary>
    /// Handles RTS unit formations (line, box, circle, wedge)
    /// </summary>
    public class FormationSystem : MonoBehaviour
    {
        [Header("Formation Settings")]
        [SerializeField] private FormationType defaultFormation = FormationType.Line;
        [SerializeField] private float unitSpacing = 2f;
        [SerializeField] private float rowSpacing = 2.5f;
        
        [Header("Debug")]
        [SerializeField] private bool showFormationGizmos = true;
        [SerializeField] private Color gizmoColor = Color.cyan;
        
        private List<Vector3> formationPositions = new List<Vector3>();
        
        /// <summary>
        /// Calculate formation positions for units
        /// </summary>
        public List<Vector3> GetFormationPositions(Vector3 center, Vector3 forward, int unitCount, FormationType formation)
        {
            formationPositions.Clear();
            
            switch (formation)
            {
                case FormationType.Line:
                    CalculateLineFormation(center, forward, unitCount);
                    break;
                case FormationType.Box:
                    CalculateBoxFormation(center, forward, unitCount);
                    break;
                case FormationType.Circle:
                    CalculateCircleFormation(center, unitCount);
                    break;
                case FormationType.Wedge:
                    CalculateWedgeFormation(center, forward, unitCount);
                    break;
            }
            
            return new List<Vector3>(formationPositions);
        }
        
        private void CalculateLineFormation(Vector3 center, Vector3 forward, int unitCount)
        {
            Vector3 right = Vector3.Cross(Vector3.up, forward).normalized;
            
            float totalWidth = (unitCount - 1) * unitSpacing;
            Vector3 startPos = center - right * (totalWidth / 2f);
            
            for (int i = 0; i < unitCount; i++)
            {
                Vector3 pos = startPos + right * (i * unitSpacing);
                formationPositions.Add(pos);
            }
        }
        
        private void CalculateBoxFormation(Vector3 center, Vector3 forward, int unitCount)
        {
            int columns = Mathf.CeilToInt(Mathf.Sqrt(unitCount));
            int rows = Mathf.CeilToInt((float)unitCount / columns);
            
            Vector3 right = Vector3.Cross(Vector3.up, forward).normalized;
            
            float totalWidth = (columns - 1) * unitSpacing;
            float totalDepth = (rows - 1) * rowSpacing;
            
            Vector3 startPos = center - right * (totalWidth / 2f) - forward * (totalDepth / 2f);
            
            int unitIndex = 0;
            for (int row = 0; row < rows; row++)
            {
                for (int col = 0; col < columns; col++)
                {
                    if (unitIndex >= unitCount) break;
                    
                    Vector3 pos = startPos + right * (col * unitSpacing) + forward * (row * rowSpacing);
                    formationPositions.Add(pos);
                    
                    unitIndex++;
                }
            }
        }
        
        private void CalculateCircleFormation(Vector3 center, int unitCount)
        {
            float radius = (unitCount * unitSpacing) / (2f * Mathf.PI);
            float angleStep = 360f / unitCount;
            
            for (int i = 0; i < unitCount; i++)
            {
                float angle = i * angleStep * Mathf.Deg2Rad;
                Vector3 offset = new Vector3(Mathf.Cos(angle), 0, Mathf.Sin(angle)) * radius;
                formationPositions.Add(center + offset);
            }
        }
        
        private void CalculateWedgeFormation(Vector3 center, Vector3 forward, int unitCount)
        {
            Vector3 right = Vector3.Cross(Vector3.up, forward).normalized;
            
            int currentRow = 0;
            int unitsPlaced = 0;
            
            while (unitsPlaced < unitCount)
            {
                int unitsInRow = currentRow + 1;
                
                for (int i = 0; i < unitsInRow && unitsPlaced < unitCount; i++)
                {
                    float rowOffset = currentRow * rowSpacing;
                    float lateralOffset = (i - unitsInRow / 2f) * unitSpacing;
                    
                    Vector3 pos = center + forward * rowOffset + right * lateralOffset;
                    formationPositions.Add(pos);
                    
                    unitsPlaced++;
                }
                
                currentRow++;
            }
        }
        
        /// <summary>
        /// Assign units to formation positions
        /// </summary>
        public void AssignUnitsToFormation(List<GameObject> units, Vector3 center, Vector3 forward, FormationType formation)
        {
            List<Vector3> positions = GetFormationPositions(center, forward, units.Count, formation);
            
            // Assign closest unit to each position (simple assignment)
            for (int i = 0; i < units.Count && i < positions.Count; i++)
            {
                // Here you would move units to positions
                // This could integrate with a movement/pathfinding system
                Debug.DrawLine(units[i].transform.position, positions[i], Color.green, 2f);
            }
        }
        
        private void OnDrawGizmos()
        {
            if (!showFormationGizmos || formationPositions.Count == 0) return;
            
            Gizmos.color = gizmoColor;
            
            foreach (Vector3 pos in formationPositions)
            {
                Gizmos.DrawWireSphere(pos, 0.5f);
            }
        }
    }
    
    public enum FormationType
    {
        Line,
        Box,
        Circle,
        Wedge
    }
}'''
    
    def generate_all_selection_systems(self) -> dict:
        """Generate all unit selection systems"""
        
        return {
            "SelectableUnit.cs": self.generate_selectable_unit(),
            "RTSSelectionManager.cs": self.generate_selection_manager(),
            "FormationSystem.cs": self.generate_formation_system()
        }


if __name__ == "__main__":
    generator = UnitSelectionGenerator()
    
    print("Unity RTS Intelligence - Unit Selection Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. SelectableUnit - Unit selection component")
    print("  2. RTSSelectionManager - Drag-box & multi-select")
    print("  3. FormationSystem - Unit formations")
    print("\n" + "=" * 60)
