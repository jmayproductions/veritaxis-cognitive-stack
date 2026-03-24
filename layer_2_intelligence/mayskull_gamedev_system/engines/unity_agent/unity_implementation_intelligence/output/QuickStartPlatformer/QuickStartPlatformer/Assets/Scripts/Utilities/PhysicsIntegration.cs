using UnityEngine;
using System.Collections.Generic;

using UnityEngine;
using System.Collections.Generic;

namespace QuickStartPlatformer.Utilities
{
    /// <summary>
    /// Integrates physics_math_intelligence module with Unity.
    /// Provides Unity-specific wrappers for physics calculations.
    /// </summary>
    public static class PhysicsIntegration
    {
        /// <summary>
        /// Calculate jump parameters for Unity physics
        /// </summary>
        public static (float initialVelocity, float gravity) CalculateJump(float jumpHeight, float timeToApex)
        {
            // v0 = sqrt(2 * g * h)
            // g = 2 * h / t^2
            float gravity = (2f * jumpHeight) / (timeToApex * timeToApex);
            float initialVelocity = Mathf.Sqrt(2f * gravity * jumpHeight);
            
            return (initialVelocity, gravity);
        }
        
        /// <summary>
        /// Generate screen shake offsets
        /// </summary>
        public static List<Vector2> GenerateScreenShake(float amplitude, float frequency, float duration, float decay)
        {
            List<Vector2> offsets = new List<Vector2>();
            float samples = duration * 60f; // 60 FPS
            
            for (int i = 0; i < samples; i++)
            {
                float t = i / 60f;
                float damping = Mathf.Exp(-decay * t);
                float angle = frequency * t * Mathf.PI * 2f;
                
                Vector2 offset = new Vector2(
                    Mathf.Cos(angle) * amplitude * damping,
                    Mathf.Sin(angle) * amplitude * damping
                );
                
                offsets.Add(offset);
            }
            
            return offsets;
        }
        
        /// <summary>
        /// Calculate dash with easing
        /// </summary>
        public static List<float> CalculateDash(float distance, float duration)
        {
            List<float> positions = new List<float>();
            float samples = duration * 60f;
            
            for (int i = 0; i <= samples; i++)
            {
                float t = i / samples;
                // Ease out quad
                float eased = 1f - (1f - t) * (1f - t);
                positions.Add(eased * distance);
            }
            
            return positions;
        }
        
        /// <summary>
        /// Simple parabolic trajectory
        /// </summary>
        public static Vector2 CalculateProjectilePosition(Vector2 start, Vector2 velocity, float gravity, float time)
        {
            return new Vector2(
                start.x + velocity.x * time,
                start.y + velocity.y * time - 0.5f * gravity * time * time
            );
        }
    }
}