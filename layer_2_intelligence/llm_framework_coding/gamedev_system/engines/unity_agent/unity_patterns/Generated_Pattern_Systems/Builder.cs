using UnityEngine;

/// <summary>
/// Builder pattern for complex character creation
/// </summary>
public class CharacterBuilder
{
    private GameObject character;
    private CharacterStats stats;
    private CharacterEquipment equipment;
    
    public CharacterBuilder(GameObject characterPrefab)
    {
        character = Object.Instantiate(characterPrefab);
        stats = character.GetComponent<CharacterStats>();
        equipment = character.GetComponent<CharacterEquipment>();
        
        if (stats == null)
            stats = character.AddComponent<CharacterStats>();
        
        if (equipment == null)
            equipment = character.AddComponent<CharacterEquipment>();
    }
    
    public CharacterBuilder SetName(string name)
    {
        character.name = name;
        return this;
    }
    
    public CharacterBuilder SetStats(int health, int mana, int strength, int intelligence)
    {
        stats.maxHealth = health;
        stats.currentHealth = health;
        stats.maxMana = mana;
        stats.currentMana = mana;
        stats.strength = strength;
        stats.intelligence = intelligence;
        return this;
    }
    
    public CharacterBuilder SetPosition(Vector3 position)
    {
        character.transform.position = position;
        return this;
    }
    
    public CharacterBuilder EquipWeapon(GameObject weaponPrefab)
    {
        equipment.EquipWeapon(weaponPrefab);
        return this;
    }
    
    public CharacterBuilder EquipArmor(GameObject armorPrefab)
    {
        equipment.EquipArmor(armorPrefab);
        return this;
    }
    
    public CharacterBuilder AddAbility(string abilityName)
    {
        stats.abilities.Add(abilityName);
        return this;
    }
    
    public GameObject Build()
    {
        return character;
    }
}

public class CharacterStats : MonoBehaviour
{
    public int maxHealth;
    public int currentHealth;
    public int maxMana;
    public int currentMana;
    public int strength;
    public int intelligence;
    public System.Collections.Generic.List<string> abilities = new System.Collections.Generic.List<string>();
}

public class CharacterEquipment : MonoBehaviour
{
    public GameObject weapon;
    public GameObject armor;
    
    public void EquipWeapon(GameObject weaponPrefab)
    {
        if (weapon != null)
            Destroy(weapon);
        
        weapon = Instantiate(weaponPrefab, transform);
    }
    
    public void EquipArmor(GameObject armorPrefab)
    {
        if (armor != null)
            Destroy(armor);
        
        armor = Instantiate(armorPrefab, transform);
    }
}

/// <summary>
/// Example Usage
/// </summary>
public class CharacterCreator : MonoBehaviour
{
    public GameObject characterPrefab;
    public GameObject swordPrefab;
    public GameObject armorPrefab;
    
    void Start()
    {
        GameObject warrior = new CharacterBuilder(characterPrefab)
            .SetName("Warrior")
            .SetStats(health: 200, mana: 50, strength: 20, intelligence: 5)
            .SetPosition(new Vector3(0, 0, 0))
            .EquipWeapon(swordPrefab)
            .EquipArmor(armorPrefab)
            .AddAbility("Power Strike")
            .AddAbility("Shield Bash")
            .Build();
    }
}
