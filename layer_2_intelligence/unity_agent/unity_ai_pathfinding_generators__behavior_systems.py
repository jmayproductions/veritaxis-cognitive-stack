"""
Unity AI & Pathfinding Intelligence - Behavior Systems
Module #167

Generates Unity C# code for AI behavior systems:
- Behavior tree system
- State machine
- Finite state machine (FSM)
- Hierarchical FSM
"""


class BehaviorSystemsGenerator:
    """Generate Unity C# code for AI behavior systems"""
    
    def __init__(self):
        self.namespace = "Game.AI"
    
    def generate_behavior_tree(self) -> str:
        """
        Generate BehaviorTree system for AI decision making
        
        Features:
        - Composite nodes (Sequence, Selector, Parallel)
        - Decorator nodes (Inverter, Repeater, UntilFail)
        - Action and condition nodes
        - Blackboard for data sharing
        - Tree execution and debugging
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.AI
{
    /// <summary>
    /// Behavior Tree implementation for AI decision making
    /// </summary>
    public class BehaviorTree
    {
        public Node Root { get; private set; }
        public Blackboard Blackboard { get; private set; }
        
        private bool isRunning = false;
        
        public BehaviorTree(Node root)
        {
            Root = root;
            Blackboard = new Blackboard();
        }
        
        /// <summary>
        /// Execute the behavior tree
        /// </summary>
        public NodeState Tick()
        {
            if (Root == null)
                return NodeState.Failure;
            
            if (!isRunning)
            {
                Root.OnEnter();
                isRunning = true;
            }
            
            NodeState state = Root.Execute();
            
            if (state != NodeState.Running)
            {
                Root.OnExit();
                isRunning = false;
            }
            
            return state;
        }
        
        /// <summary>
        /// Reset the tree
        /// </summary>
        public void Reset()
        {
            if (isRunning)
            {
                Root?.OnExit();
                isRunning = false;
            }
            
            Blackboard.Clear();
        }
    }
    
    /// <summary>
    /// Node execution state
    /// </summary>
    public enum NodeState
    {
        Running,
        Success,
        Failure
    }
    
    /// <summary>
    /// Base node class
    /// </summary>
    public abstract class Node
    {
        public string Name { get; set; }
        protected BehaviorTree tree;
        
        public Node(string name = "Node")
        {
            Name = name;
        }
        
        public void SetTree(BehaviorTree tree)
        {
            this.tree = tree;
        }
        
        public virtual void OnEnter() { }
        public virtual void OnExit() { }
        public abstract NodeState Execute();
    }
    
    /// <summary>
    /// Composite node base class
    /// </summary>
    public abstract class CompositeNode : Node
    {
        protected List<Node> children = new List<Node>();
        
        public CompositeNode(string name = "Composite") : base(name) { }
        
        public void AddChild(Node child)
        {
            children.Add(child);
            child.SetTree(tree);
        }
        
        public override void OnEnter()
        {
            foreach (var child in children)
                child.OnEnter();
        }
        
        public override void OnExit()
        {
            foreach (var child in children)
                child.OnExit();
        }
    }
    
    /// <summary>
    /// Sequence node - executes children in order, fails on first failure
    /// </summary>
    public class SequenceNode : CompositeNode
    {
        private int currentIndex = 0;
        
        public SequenceNode(string name = "Sequence") : base(name) { }
        
        public override void OnEnter()
        {
            currentIndex = 0;
            base.OnEnter();
        }
        
        public override NodeState Execute()
        {
            while (currentIndex < children.Count)
            {
                NodeState state = children[currentIndex].Execute();
                
                if (state == NodeState.Failure)
                    return NodeState.Failure;
                
                if (state == NodeState.Running)
                    return NodeState.Running;
                
                currentIndex++;
            }
            
            return NodeState.Success;
        }
    }
    
    /// <summary>
    /// Selector node - tries children until one succeeds
    /// </summary>
    public class SelectorNode : CompositeNode
    {
        private int currentIndex = 0;
        
        public SelectorNode(string name = "Selector") : base(name) { }
        
        public override void OnEnter()
        {
            currentIndex = 0;
            base.OnEnter();
        }
        
        public override NodeState Execute()
        {
            while (currentIndex < children.Count)
            {
                NodeState state = children[currentIndex].Execute();
                
                if (state == NodeState.Success)
                    return NodeState.Success;
                
                if (state == NodeState.Running)
                    return NodeState.Running;
                
                currentIndex++;
            }
            
            return NodeState.Failure;
        }
    }
    
    /// <summary>
    /// Parallel node - executes all children simultaneously
    /// </summary>
    public class ParallelNode : CompositeNode
    {
        public enum ParallelPolicy
        {
            RequireAll,
            RequireOne
        }
        
        private ParallelPolicy successPolicy;
        private ParallelPolicy failurePolicy;
        
        public ParallelNode(
            ParallelPolicy successPolicy = ParallelPolicy.RequireAll,
            ParallelPolicy failurePolicy = ParallelPolicy.RequireOne,
            string name = "Parallel") : base(name)
        {
            this.successPolicy = successPolicy;
            this.failurePolicy = failurePolicy;
        }
        
        public override NodeState Execute()
        {
            int successCount = 0;
            int failureCount = 0;
            
            foreach (var child in children)
            {
                NodeState state = child.Execute();
                
                if (state == NodeState.Success)
                    successCount++;
                else if (state == NodeState.Failure)
                    failureCount++;
            }
            
            // Check failure policy
            if (failurePolicy == ParallelPolicy.RequireOne && failureCount > 0)
                return NodeState.Failure;
            if (failurePolicy == ParallelPolicy.RequireAll && failureCount == children.Count)
                return NodeState.Failure;
            
            // Check success policy
            if (successPolicy == ParallelPolicy.RequireOne && successCount > 0)
                return NodeState.Success;
            if (successPolicy == ParallelPolicy.RequireAll && successCount == children.Count)
                return NodeState.Success;
            
            return NodeState.Running;
        }
    }
    
    /// <summary>
    /// Decorator node base class
    /// </summary>
    public abstract class DecoratorNode : Node
    {
        protected Node child;
        
        public DecoratorNode(Node child, string name = "Decorator") : base(name)
        {
            this.child = child;
        }
        
        public override void OnEnter()
        {
            child?.OnEnter();
        }
        
        public override void OnExit()
        {
            child?.OnExit();
        }
    }
    
    /// <summary>
    /// Inverter - inverts child result
    /// </summary>
    public class InverterNode : DecoratorNode
    {
        public InverterNode(Node child, string name = "Inverter") : base(child, name) { }
        
        public override NodeState Execute()
        {
            NodeState state = child.Execute();
            
            if (state == NodeState.Success)
                return NodeState.Failure;
            if (state == NodeState.Failure)
                return NodeState.Success;
            
            return NodeState.Running;
        }
    }
    
    /// <summary>
    /// Repeater - repeats child n times or infinitely
    /// </summary>
    public class RepeaterNode : DecoratorNode
    {
        private int repeatCount;
        private int currentCount = 0;
        
        public RepeaterNode(Node child, int count = -1, string name = "Repeater") : base(child, name)
        {
            repeatCount = count;
        }
        
        public override void OnEnter()
        {
            currentCount = 0;
            base.OnEnter();
        }
        
        public override NodeState Execute()
        {
            NodeState state = child.Execute();
            
            if (state != NodeState.Running)
            {
                currentCount++;
                
                if (repeatCount > 0 && currentCount >= repeatCount)
                    return NodeState.Success;
                
                child.OnExit();
                child.OnEnter();
            }
            
            return NodeState.Running;
        }
    }
    
    /// <summary>
    /// UntilFail - repeats child until it fails
    /// </summary>
    public class UntilFailNode : DecoratorNode
    {
        public UntilFailNode(Node child, string name = "UntilFail") : base(child, name) { }
        
        public override NodeState Execute()
        {
            NodeState state = child.Execute();
            
            if (state == NodeState.Failure)
                return NodeState.Success;
            
            if (state == NodeState.Success)
            {
                child.OnExit();
                child.OnEnter();
            }
            
            return NodeState.Running;
        }
    }
    
    /// <summary>
    /// Action node base class
    /// </summary>
    public abstract class ActionNode : Node
    {
        protected ActionNode(string name = "Action") : base(name) { }
    }
    
    /// <summary>
    /// Condition node base class
    /// </summary>
    public abstract class ConditionNode : Node
    {
        protected ConditionNode(string name = "Condition") : base(name) { }
        
        public abstract bool Check();
        
        public override NodeState Execute()
        {
            return Check() ? NodeState.Success : NodeState.Failure;
        }
    }
    
    /// <summary>
    /// Blackboard for sharing data between nodes
    /// </summary>
    public class Blackboard
    {
        private Dictionary<string, object> data = new Dictionary<string, object>();
        
        public void SetValue<T>(string key, T value)
        {
            data[key] = value;
        }
        
        public T GetValue<T>(string key, T defaultValue = default(T))
        {
            if (data.TryGetValue(key, out object value) && value is T typedValue)
            {
                return typedValue;
            }
            return defaultValue;
        }
        
        public bool HasKey(string key)
        {
            return data.ContainsKey(key);
        }
        
        public void RemoveKey(string key)
        {
            data.Remove(key);
        }
        
        public void Clear()
        {
            data.Clear();
        }
    }
}'''
    
    def generate_state_machine(self) -> str:
        """
        Generate StateMachine for AI behavior
        
        Features:
        - State management
        - State transitions
        - Enter/Exit/Update callbacks
        - Transition conditions
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System;

