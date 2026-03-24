using UnityEngine;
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
}