using UnityEngine;

namespace Game.Animation
{
    /// <summary>
    /// Controller for blend tree parameters
    /// </summary>
    [RequireComponent(typeof(AnimationController))]
    public class BlendTreeController : MonoBehaviour
    {
        [Header("Movement Blend")]
        [SerializeField] private string speedParameter = "Speed";
        [SerializeField] private string directionXParameter = "DirectionX";
        [SerializeField] private string directionYParameter = "DirectionY";
        
        [Header("Smoothing")]
        [SerializeField] private float speedSmoothTime = 0.1f;
        [SerializeField] private float directionSmoothTime = 0.05f;
        
        private AnimationController animController;
        private Vector2 currentDirection;
        private float currentSpeed;
        
        private void Awake()
        {
            animController = GetComponent<AnimationController>();
        }
        
        /// <summary>
        /// Set movement blend parameters
        /// </summary>
        public void SetMovement(Vector3 moveDirection, float speed)
        {
            // Update speed
            currentSpeed = Mathf.Lerp(currentSpeed, speed, speedSmoothTime);
            animController.SetFloat(speedParameter, currentSpeed, speedSmoothTime, Time.deltaTime);
            
            // Update direction
            if (moveDirection.magnitude > 0.01f)
            {
                Vector2 targetDirection = new Vector2(moveDirection.x, moveDirection.z).normalized;
                currentDirection = Vector2.Lerp(currentDirection, targetDirection, directionSmoothTime);
            }
            else
            {
                currentDirection = Vector2.Lerp(currentDirection, Vector2.zero, directionSmoothTime);
            }
            
            animController.SetFloat(directionXParameter, currentDirection.x, directionSmoothTime, Time.deltaTime);
            animController.SetFloat(directionYParameter, currentDirection.y, directionSmoothTime, Time.deltaTime);
        }
        
        /// <summary>
        /// Set movement blend (simple speed only)
        /// </summary>
        public void SetSpeed(float speed)
        {
            currentSpeed = Mathf.Lerp(currentSpeed, speed, speedSmoothTime);
            animController.SetFloat(speedParameter, currentSpeed, speedSmoothTime, Time.deltaTime);
        }
        
        /// <summary>
        /// Set directional blend (strafe)
        /// </summary>
        public void SetDirection(Vector2 direction)
        {
            currentDirection = Vector2.Lerp(currentDirection, direction, directionSmoothTime);
            animController.SetFloat(directionXParameter, currentDirection.x, directionSmoothTime, Time.deltaTime);
            animController.SetFloat(directionYParameter, currentDirection.y, directionSmoothTime, Time.deltaTime);
        }
        
        /// <summary>
        /// Get current blend speed
        /// </summary>
        public float GetCurrentSpeed()
        {
            return currentSpeed;
        }
        
        /// <summary>
        /// Get current blend direction
        /// </summary>
        public Vector2 GetCurrentDirection()
        {
            return currentDirection;
        }
        
        /// <summary>
        /// Reset blend parameters
        /// </summary>
        public void Reset()
        {
            currentSpeed = 0f;
            currentDirection = Vector2.zero;
            animController.SetFloat(speedParameter, 0f);
            animController.SetFloat(directionXParameter, 0f);
            animController.SetFloat(directionYParameter, 0f);
        }
    }
}