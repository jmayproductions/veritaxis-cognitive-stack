using UnityEngine;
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
}