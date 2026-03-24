using UnityEngine;
using System.Collections.Generic;

namespace Game.AI
{
    /// <summary>
    /// Formation management for groups
    /// </summary>
    public class FormationManager : MonoBehaviour
    {
        [Header("Formation")]
        [SerializeField] private FormationType formationType = FormationType.Line;
        [SerializeField] private float spacing = 2f;
        [SerializeField] private Vector3 offset = Vector3.zero;
        
        private List<FormationSlot> slots = new List<FormationSlot>();
        private List<GameObject> members = new List<GameObject>();
        
        public Vector3 FormationCenter => transform.position + offset;
        public int MemberCount => members.Count;
        
        /// <summary>
        /// Add member to formation
        /// </summary>
        public void AddMember(GameObject member)
        {
            if (!members.Contains(member))
            {
                members.Add(member);
                UpdateFormation();
            }
        }
        
        /// <summary>
        /// Remove member from formation
        /// </summary>
        public void RemoveMember(GameObject member)
        {
            if (members.Remove(member))
            {
                UpdateFormation();
            }
        }
        
        /// <summary>
        /// Update formation pattern
        /// </summary>
        public void UpdateFormation()
        {
            slots.Clear();
            
            switch (formationType)
            {
                case FormationType.Line:
                    CreateLineFormation();
                    break;
                case FormationType.Column:
                    CreateColumnFormation();
                    break;
                case FormationType.Wedge:
                    CreateWedgeFormation();
                    break;
                case FormationType.Circle:
                    CreateCircleFormation();
                    break;
                case FormationType.Box:
                    CreateBoxFormation();
                    break;
            }
            
            AssignSlots();
        }
        
        private void CreateLineFormation()
        {
            int count = members.Count;
            float totalWidth = (count - 1) * spacing;
            float startX = -totalWidth / 2f;
            
            for (int i = 0; i < count; i++)
            {
                Vector3 localPos = new Vector3(startX + i * spacing, 0f, 0f);
                Vector3 worldPos = transform.TransformPoint(localPos + offset);
                slots.Add(new FormationSlot(worldPos, transform.forward));
            }
        }
        
        private void CreateColumnFormation()
        {
            for (int i = 0; i < members.Count; i++)
            {
                Vector3 localPos = new Vector3(0f, 0f, -i * spacing);
                Vector3 worldPos = transform.TransformPoint(localPos + offset);
                slots.Add(new FormationSlot(worldPos, transform.forward));
            }
        }
        
        private void CreateWedgeFormation()
        {
            int count = members.Count;
            int row = 0;
            int posInRow = 0;
            
            for (int i = 0; i < count; i++)
            {
                float x = (posInRow - row / 2f) * spacing;
                float z = -row * spacing;
                
                Vector3 localPos = new Vector3(x, 0f, z);
                Vector3 worldPos = transform.TransformPoint(localPos + offset);
                slots.Add(new FormationSlot(worldPos, transform.forward));
                
                posInRow++;
                if (posInRow > row)
                {
                    row++;
                    posInRow = 0;
                }
            }
        }
        
        private void CreateCircleFormation()
        {
            int count = members.Count;
            float angleStep = 360f / count;
            float radius = count * spacing / (2f * Mathf.PI);
            
            for (int i = 0; i < count; i++)
            {
                float angle = i * angleStep * Mathf.Deg2Rad;
                Vector3 localPos = new Vector3(
                    Mathf.Cos(angle) * radius,
                    0f,
                    Mathf.Sin(angle) * radius
                );
                Vector3 worldPos = transform.TransformPoint(localPos + offset);
                Vector3 forward = (FormationCenter - worldPos).normalized;
                slots.Add(new FormationSlot(worldPos, forward));
            }
        }
        
        private void CreateBoxFormation()
        {
            int count = members.Count;
            int sideLength = Mathf.CeilToInt(Mathf.Sqrt(count));
            
            for (int i = 0; i < count; i++)
            {
                int row = i / sideLength;
                int col = i % sideLength;
                
                Vector3 localPos = new Vector3(
                    (col - sideLength / 2f) * spacing,
                    0f,
                    (row - sideLength / 2f) * spacing
                );
                Vector3 worldPos = transform.TransformPoint(localPos + offset);
                slots.Add(new FormationSlot(worldPos, transform.forward));
            }
        }
        
        private void AssignSlots()
        {
            for (int i = 0; i < members.Count && i < slots.Count; i++)
            {
                FormationSlot slot = slots[i];
                GameObject member = members[i];
                
                slot.AssignedMember = member;
                
                // Notify member of its slot
                var mover = member.GetComponent<FormationMover>();
                if (mover != null)
                {
                    mover.SetTargetSlot(slot);
                }
            }
        }
        
        /// <summary>
        /// Set formation type
        /// </summary>
        public void SetFormationType(FormationType type)
        {
            if (formationType != type)
            {
                formationType = type;
                UpdateFormation();
            }
        }
        
        /// <summary>
        /// Get all formation slots
        /// </summary>
        public List<FormationSlot> GetSlots()
        {
            return new List<FormationSlot>(slots);
        }
        
        private void OnDrawGizmos()
        {
            if (slots == null || slots.Count == 0)
                return;
            
            // Draw formation center
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(FormationCenter, 0.5f);
            
            // Draw slots
            Gizmos.color = Color.green;
            foreach (var slot in slots)
            {
                Gizmos.DrawWireSphere(slot.Position, 0.3f);
                Gizmos.DrawRay(slot.Position, slot.Forward);
            }
            
            // Draw connections
            Gizmos.color = Color.blue;
            foreach (var slot in slots)
            {
                if (slot.AssignedMember != null)
                {
                    Gizmos.DrawLine(slot.Position, slot.AssignedMember.transform.position);
                }
            }
        }
    }
    
    public enum FormationType
    {
        Line,
        Column,
        Wedge,
        Circle,
        Box
    }
    
    [System.Serializable]
    public class FormationSlot
    {
        public Vector3 Position;
        public Vector3 Forward;
        public GameObject AssignedMember;
        
        public FormationSlot(Vector3 position, Vector3 forward)
        {
            Position = position;
            Forward = forward;
        }
    }
    
    /// <summary>
    /// Component for moving to formation slot
    /// </summary>
    public class FormationMover : MonoBehaviour
    {
        [Header("Movement")]
        [SerializeField] private float moveSpeed = 5f;
        [SerializeField] private float arrivalDistance = 0.5f;
        
        private FormationSlot targetSlot;
        private SteeringBehaviors steering;
        
        public bool IsInFormation => targetSlot != null && 
            Vector3.Distance(transform.position, targetSlot.Position) < arrivalDistance;
        
        private void Awake()
        {
            steering = GetComponent<SteeringBehaviors>();
            if (steering == null)
                steering = gameObject.AddComponent<SteeringBehaviors>();
        }
        
        private void Update()
        {
            if (targetSlot != null)
            {
                Vector3 steer = steering.Arrive(targetSlot.Position);
                steering.ApplySteering(steer, Time.deltaTime);
                
                // Match formation facing
                if (IsInFormation)
                {
                    transform.forward = Vector3.Lerp(transform.forward, targetSlot.Forward, Time.deltaTime * 2f);
                }
            }
        }
        
        public void SetTargetSlot(FormationSlot slot)
        {
            targetSlot = slot;
        }
    }
}