"""
Unity AI System Intelligence - NPC & Squad Generator
Module #178

Generates NPC dialogue integration and squad coordination systems.
"""


class NPCSquadGenerator:
    """Generator for NPC and squad systems"""
    
    def generate_npc_controller(self) -> str:
        """
        Generate NPC Controller
        
        Combines AI with dialogue and interaction
        """
        return '''using UnityEngine;
using UnityEngine.Events;
using System;

/// <summary>
/// NPC Controller - Combines AI with dialogue and interaction
/// Part of Module #178: Unity AI System Intelligence
/// </summary>
public class NPCController : MonoBehaviour
{
    [Header("NPC Identity")]
    [SerializeField] private string npcName = "NPC";
    [SerializeField] private NPCType npcType = NPCType.Friendly;
    [SerializeField] private NPCRole npcRole = NPCRole.Civilian;
    
    [Header("Interaction")]
    [SerializeField] private float interactionRange = 3f;
    [SerializeField] private KeyCode interactKey = KeyCode.E;
    [SerializeField] private bool canInteract = true;
    [SerializeField] private GameObject interactionPrompt;
    
    [Header("Dialogue")]
    [SerializeField] private bool hasDialogue = false;
    [SerializeField] private string dialogueId;
    
    [Header("Trading")]
    [SerializeField] private bool canTrade = false;
    [SerializeField] private TradingSystem tradingSystem;
    
    [Header("Quests")]
    [SerializeField] private bool canGiveQuests = false;
    [SerializeField] private string[] availableQuests;
    
    [Header("State")]
    [SerializeField] private NPCState currentState = NPCState.Idle;
    [SerializeField] private Transform player;
    [SerializeField] private bool playerInRange = false;
    
    // Events
    public event Action OnInteractionStart;
    public event Action OnInteractionEnd;
    public event Action<string> OnDialogueStart;
    public event Action OnTradeStart;
    
    public enum NPCType
    {
        Friendly,
        Neutral,
        Hostile,
        Vendor,
        QuestGiver
    }
    
    public enum NPCRole
    {
        Civilian,
        Guard,
        Merchant,
        Trainer,
        QuestGiver,
        Enemy,
        Ally
    }
    
    public enum NPCState
    {
        Idle,
        Talking,
        Trading,
        Following,
        Combat,
        Fleeing
    }
    
    private AIController aiController;
    private ConversationManager conversationManager;
    
    private void Awake()
    {
        aiController = GetComponent<AIController>();
        conversationManager = FindObjectOfType<ConversationManager>();
        
        if (interactionPrompt != null)
        {
            interactionPrompt.SetActive(false);
        }
    }
    
    private void Start()
    {
        player = GameObject.FindGameObjectWithTag("Player")?.transform;
    }
    
    private void Update()
    {
        if (player == null || !canInteract) return;
        
        // Check player distance
        float distance = Vector3.Distance(transform.position, player.position);
        playerInRange = distance <= interactionRange;
        
        // Update interaction prompt
        if (interactionPrompt != null)
        {
            interactionPrompt.SetActive(playerInRange && currentState == NPCState.Idle);
        }
        
        // Handle interaction input
        if (playerInRange && Input.GetKeyDown(interactKey) && currentState == NPCState.Idle)
        {
            Interact();
        }
        
        // Face player when talking
        if (currentState == NPCState.Talking && playerInRange)
        {
            FacePlayer();
        }
    }
    
    /// <summary>
    /// Interact with NPC
    /// </summary>
    public void Interact()
    {
        if (!canInteract || currentState != NPCState.Idle)
        {
            return;
        }
        
        OnInteractionStart?.Invoke();
        
        // Stop AI movement
        if (aiController != null)
        {
            aiController.StopMoving();
        }
        
        // Start dialogue if available
        if (hasDialogue && !string.IsNullOrEmpty(dialogueId))
        {
            StartDialogue();
        }
        // Start trading if available
        else if (canTrade && tradingSystem != null)
        {
            StartTrading();
        }
        // Show quest options if available
        else if (canGiveQuests && availableQuests.Length > 0)
        {
            ShowQuestOptions();
        }
        else
        {
            // Default greeting
            Debug.Log($"{npcName}: Hello!");
        }
    }
    
    /// <summary>
    /// Start dialogue
    /// </summary>
    private void StartDialogue()
    {
        currentState = NPCState.Talking;
        
        if (conversationManager != null)
        {
            // Assumes ConversationManager from Module #175
            // conversationManager.StartConversation(dialogueId);
            OnDialogueStart?.Invoke(dialogueId);
        }
        
        Debug.Log($"Starting dialogue with {npcName}");
    }
    
    /// <summary>
    /// End dialogue
    /// </summary>
    public void EndDialogue()
    {
        if (currentState == NPCState.Talking)
        {
            currentState = NPCState.Idle;
            OnInteractionEnd?.Invoke();
        }
    }
    
    /// <summary>
    /// Start trading
    /// </summary>
    private void StartTrading()
    {
        currentState = NPCState.Trading;
        
        if (tradingSystem != null)
        {
            tradingSystem.StartTrading();
            OnTradeStart?.Invoke();
        }
    }
    
    /// <summary>
    /// End trading
    /// </summary>
    public void EndTrading()
    {
        if (currentState == NPCState.Trading)
        {
            currentState = NPCState.Idle;
            
            if (tradingSystem != null)
            {
                tradingSystem.EndTrading();
            }
            
            OnInteractionEnd?.Invoke();
        }
    }
    
    /// <summary>
    /// Show quest options
    /// </summary>
    private void ShowQuestOptions()
    {
        Debug.Log($"{npcName} has quests available:");
        
        foreach (var questId in availableQuests)
        {
            Debug.Log($"- {questId}");
            // TODO: Integrate with QuestManager from Module #174
        }
    }
    
    /// <summary>
    /// Face player
    /// </summary>
    private void FacePlayer()
    {
        if (player == null) return;
        
        Vector3 direction = (player.position - transform.position).normalized;
        direction.y = 0f;
        
        if (direction != Vector3.zero)
        {
            transform.rotation = Quaternion.Slerp(
                transform.rotation,
                Quaternion.LookRotation(direction),
                Time.deltaTime * 5f
            );
        }
    }
    
    /// <summary>
    /// Set NPC state
    /// </summary>
    public void SetState(NPCState newState)
    {
        currentState = newState;
    }
    
    /// <summary>
    /// Make NPC hostile
    /// </summary>
    public void MakeHostile()
    {
        npcType = NPCType.Hostile;
        currentState = NPCState.Combat;
        canInteract = false;
        
        if (aiController != null && player != null)
        {
            aiController.SetTarget(player);
        }
    }
    
    /// <summary>
    /// Make NPC friendly
    /// </summary>
    public void MakeFriendly()
    {
        npcType = NPCType.Friendly;
        currentState = NPCState.Idle;
        canInteract = true;
        
        if (aiController != null)
        {
            aiController.ClearTarget();
        }
    }
    
    /// <summary>
    /// Make NPC follow player
    /// </summary>
    public void Follow()
    {
        currentState = NPCState.Following;
        
        if (aiController != null && player != null)
        {
            aiController.MoveTo(player.position);
        }
    }
    
    /// <summary>
    /// Stop following
    /// </summary>
    public void StopFollowing()
    {
        if (currentState == NPCState.Following)
        {
            currentState = NPCState.Idle;
            
            if (aiController != null)
            {
                aiController.StopMoving();
            }
        }
    }
    
    public string GetNPCName() => npcName;
    public NPCType GetNPCType() => npcType;
    public NPCRole GetNPCRole() => npcRole;
    public NPCState GetCurrentState() => currentState;
    public bool CanInteract() => canInteract && currentState == NPCState.Idle;
    
    private void OnDrawGizmosSelected()
    {
        Gizmos.color = Color.green;
        Gizmos.DrawWireSphere(transform.position, interactionRange);
    }
}
'''
    
    def generate_squad_system(self) -> str:
        """
        Generate Squad System
        
        Coordinated group AI behavior
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

/// <summary>
/// Squad System - Coordinated group AI behavior
/// Part of Module #178: Unity AI System Intelligence
/// </summary>
public class SquadSystem : MonoBehaviour
{
    [Header("Squad Settings")]
    [SerializeField] private string squadName = "Squad";
    [SerializeField] private Transform squadLeader;
    [SerializeField] private List<AIController> squadMembers = new List<AIController>();
    [SerializeField] private int maxSquadSize = 5;
    
    [Header("Formation")]
    [SerializeField] private FormationType formationType = FormationType.Line;
    [SerializeField] private float formationSpacing = 2f;
    [SerializeField] private bool maintainFormation = true;
    
    [Header("Coordination")]
    [SerializeField] private bool shareTargets = true;
    [SerializeField] private bool focusFire = false;
    [SerializeField] private float communicationRange = 50f;
    
    [Header("Tactics")]
    [SerializeField] private SquadTactic currentTactic = SquadTactic.Defensive;
    [SerializeField] private Vector3 rallyPoint;
    [SerializeField] private bool hasRallyPoint = false;
    
    public enum FormationType
    {
        None,
        Line,
        Column,
        Wedge,
        Circle,
        Box
    }
    
    public enum SquadTactic
    {
        Defensive,
        Aggressive,
        Flanking,
        Covering,
        Retreating
    }
    
    private Transform currentTarget;
    private Dictionary<AIController, Vector3> formationPositions = new Dictionary<AIController, Vector3>();
    
    private void Update()
    {
        // Update formation if leader moves
        if (maintainFormation && squadLeader != null)
        {
            UpdateFormation();
        }
        
        // Share targets
        if (shareTargets)
        {
            ShareTargetInformation();
        }
        
        // Execute squad tactics
        ExecuteSquadTactic();
    }
    
    /// <summary>
    /// Add member to squad
    /// </summary>
    public bool AddMember(AIController member)
    {
        if (member == null || squadMembers.Contains(member))
        {
            return false;
        }
        
        if (squadMembers.Count >= maxSquadSize)
        {
            Debug.LogWarning($"Squad {squadName} is full!");
            return false;
        }
        
        squadMembers.Add(member);
        
        // Set leader if first member
        if (squadLeader == null)
        {
            squadLeader = member.transform;
        }
        
        UpdateFormation();
        
        return true;
    }
    
    /// <summary>
    /// Remove member from squad
    /// </summary>
    public void RemoveMember(AIController member)
    {
        if (squadMembers.Contains(member))
        {
            squadMembers.Remove(member);
            formationPositions.Remove(member);
            
            // Assign new leader if needed
            if (squadLeader == member.transform && squadMembers.Count > 0)
            {
                squadLeader = squadMembers[0].transform;
            }
        }
    }
    
    /// <summary>
    /// Update formation positions
    /// </summary>
    private void UpdateFormation()
    {
        if (squadLeader == null || squadMembers.Count == 0)
        {
            return;
        }
        
        formationPositions.Clear();
        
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
        
        // Move members to formation positions
        foreach (var kvp in formationPositions)
        {
            if (kvp.Key != null)
            {
                kvp.Key.MoveTo(kvp.Value);
            }
        }
    }
    
    /// <summary>
    /// Create line formation
    /// </summary>
    private void CreateLineFormation()
    {
        Vector3 right = squadLeader.right;
        int halfCount = squadMembers.Count / 2;
        
        for (int i = 0; i < squadMembers.Count; i++)
        {
            int offset = i - halfCount;
            Vector3 position = squadLeader.position + right * offset * formationSpacing;
            formationPositions[squadMembers[i]] = position;
        }
    }
    
    /// <summary>
    /// Create column formation
    /// </summary>
    private void CreateColumnFormation()
    {
        Vector3 back = -squadLeader.forward;
        
        for (int i = 0; i < squadMembers.Count; i++)
        {
            Vector3 position = squadLeader.position + back * i * formationSpacing;
            formationPositions[squadMembers[i]] = position;
        }
    }
    
    /// <summary>
    /// Create wedge formation
    /// </summary>
    private void CreateWedgeFormation()
    {
        for (int i = 0; i < squadMembers.Count; i++)
        {
            float row = Mathf.Floor(Mathf.Sqrt(i + 1));
            float col = i - (row * row);
            
            Vector3 position = squadLeader.position
                + squadLeader.right * (col - row / 2f) * formationSpacing
                - squadLeader.forward * row * formationSpacing;
            
            formationPositions[squadMembers[i]] = position;
        }
    }
    
    /// <summary>
    /// Create circle formation
    /// </summary>
    private void CreateCircleFormation()
    {
        float angleStep = 360f / squadMembers.Count;
        
        for (int i = 0; i < squadMembers.Count; i++)
        {
            float angle = i * angleStep * Mathf.Deg2Rad;
            Vector3 offset = new Vector3(Mathf.Cos(angle), 0f, Mathf.Sin(angle)) * formationSpacing;
            Vector3 position = squadLeader.position + offset;
            formationPositions[squadMembers[i]] = position;
        }
    }
    
    /// <summary>
    /// Create box formation
    /// </summary>
    private void CreateBoxFormation()
    {
        int side = Mathf.CeilToInt(Mathf.Sqrt(squadMembers.Count));
        
        for (int i = 0; i < squadMembers.Count; i++)
        {
            int row = i / side;
            int col = i % side;
            
            Vector3 position = squadLeader.position
                + squadLeader.right * (col - side / 2f) * formationSpacing
                - squadLeader.forward * row * formationSpacing;
            
            formationPositions[squadMembers[i]] = position;
        }
    }
    
    /// <summary>
    /// Share target information between squad members
    /// </summary>
    private void ShareTargetInformation()
    {
        // Collect all targets seen by squad members
        List<Transform> knownTargets = new List<Transform>();
        
        foreach (var member in squadMembers)
        {
            if (member != null && member.HasTarget())
            {
                Transform target = member.GetCurrentTarget();
                if (target != null && !knownTargets.Contains(target))
                {
                    knownTargets.Add(target);
                }
            }
        }
        
        // Assign targets to members without targets
        if (focusFire && knownTargets.Count > 0)
        {
            // All members focus on same target
            Transform focusTarget = GetPriorityTarget(knownTargets);
            
            foreach (var member in squadMembers)
            {
                if (member != null && !member.HasTarget())
                {
                    member.SetTarget(focusTarget);
                }
            }
        }
        else
        {
            // Distribute targets among members
            int targetIndex = 0;
            
            foreach (var member in squadMembers)
            {
                if (member != null && !member.HasTarget() && knownTargets.Count > 0)
                {
                    member.SetTarget(knownTargets[targetIndex % knownTargets.Count]);
                    targetIndex++;
                }
            }
        }
    }
    
    /// <summary>
    /// Get priority target (closest to leader)
    /// </summary>
    private Transform GetPriorityTarget(List<Transform> targets)
    {
        if (squadLeader == null || targets.Count == 0)
        {
            return null;
        }
        
        return targets
            .OrderBy(t => Vector3.Distance(squadLeader.position, t.position))
            .FirstOrDefault();
    }
    
    /// <summary>
    /// Execute squad tactic
    /// </summary>
    private void ExecuteSquadTactic()
    {
        switch (currentTactic)
        {
            case SquadTactic.Defensive:
                // Stay in formation, hold position
                maintainFormation = true;
                break;
                
            case SquadTactic.Aggressive:
                // Charge at targets
                maintainFormation = false;
                foreach (var member in squadMembers)
                {
                    if (member != null && member.HasTarget())
                    {
                        member.MoveToTarget();
                    }
                }
                break;
                
            case SquadTactic.Flanking:
                // Half squad goes left, half goes right
                ExecuteFlankingManeuver();
                break;
                
            case SquadTactic.Retreating:
                // Move to rally point
                if (hasRallyPoint)
                {
                    foreach (var member in squadMembers)
                    {
                        member?.MoveTo(rallyPoint);
                    }
                }
                break;
        }
    }
    
    /// <summary>
    /// Execute flanking maneuver
    /// </summary>
    private void ExecuteFlankingManeuver()
    {
        if (currentTarget == null) return;
        
        int halfCount = squadMembers.Count / 2;
        Vector3 toTarget = (currentTarget.position - squadLeader.position).normalized;
        Vector3 flankLeft = Quaternion.Euler(0, -45, 0) * toTarget * 10f;
        Vector3 flankRight = Quaternion.Euler(0, 45, 0) * toTarget * 10f;
        
        for (int i = 0; i < squadMembers.Count; i++)
        {
            if (squadMembers[i] == null) continue;
            
            Vector3 flankPosition = i < halfCount ?
                currentTarget.position + flankLeft :
                currentTarget.position + flankRight;
            
            squadMembers[i].MoveTo(flankPosition);
        }
    }
    
    /// <summary>
    /// Set squad tactic
    /// </summary>
    public void SetTactic(SquadTactic tactic)
    {
        currentTactic = tactic;
    }
    
    /// <summary>
    /// Set rally point
    /// </summary>
    public void SetRallyPoint(Vector3 point)
    {
        rallyPoint = point;
        hasRallyPoint = true;
    }
    
    /// <summary>
    /// Set formation type
    /// </summary>
    public void SetFormation(FormationType formation)
    {
        formationType = formation;
        UpdateFormation();
    }
    
    /// <summary>
    /// Set squad target
    /// </summary>
    public void SetSquadTarget(Transform target)
    {
        currentTarget = target;
        
        foreach (var member in squadMembers)
        {
            member?.SetTarget(target);
        }
    }
    
    /// <summary>
    /// Get squad members
    /// </summary>
    public List<AIController> GetSquadMembers()
    {
        return new List<AIController>(squadMembers);
    }
    
    /// <summary>
    /// Get alive member count
    /// </summary>
    public int GetAliveMemberCount()
    {
        return squadMembers.Count(m => m != null && m.GetHealthSystem() != null && !m.GetHealthSystem().IsDead());
    }
    
    private void OnDrawGizmos()
    {
        // Draw formation positions
        Gizmos.color = Color.cyan;
        foreach (var pos in formationPositions.Values)
        {
            Gizmos.DrawWireSphere(pos, 0.5f);
        }
        
        // Draw rally point
        if (hasRallyPoint)
        {
            Gizmos.color = Color.green;
            Gizmos.DrawWireSphere(rallyPoint, 1f);
        }
    }
}
'''
    
    def generate_all_npc_squad_systems(self) -> dict:
        """Generate all NPC and squad systems"""
        return {
            "NPCController.cs": self.generate_npc_controller(),
            "SquadSystem.cs": self.generate_squad_system(),
        }