namespace Game.AI
{
    /// <summary>
    /// Finite State Machine for AI behavior
    /// </summary>
    public class StateMachine
    {
        public State CurrentState { get; private set; }
        public State PreviousState { get; private set; }
        
        private Dictionary<Type, State> states = new Dictionary<Type, State>();
        private List<Transition> transitions = new List<Transition>();
        private List<Transition> anyTransitions = new List<Transition>();
        
        /// <summary>
        /// Add a state to the machine
        /// </summary>
        public void AddState(State state)
        {
            states[state.GetType()] = state;
            state.SetStateMachine(this);
        }
        
        /// <summary>
        /// Add a transition between states
        /// </summary>
        public void AddTransition(State from, State to, Func<bool> condition)
        {
            Transition transition = new Transition(from, to, condition);
            transitions.Add(transition);
        }
        
        /// <summary>
        /// Add a transition from any state
        /// </summary>
        public void AddAnyTransition(State to, Func<bool> condition)
        {
            Transition transition = new Transition(null, to, condition);
            anyTransitions.Add(transition);
        }
        
        /// <summary>
        /// Set the initial state
        /// </summary>
        public void SetState<T>() where T : State
        {
            SetState(typeof(T));
        }
        
        public void SetState(Type stateType)
        {
            if (!states.ContainsKey(stateType))
            {
                Debug.LogError($"State {stateType} not found!");
                return;
            }
            
            ChangeState(states[stateType]);
        }
        
