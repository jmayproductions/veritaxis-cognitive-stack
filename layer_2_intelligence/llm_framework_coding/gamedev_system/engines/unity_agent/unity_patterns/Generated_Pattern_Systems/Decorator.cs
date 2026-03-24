using UnityEngine;

/// <summary>
/// Decorator pattern for weapon enhancements
/// </summary>
public interface IWeapon
{
    int GetDamage();
    float GetFireRate();
    string GetDescription();
}

/// <summary>
/// Base weapon
/// </summary>
public class BaseWeapon : IWeapon
{
    protected int baseDamage = 10;
    protected float baseFireRate = 1f;
    
    public virtual int GetDamage()
    {
        return baseDamage;
    }
    
    public virtual float GetFireRate()
    {
        return baseFireRate;
    }
    
    public virtual string GetDescription()
    {
        return "Basic Weapon";
    }
}

/// <summary>
/// Base weapon decorator
/// </summary>
public abstract class WeaponDecorator : IWeapon
{
    protected IWeapon weapon;
    
    public WeaponDecorator(IWeapon weapon)
    {
        this.weapon = weapon;
    }
    
    public virtual int GetDamage()
    {
        return weapon.GetDamage();
    }
    
    public virtual float GetFireRate()
    {
        return weapon.GetFireRate();
    }
    
    public virtual string GetDescription()
    {
        return weapon.GetDescription();
    }
}

/// <summary>
/// Fire damage decorator
/// </summary>
public class FireDamageDecorator : WeaponDecorator
{
    private int bonusDamage = 5;
    
    public FireDamageDecorator(IWeapon weapon) : base(weapon) { }
    
    public override int GetDamage()
    {
        return weapon.GetDamage() + bonusDamage;
    }
    
    public override string GetDescription()
    {
        return weapon.GetDescription() + " + Fire Damage";
    }
}

/// <summary>
/// Rapid fire decorator
/// </summary>
public class RapidFireDecorator : WeaponDecorator
{
    private float fireRateMultiplier = 2f;
    
    public RapidFireDecorator(IWeapon weapon) : base(weapon) { }
    
    public override float GetFireRate()
    {
        return weapon.GetFireRate() * fireRateMultiplier;
    }
    
    public override string GetDescription()
    {
        return weapon.GetDescription() + " + Rapid Fire";
    }
}

/// <summary>
/// Explosive rounds decorator
/// </summary>
public class ExplosiveRoundsDecorator : WeaponDecorator
{
    private int explosionDamage = 15;
    
    public ExplosiveRoundsDecorator(IWeapon weapon) : base(weapon) { }
    
    public override int GetDamage()
    {
        return weapon.GetDamage() + explosionDamage;
    }
    
    public override string GetDescription()
    {
        return weapon.GetDescription() + " + Explosive Rounds";
    }
}

/// <summary>
/// Example Usage
/// </summary>
public class WeaponSystem : MonoBehaviour
{
    void Start()
    {
        // Start with base weapon
        IWeapon weapon = new BaseWeapon();
        Debug.Log($"{weapon.GetDescription()}: Damage={weapon.GetDamage()}, FireRate={weapon.GetFireRate()}");
        
        // Add fire damage
        weapon = new FireDamageDecorator(weapon);
        Debug.Log($"{weapon.GetDescription()}: Damage={weapon.GetDamage()}, FireRate={weapon.GetFireRate()}");
        
        // Add rapid fire
        weapon = new RapidFireDecorator(weapon);
        Debug.Log($"{weapon.GetDescription()}: Damage={weapon.GetDamage()}, FireRate={weapon.GetFireRate()}");
        
        // Add explosive rounds
        weapon = new ExplosiveRoundsDecorator(weapon);
        Debug.Log($"{weapon.GetDescription()}: Damage={weapon.GetDamage()}, FireRate={weapon.GetFireRate()}");
    }
}
