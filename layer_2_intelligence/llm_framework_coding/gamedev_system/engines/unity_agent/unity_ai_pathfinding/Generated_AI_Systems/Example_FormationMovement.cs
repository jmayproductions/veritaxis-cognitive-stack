using UnityEngine;
using Game.AI;

/// <summary>
/// Example: Formation movement for squad
/// </summary>
public class Example_FormationMovement : MonoBehaviour
{
    [SerializeField] private GameObject unitPrefab;
    [SerializeField] private int unitCount = 5;
    
    private FormationManager formation;
    
    private void Start()
    {
        // Create formation manager
        formation = gameObject.AddComponent<FormationManager>();
        
        // Spawn units
        for (int i = 0; i < unitCount; i++)
        {
            Vector3 position = transform.position + Random.insideUnitSphere * 2f;
            GameObject unit = Instantiate(unitPrefab, position, Quaternion.identity);
            
            // Add to formation
            unit.AddComponent<FormationMover>();
            formation.AddMember(unit);
        }
        
        formation.SetFormationType(FormationType.Wedge);
    }
    
    private void Update()
    {
        // Move formation with WASD
        Vector3 input = new Vector3(Input.GetAxis("Horizontal"), 0f, Input.GetAxis("Vertical"));
        transform.position += input * 5f * Time.deltaTime;
    }
}