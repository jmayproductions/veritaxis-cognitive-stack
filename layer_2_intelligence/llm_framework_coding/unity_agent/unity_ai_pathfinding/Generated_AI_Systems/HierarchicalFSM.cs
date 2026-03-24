using UnityEngine;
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
}