        private void ChangeState(State newState)
        {
            if (newState == CurrentState)
                return;
            
            PreviousState = CurrentState;
            CurrentState?.OnExit();
            CurrentState = newState;
            CurrentState?.OnEnter();
        }
        
        /// <summary>
        /// Update the state machine
        /// </summary>
        public void Update()
        {
            // Check any transitions first
            foreach (var transition in anyTransitions)
            {
                if (transition.Condition())
                {
                    ChangeState(transition.To);
                    return;
                }
            }
            
            // Check current state transitions
            foreach (var transition in transitions)
            {
                if (transition.From == CurrentState && transition.Condition())
                {
                    ChangeState(transition.To);
                    return;
                }
            }
            
            // Update current state
            CurrentState?.OnUpdate();
        }
        
        /// <summary>
        /// Get state by type
        /// </summary>
        public T GetState<T>() where T : State
        {
            Type type = typeof(T);
            if (states.ContainsKey(type))
                return states[type] as T;
            return null;
        }
    }
    
    /// <summary>
    /// Base state class
    /// </summary>
    public abstract class State
    {
        protected StateMachine stateMachine;
        
        public void SetStateMachine(StateMachine machine)
        {
            stateMachine = machine;
        }
        
        public virtual void OnEnter() { }
        public virtual void OnUpdate() { }
        public virtual void OnExit() { }
    }
    
    /// <summary>
    /// Transition between states
    /// </summary>
    public class Transition
    {
        public State From { get; private set; }
        public State To { get; private set; }
        public Func<bool> Condition { get; private set; }
        
        public Transition(State from, State to, Func<bool> condition)
        {
            From = from;
            To = to;
            Condition = condition;
        }
    }
    
    /// <summary>
    /// MonoBehaviour wrapper for StateMachine
    /// </summary>
    public class StateMachineBehaviour : MonoBehaviour
    {
        protected StateMachine stateMachine;
        
        protected virtual void Awake()
        {
            stateMachine = new StateMachine();
            InitializeStates();
        }
        
        protected virtual void InitializeStates()
        {
            // Override to add states and transitions
        }
        
        protected virtual void Update()
        {
            stateMachine?.Update();
        }
        
