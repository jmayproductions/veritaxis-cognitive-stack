using UnityEngine;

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
}