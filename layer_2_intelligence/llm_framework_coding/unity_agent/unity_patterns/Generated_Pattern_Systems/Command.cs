using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Command pattern for undo/redo functionality
/// </summary>
public interface ICommand
{
    void Execute();
    void Undo();
}

/// <summary>
/// Command Invoker with undo/redo support
/// </summary>
public class CommandInvoker
{
    private Stack<ICommand> undoStack = new Stack<ICommand>();
    private Stack<ICommand> redoStack = new Stack<ICommand>();
    
    public void ExecuteCommand(ICommand command)
    {
        command.Execute();
        undoStack.Push(command);
        redoStack.Clear();
    }
    
    public void Undo()
    {
        if (undoStack.Count > 0)
        {
            ICommand command = undoStack.Pop();
            command.Undo();
            redoStack.Push(command);
        }
    }
    
    public void Redo()
    {
        if (redoStack.Count > 0)
        {
            ICommand command = redoStack.Pop();
            command.Execute();
            undoStack.Push(command);
        }
    }
    
    public bool CanUndo => undoStack.Count > 0;
    public bool CanRedo => redoStack.Count > 0;
}

/// <summary>
/// Example: Move Command
/// </summary>
public class MoveCommand : ICommand
{
    private Transform target;
    private Vector3 newPosition;
    private Vector3 previousPosition;
    
    public MoveCommand(Transform target, Vector3 newPosition)
    {
        this.target = target;
        this.newPosition = newPosition;
        this.previousPosition = target.position;
    }
    
    public void Execute()
    {
        target.position = newPosition;
    }
    
    public void Undo()
    {
        target.position = previousPosition;
    }
}

/// <summary>
/// Example: Rotate Command
/// </summary>
public class RotateCommand : ICommand
{
    private Transform target;
    private Quaternion newRotation;
    private Quaternion previousRotation;
    
    public RotateCommand(Transform target, Quaternion newRotation)
    {
        this.target = target;
        this.newRotation = newRotation;
        this.previousRotation = target.rotation;
    }
    
    public void Execute()
    {
        target.rotation = newRotation;
    }
    
    public void Undo()
    {
        target.rotation = previousRotation;
    }
}

/// <summary>
/// Example: Scale Command
/// </summary>
public class ScaleCommand : ICommand
{
    private Transform target;
    private Vector3 newScale;
    private Vector3 previousScale;
    
    public ScaleCommand(Transform target, Vector3 newScale)
    {
        this.target = target;
        this.newScale = newScale;
        this.previousScale = target.localScale;
    }
    
    public void Execute()
    {
        target.localScale = newScale;
    }
    
    public void Undo()
    {
        target.localScale = previousScale;
    }
}

/// <summary>
/// Example Usage
/// </summary>
public class CommandExample : MonoBehaviour
{
    public Transform targetObject;
    private CommandInvoker invoker = new CommandInvoker();
    
    void Update()
    {
        if (Input.GetKeyDown(KeyCode.W))
        {
            invoker.ExecuteCommand(new MoveCommand(targetObject, targetObject.position + Vector3.forward));
        }
        
        if (Input.GetKeyDown(KeyCode.Z))
        {
            invoker.Undo();
        }
        
        if (Input.GetKeyDown(KeyCode.Y))
        {
            invoker.Redo();
        }
    }
}
