using UnityEngine;

namespace GameProject.Data
{
    [CreateAssetMenu(fileName = "WeaponData", menuName = "Game/Weapons/New Weapon")]
    public class WeaponData : ScriptableObject
    {
        public string weaponName;
        public int damage;
        public float attackSpeed;
        public float range;
        public Sprite weaponSprite;
    }
}