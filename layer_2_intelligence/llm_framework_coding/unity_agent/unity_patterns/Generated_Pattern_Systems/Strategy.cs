using UnityEngine;

/// <summary>
/// Strategy pattern for movement behaviors
/// </summary>
public interface IMovementStrategy
{
    void Move(Transform transform, Vector3 target, float speed);
}

/// <summary>
/// Direct movement strategy
/// </summary>
public class DirectMovement : IMovementStrategy
{
    public void Move(Transform transform, Vector3 target, float speed)
    {
        Vector3 direction = (target - transform.position).normalized;
        transform.position += direction * speed * Time.deltaTime;
    }
}

/// <summary>
/// Arc movement strategy
/// </summary>
public class ArcMovement : IMovementStrategy
{
    private float height = 2f;
    private float progress = 0f;
    private Vector3 startPosition;
    
    public ArcMovement(float height = 2f)
    {
        this.height = height;
    }
    
    public void Move(Transform transform, Vector3 target, float speed)
    {
        if (progress == 0f)
            startPosition = transform.position;
        
        progress += speed * Time.deltaTime / Vector3.Distance(startPosition, target);
        progress = Mathf.Clamp01(progress);
        
        Vector3 currentPos = Vector3.Lerp(startPosition, target, progress);
        currentPos.y += Mathf.Sin(progress * Mathf.PI) * height;
        
        transform.position = currentPos;
    }
}

/// <summary>
/// Zigzag movement strategy
/// </summary>
public class ZigzagMovement : IMovementStrategy
{
    private float zigzagWidth = 1f;
    private float frequency = 2f;
    private float time = 0f;
    
    public ZigzagMovement(float width = 1f, float frequency = 2f)
    {
        this.zigzagWidth = width;
        this.frequency = frequency;
    }
    
    public void Move(Transform transform, Vector3 target, float speed)
    {
        Vector3 direction = (target - transform.position).normalized;
        Vector3 perpendicular = Vector3.Cross(direction, Vector3.up);
        
        time += Time.deltaTime;
        float offset = Mathf.Sin(time * frequency) * zigzagWidth;
        
        Vector3 movement = direction * speed * Time.deltaTime + perpendicular * offset * Time.deltaTime;
        transform.position += movement;
    }
}

/// <summary>
/// Teleport movement strategy
/// </summary>
public class TeleportMovement : IMovementStrategy
{
    private float teleportDistance = 3f;
    
    public TeleportMovement(float distance = 3f)
    {
        this.teleportDistance = distance;
    }
    
    public void Move(Transform transform, Vector3 target, float speed)
    {
        Vector3 direction = (target - transform.position).normalized;
        Vector3 teleportPosition = transform.position + direction * teleportDistance;
        
        if (Vector3.Distance(teleportPosition, target) < teleportDistance)
        {
            teleportPosition = target;
        }
        
        transform.position = teleportPosition;
    }
}

/// <summary>
/// Movement context using strategies
/// </summary>
public class MovementController : MonoBehaviour
{
    public Transform target;
    public float speed = 5f;
    
    private IMovementStrategy currentStrategy;
    
    void Start()
    {
        SetStrategy(new DirectMovement());
    }
    
    void Update()
    {
        if (target != null && currentStrategy != null)
        {
            currentStrategy.Move(transform, target.position, speed);
        }
        
        // Change strategies with keys
        if (Input.GetKeyDown(KeyCode.Alpha1))
            SetStrategy(new DirectMovement());
        else if (Input.GetKeyDown(KeyCode.Alpha2))
            SetStrategy(new ArcMovement(2f));
        else if (Input.GetKeyDown(KeyCode.Alpha3))
            SetStrategy(new ZigzagMovement(1f, 3f));
        else if (Input.GetKeyDown(KeyCode.Alpha4))
            SetStrategy(new TeleportMovement(3f));
    }
    
    public void SetStrategy(IMovementStrategy strategy)
    {
        currentStrategy = strategy;
        Debug.Log($"Strategy changed to: {strategy.GetType().Name}");
    }
}
