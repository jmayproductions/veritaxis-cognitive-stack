using UnityEngine;
using Game.AI;

/// <summary>
/// Example: Flocking behavior for birds
/// </summary>
public class Example_FlockingBirds : MonoBehaviour
{
    [SerializeField] private GameObject birdPrefab;
    [SerializeField] private int birdCount = 20;
    [SerializeField] private float spawnRadius = 10f;
    
    private void Start()
    {
        for (int i = 0; i < birdCount; i++)
        {
            Vector3 position = transform.position + Random.insideUnitSphere * spawnRadius;
            GameObject bird = Instantiate(birdPrefab, position, Quaternion.identity);
            
            // Add flocking
            var flocking = bird.AddComponent<FlockingAgent>();
        }
    }
}