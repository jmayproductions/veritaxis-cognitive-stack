using UnityEngine;
using UnityEngine.Events;
using System;

namespace GameProject.Combat
{
    // Interface for anything that can take damage
    public interface IDamageable
    {
        void TakeDamage(int damage);
        void Heal(int amount);
        bool IsDead { get; }
    }
    
    public class HealthSystem : MonoBehaviour, IDamageable
    {
        [Header("Health")]
        [SerializeField] private int maxHealth = 100;
        [SerializeField] private bool destroyOnDeath = true;
        [SerializeField] private float deathDelay = 0f;
        
        [Header("Events")]
        public UnityEvent<int> OnHealthChanged;
        public UnityEvent OnDeath;
        public UnityEvent<int> OnDamageTaken;
        public UnityEvent<int> OnHealed;
        
        private int currentHealth;
        private bool isDead;
        
        public int CurrentHealth => currentHealth;
        public int MaxHealth => maxHealth;
        public float HealthPercent => (float)currentHealth / maxHealth;
        public bool IsDead => isDead;
        
        private void Awake()
        {
            currentHealth = maxHealth;
        }
        
        public void TakeDamage(int damage)
        {
            if (isDead) return;
            
            damage = Mathf.Max(0, damage);
            currentHealth -= damage;
            currentHealth = Mathf.Max(0, currentHealth);
            
            OnHealthChanged?.Invoke(currentHealth);
            OnDamageTaken?.Invoke(damage);
            
            if (currentHealth <= 0)
            {
                Die();
            }
        }
        
        public void Heal(int amount)
        {
            if (isDead) return;
            
            amount = Mathf.Max(0, amount);
            currentHealth += amount;
            currentHealth = Mathf.Min(maxHealth, currentHealth);
            
            OnHealthChanged?.Invoke(currentHealth);
            OnHealed?.Invoke(amount);
        }
        
        private void Die()
        {
            if (isDead) return;
            
            isDead = true;
            OnDeath?.Invoke();
            
            // Disable physics
            if (TryGetComponent<Rigidbody2D>(out var rb))
            {
                rb.simulated = false;
            }
            
            // Disable colliders
            foreach (var collider in GetComponents<Collider2D>())
            {
                collider.enabled = false;
            }
            
            if (destroyOnDeath)
            {
                Destroy(gameObject, deathDelay);
            }
        }
        
        public void SetMaxHealth(int newMaxHealth)
        {
            maxHealth = newMaxHealth;
            currentHealth = Mathf.Min(currentHealth, maxHealth);
            OnHealthChanged?.Invoke(currentHealth);
        }
    }
}