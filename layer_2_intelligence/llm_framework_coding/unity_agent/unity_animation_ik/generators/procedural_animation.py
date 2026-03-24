"""
Unity Animation & IK Intelligence - Procedural Animation Systems
Module #168

Generates Unity C# code for procedural animation:
- Procedural movement (bob, sway, recoil)
- Spring systems
- Animation curves
- Physics-based animation
"""


class ProceduralAnimationGenerator:
    """Generate Unity C# code for procedural animation"""
    
    def __init__(self):
        self.namespace = "Game.Animation"
    
    def generate_procedural_motion(self) -> str:
        """
        Generate ProceduralMotion for dynamic movement
        
        Features:
        - Head bob
        - Camera sway
        - Weapon recoil
        - Breathing
        """
        
        return '''using UnityEngine;

namespace Game.Animation
{
    /// <summary>
    /// Procedural motion effects
    /// </summary>
    public class ProceduralMotion : MonoBehaviour
    {
        [Header("Head Bob")]
        [SerializeField] private bool enableHeadBob = true;
        [SerializeField] private float bobFrequency = 1.5f;
        [SerializeField] private float bobHorizontalAmplitude = 0.1f;
        [SerializeField] private float bobVerticalAmplitude = 0.05f;
        
        [Header("Sway")]
        [SerializeField] private bool enableSway = true;
        [SerializeField] private float swayAmount = 0.02f;
        [SerializeField] private float swaySmooth = 6f;
        [SerializeField] private float swayMaxAngle = 5f;
        
        [Header("Breathing")]
        [SerializeField] private bool enableBreathing = true;
        [SerializeField] private float breathingRate = 0.3f;
        [SerializeField] private float breathingAmount = 0.01f;
        
        private Vector3 initialPosition;
        private Quaternion initialRotation;
        private float bobTimer;
        private Vector2 swayInput;
        
        private void Start()
        {
            initialPosition = transform.localPosition;
            initialRotation = transform.localRotation;
        }
        
        private void Update()
        {
            Vector3 targetPosition = initialPosition;
            Quaternion targetRotation = initialRotation;
            
            if (enableHeadBob)
            {
                targetPosition += CalculateHeadBob();
            }
            
            if (enableSway)
            {
                targetRotation *= CalculateSway();
            }
            
            if (enableBreathing)
            {
                targetPosition += CalculateBreathing();
            }
            
            // Apply motion
            transform.localPosition = Vector3.Lerp(transform.localPosition, targetPosition, Time.deltaTime * 10f);
            transform.localRotation = Quaternion.Slerp(transform.localRotation, targetRotation, Time.deltaTime * 10f);
        }
        
        private Vector3 CalculateHeadBob()
        {
            // Simulate walking/running head bob
            float horizontalBob = Mathf.Sin(bobTimer) * bobHorizontalAmplitude;
            float verticalBob = Mathf.Sin(bobTimer * 2f) * bobVerticalAmplitude;
            
            bobTimer += Time.deltaTime * bobFrequency;
            
            return new Vector3(horizontalBob, verticalBob, 0f);
        }
        
        private Quaternion CalculateSway()
        {
            // Get mouse/look input for sway
            float mouseX = Input.GetAxis("Mouse X");
            float mouseY = Input.GetAxis("Mouse Y");
            
            swayInput = Vector2.Lerp(swayInput, new Vector2(mouseX, mouseY), Time.deltaTime * swaySmooth);
            
            float rotationX = -swayInput.y * swayAmount;
            float rotationY = swayInput.x * swayAmount;
            float rotationZ = -swayInput.x * swayAmount * 0.5f;
            
            // Clamp rotation
            rotationX = Mathf.Clamp(rotationX, -swayMaxAngle, swayMaxAngle);
            rotationY = Mathf.Clamp(rotationY, -swayMaxAngle, swayMaxAngle);
            rotationZ = Mathf.Clamp(rotationZ, -swayMaxAngle, swayMaxAngle);
            
            return Quaternion.Euler(rotationX, rotationY, rotationZ);
        }
        
        private Vector3 CalculateBreathing()
        {
            // Simulate breathing motion
            float breathing = Mathf.Sin(Time.time * breathingRate) * breathingAmount;
            return new Vector3(0f, breathing, 0f);
        }
        
        /// <summary>
        /// Set head bob parameters
        /// </summary>
        public void SetHeadBob(float frequency, float horizontalAmp, float verticalAmp)
        {
            bobFrequency = frequency;
            bobHorizontalAmplitude = horizontalAmp;
            bobVerticalAmplitude = verticalAmp;
        }
        
        /// <summary>
        /// Set sway parameters
        /// </summary>
        public void SetSway(float amount, float smooth, float maxAngle)
        {
            swayAmount = amount;
            swaySmooth = smooth;
            swayMaxAngle = maxAngle;
        }
        
        /// <summary>
        /// Apply recoil effect
        /// </summary>
        public void ApplyRecoil(float amount)
        {
            Vector3 recoil = new Vector3(-amount, Random.Range(-amount * 0.5f, amount * 0.5f), 0f);
            transform.localPosition += recoil;
        }
        
        /// <summary>
        /// Reset to initial state
        /// </summary>
        public void Reset()
        {
            transform.localPosition = initialPosition;
            transform.localRotation = initialRotation;
            bobTimer = 0f;
            swayInput = Vector2.zero;
        }
    }
}'''
    
    def generate_spring_system(self) -> str:
        """
        Generate SpringSystem for physics-based animation
        
        Features:
        - Spring damping
        - Position/rotation springs
        - Velocity-based motion
        - Customizable stiffness
        """
        
        return '''using UnityEngine;

namespace Game.Animation
{
    /// <summary>
    /// Spring system for physics-based animation
    /// </summary>
    [System.Serializable]
    public class Spring
    {
        [Header("Spring Properties")]
        public float stiffness = 100f;
        public float damping = 10f;
        public float mass = 1f;
        
        private Vector3 velocity;
        private Vector3 force;
        
        /// <summary>
        /// Update spring simulation
        /// </summary>
        public Vector3 Update(Vector3 current, Vector3 target, float deltaTime)
        {
            // Calculate spring force
            force = (target - current) * stiffness;
            
            // Apply damping
            force -= velocity * damping;
            
            // Calculate acceleration (F = ma)
            Vector3 acceleration = force / mass;
            
            // Update velocity
            velocity += acceleration * deltaTime;
            
            // Update position
            current += velocity * deltaTime;
            
            return current;
        }
        
        /// <summary>
        /// Reset spring
        /// </summary>
        public void Reset()
        {
            velocity = Vector3.zero;
            force = Vector3.zero;
        }
        
        /// <summary>
        /// Add impulse force
        /// </summary>
        public void AddImpulse(Vector3 impulse)
        {
            velocity += impulse / mass;
        }
    }
    
    /// <summary>
    /// Rotation spring for smooth rotations
    /// </summary>
    [System.Serializable]
    public class RotationSpring
    {
        [Header("Spring Properties")]
        public float stiffness = 100f;
        public float damping = 10f;
        
        private Vector3 angularVelocity;
        
        /// <summary>
        /// Update rotation spring
        /// </summary>
        public Quaternion Update(Quaternion current, Quaternion target, float deltaTime)
        {
            // Get rotation difference
            Quaternion delta = target * Quaternion.Inverse(current);
            delta.ToAngleAxis(out float angle, out Vector3 axis);
            
            // Normalize angle to -180 to 180
            if (angle > 180f)
                angle -= 360f;
            
            // Calculate spring torque
            Vector3 torque = axis * angle * stiffness;
            
            // Apply damping
            torque -= angularVelocity * damping;
            
            // Update angular velocity
            angularVelocity += torque * deltaTime;
            
            // Apply rotation
            Quaternion deltaRotation = Quaternion.AngleAxis(
                angularVelocity.magnitude * Mathf.Rad2Deg * deltaTime,
                angularVelocity.normalized
            );
            
            current = deltaRotation * current;
            
            return current;
        }
        
        /// <summary>
        /// Reset spring
        /// </summary>
        public void Reset()
        {
            angularVelocity = Vector3.zero;
        }
    }
    
    /// <summary>
    /// Component for spring-based animation
    /// </summary>
    public class SpringAnimator : MonoBehaviour
    {
        [Header("Position Spring")]
        [SerializeField] private bool animatePosition = true;
        [SerializeField] private Spring positionSpring = new Spring();
        [SerializeField] private Transform positionTarget;
        
        [Header("Rotation Spring")]
        [SerializeField] private bool animateRotation = true;
        [SerializeField] private RotationSpring rotationSpring = new RotationSpring();
        [SerializeField] private Transform rotationTarget;
        
        private Vector3 currentPosition;
        private Quaternion currentRotation;
        
        private void Start()
        {
            currentPosition = transform.position;
            currentRotation = transform.rotation;
        }
        
        private void Update()
        {
            if (animatePosition && positionTarget != null)
            {
                currentPosition = positionSpring.Update(currentPosition, positionTarget.position, Time.deltaTime);
                transform.position = currentPosition;
            }
            
            if (animateRotation && rotationTarget != null)
            {
                currentRotation = rotationSpring.Update(currentRotation, rotationTarget.rotation, Time.deltaTime);
                transform.rotation = currentRotation;
            }
        }
        
        /// <summary>
        /// Apply impulse to position spring
        /// </summary>
        public void ApplyImpulse(Vector3 impulse)
        {
            positionSpring.AddImpulse(impulse);
        }
        
        /// <summary>
        /// Set targets
        /// </summary>
        public void SetTargets(Transform posTarget, Transform rotTarget)
        {
            positionTarget = posTarget;
            rotationTarget = rotTarget;
        }
        
        /// <summary>
        /// Reset springs
        /// </summary>
        public void ResetSprings()
        {
            positionSpring.Reset();
            rotationSpring.Reset();
            currentPosition = transform.position;
            currentRotation = transform.rotation;
        }
    }
}'''
    
    def generate_curve_animator(self) -> str:
        """
        Generate CurveAnimator for curve-based animation
        
        Features:
        - AnimationCurve support
        - Position/rotation/scale curves
        - Looping/ping-pong
        - Speed control
        """
        
        return '''using UnityEngine;

namespace Game.Animation
{
    /// <summary>
    /// Animate using curves
    /// </summary>
    public class CurveAnimator : MonoBehaviour
    {
        [System.Serializable]
        public class CurveAnimation
        {
            public string name;
            public AnimationCurve curve;
            public float duration = 1f;
            public bool loop = false;
            public bool pingPong = false;
        }
        
        [Header("Position")]
        [SerializeField] private bool animatePosition = false;
        [SerializeField] private CurveAnimation positionX;
        [SerializeField] private CurveAnimation positionY;
        [SerializeField] private CurveAnimation positionZ;
        
        [Header("Rotation")]
        [SerializeField] private bool animateRotation = false;
        [SerializeField] private CurveAnimation rotationX;
        [SerializeField] private CurveAnimation rotationY;
        [SerializeField] private CurveAnimation rotationZ;
        
        [Header("Scale")]
        [SerializeField] private bool animateScale = false;
        [SerializeField] private CurveAnimation scaleX;
        [SerializeField] private CurveAnimation scaleY;
        [SerializeField] private CurveAnimation scaleZ;
        
        [Header("Control")]
        [SerializeField] private bool playOnStart = true;
        [SerializeField] private float speed = 1f;
        
        private Vector3 initialPosition;
        private Vector3 initialRotation;
        private Vector3 initialScale;
        private float time;
        private bool isPlaying;
        
        private void Start()
        {
            initialPosition = transform.localPosition;
            initialRotation = transform.localEulerAngles;
            initialScale = transform.localScale;
            
            if (playOnStart)
            {
                Play();
            }
        }
        
        private void Update()
        {
            if (!isPlaying)
                return;
            
            time += Time.deltaTime * speed;
            
            if (animatePosition)
            {
                Vector3 position = initialPosition;
                position.x += EvaluateCurve(positionX, time);
                position.y += EvaluateCurve(positionY, time);
                position.z += EvaluateCurve(positionZ, time);
                transform.localPosition = position;
            }
            
            if (animateRotation)
            {
                Vector3 rotation = initialRotation;
                rotation.x += EvaluateCurve(rotationX, time);
                rotation.y += EvaluateCurve(rotationY, time);
                rotation.z += EvaluateCurve(rotationZ, time);
                transform.localEulerAngles = rotation;
            }
            
            if (animateScale)
            {
                Vector3 scale = initialScale;
                scale.x *= 1f + EvaluateCurve(scaleX, time);
                scale.y *= 1f + EvaluateCurve(scaleY, time);
                scale.z *= 1f + EvaluateCurve(scaleZ, time);
                transform.localScale = scale;
            }
        }
        
        private float EvaluateCurve(CurveAnimation anim, float t)
        {
            if (anim == null || anim.curve == null)
                return 0f;
            
            float normalizedTime = t / anim.duration;
            
            if (anim.loop)
            {
                normalizedTime = normalizedTime % 1f;
            }
            else if (anim.pingPong)
            {
                normalizedTime = Mathf.PingPong(normalizedTime, 1f);
            }
            else if (normalizedTime > 1f)
            {
                return anim.curve.Evaluate(1f);
            }
            
            return anim.curve.Evaluate(normalizedTime);
        }
        
        /// <summary>
        /// Play animation
        /// </summary>
        public void Play()
        {
            isPlaying = true;
            time = 0f;
        }
        
        /// <summary>
        /// Stop animation
        /// </summary>
        public void Stop()
        {
            isPlaying = false;
        }
        
        /// <summary>
        /// Pause animation
        /// </summary>
        public void Pause()
        {
            isPlaying = false;
        }
        
        /// <summary>
        /// Resume animation
        /// </summary>
        public void Resume()
        {
            isPlaying = true;
        }
        
        /// <summary>
        /// Reset animation
        /// </summary>
        public void Reset()
        {
            time = 0f;
            transform.localPosition = initialPosition;
            transform.localEulerAngles = initialRotation;
            transform.localScale = initialScale;
        }
        
        /// <summary>
        /// Set animation speed
        /// </summary>
        public void SetSpeed(float newSpeed)
        {
            speed = newSpeed;
        }
    }
}'''
    
    def generate_all_procedural_systems(self) -> dict:
        """Generate all procedural animation systems"""
        
        return {
            "ProceduralMotion.cs": self.generate_procedural_motion(),
            "SpringSystem.cs": self.generate_spring_system(),
            "CurveAnimator.cs": self.generate_curve_animator()
        }


if __name__ == "__main__":
    generator = ProceduralAnimationGenerator()
    
    print("Unity Animation & IK Intelligence - Procedural Animation")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. ProceduralMotion - Head bob, sway, recoil, breathing")
    print("  2. SpringSystem - Physics-based spring animation")
    print("  3. CurveAnimator - Curve-based procedural animation")
    print("\n" + "=" * 60)