        public void ChangeState<T>() where T : State
        {
            stateMachine?.SetState<T>();
        }
    }
}'''
    
    def generate_hierarchical_fsm(self) -> str:
        """
        Generate HierarchicalFSM for complex AI behavior
        
        Features:
        - Nested states
        - State hierarchy
        - Parent/child state management
        - Context preservation
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.AI
{
    /// <summary>
    /// Hierarchical Finite State Machine
    /// </summary>
    public class HierarchicalFSM
    {
        public HierarchicalState CurrentState { get; private set; }
        public HierarchicalState RootState { get; private set; }
        
        private Stack<HierarchicalState> stateStack = new Stack<HierarchicalState>();
        
        public HierarchicalFSM(HierarchicalState rootState)
        {
            RootState = rootState;
            RootState.SetHFSM(this);
        }
        
        /// <summary>
        /// Start the HFSM
        /// </summary>
        public void Start()
        {
            if (RootState != null)
            {
                EnterState(RootState);
            }
        }
        
        /// <summary>
        /// Update the HFSM
        /// </summary>
        public void Update()
        {
            CurrentState?.OnUpdate();
            
            // Check for transitions
            HierarchicalState nextState = CurrentState?.CheckTransitions();
            if (nextState != null && nextState != CurrentState)
            {
                ChangeState(nextState);
            }
        }
        
        private void EnterState(HierarchicalState state)
        {
            CurrentState = state;
            state.OnEnter();
            
            // Enter default child if exists
            if (state.DefaultChild != null)
            {
                stateStack.Push(state);
                EnterState(state.DefaultChild);
            }
        }
        
        private void ExitState(HierarchicalState state)
        {
            // Exit all children first
            while (CurrentState != state && stateStack.Count > 0)
            {
                CurrentState.OnExit();
                CurrentState = stateStack.Pop();
            }
            
            state.OnExit();
        }
        
        private void ChangeState(HierarchicalState newState)
        {
            // Find common ancestor
            HierarchicalState commonAncestor = FindCommonAncestor(CurrentState, newState);
            
            // Exit to common ancestor
            ExitState(commonAncestor);
            
            // Enter new state
            stateStack.Clear();
            EnterState(newState);
        }
        
        private HierarchicalState FindCommonAncestor(HierarchicalState state1, HierarchicalState state2)
        {
            HashSet<HierarchicalState> ancestors1 = new HashSet<HierarchicalState>();
            
            HierarchicalState current = state1;
            while (current != null)
            {
                ancestors1.Add(current);
                current = current.Parent;
            }
            
            current = state2;
            while (current != null)
            {
                if (ancestors1.Contains(current))
                    return current;
                current = current.Parent;
            }
            
            return RootState;
        }
    }
    
    /// <summary>
    /// Hierarchical state with parent/child relationships
    /// </summary>
    public abstract class HierarchicalState
    {
        public string Name { get; set; }
        public HierarchicalState Parent { get; private set; }
        public HierarchicalState DefaultChild { get; protected set; }
        
        protected HierarchicalFSM hfsm;
        protected List<HierarchicalState> children = new List<HierarchicalState>();
        protected List<StateTransition> transitions = new List<StateTransition>();
        
        public HierarchicalState(string name = "State")
        {
            Name = name;
        }
        
        public void SetHFSM(HierarchicalFSM hfsm)
        {
            this.hfsm = hfsm;
            foreach (var child in children)
            {
                child.SetHFSM(hfsm);
            }
        }
        
        /// <summary>
        /// Add a child state
        /// </summary>
        public void AddChild(HierarchicalState child, bool isDefault = false)
        {
            children.Add(child);
            child.Parent = this;
            child.SetHFSM(hfsm);
            
            if (isDefault)
                DefaultChild = child;
        }
        
        /// <summary>
        /// Add a transition
        /// </summary>
        public void AddTransition(HierarchicalState targetState, System.Func<bool> condition)
        {
            transitions.Add(new StateTransition(targetState, condition));
        }
        
        /// <summary>
        /// Check transitions
        /// </summary>
        public HierarchicalState CheckTransitions()
        {
            foreach (var transition in transitions)
            {
                if (transition.Condition())
                    return transition.TargetState;
            }
            return null;
        }
        
        public virtual void OnEnter() { }
        public virtual void OnUpdate() { }
        public virtual void OnExit() { }
    }
    
    /// <summary>
    /// State transition
    /// </summary>
    public class StateTransition
    {
        public HierarchicalState TargetState { get; private set; }
        public System.Func<bool> Condition { get; private set; }
        
        public StateTransition(HierarchicalState targetState, System.Func<bool> condition)
        {
            TargetState = targetState;
            Condition = condition;
        }
    }
}'''
    
    def generate_all_behavior_systems(self) -> dict:
        """Generate all behavior systems"""
        
        return {
            "BehaviorTree.cs": self.generate_behavior_tree(),
            "StateMachine.cs": self.generate_state_machine(),
            "HierarchicalFSM.cs": self.generate_hierarchical_fsm()
        }


if __name__ == "__main__":
    generator = BehaviorSystemsGenerator()
    
    print("Unity AI & Pathfinding Intelligence - Behavior Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. BehaviorTree - Behavior tree with composite/decorator nodes")
    print("  2. StateMachine - Finite state machine with transitions")
    print("  3. HierarchicalFSM - Hierarchical state machine")
    print("\n" + "=" * 60)
