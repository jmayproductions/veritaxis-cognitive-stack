using UnityEngine;
using Game.AI;

/// <summary>
/// Example: Basic AI with behavior tree and pathfinding
/// </summary>
public class Example_BasicAI : MonoBehaviour
{
    private BehaviorTree behaviorTree;
    private AStarPathfinder pathfinder;
    
    private void Start()
    {
        // Setup behavior tree
        behaviorTree = new BehaviorTree();
        
        var selector = new SelectorNode("Root");
        behaviorTree.Root = selector;
        
        // Add patrol behavior
        var patrolSequence = new SequenceNode("Patrol");
        patrolSequence.AddChild(new PatrolAction());
        selector.AddChild(patrolSequence);
        
        behaviorTree.Start();
        
        // Setup pathfinding
        pathfinder = GetComponent<AStarPathfinder>();
        if (pathfinder == null)
            pathfinder = gameObject.AddComponent<AStarPathfinder>();
    }
    
    private void Update()
    {
        behaviorTree.Tick();
    }
}

public class PatrolAction : ActionNode
{
    public PatrolAction() : base("Patrol") { }
    
    protected override NodeState Execute()
    {
        // Patrol logic here
        return NodeState.Success;
    }
}