using UnityEngine;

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
}