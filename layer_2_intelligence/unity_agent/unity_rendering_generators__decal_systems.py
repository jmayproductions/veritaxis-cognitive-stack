"""
Decal System Generator - Module #185
Generates decal projection systems
"""

class DecalSystemGenerator:
    """Generates Unity decal systems"""
    
    @staticmethod
    def generate_decal_projector():
        """Generate decal projection system"""
        return '''using UnityEngine;

/// <summary>
/// Decal projector for bullet holes, blood, etc.
/// </summary>
public class DecalProjector : MonoBehaviour
{
    [Header("Decal Settings")]
    public Material decalMaterial;
    public Vector3 projectionSize = new Vector3(1, 1, 1);
    public float fadeTime = 10f;
    public bool autoDestroy = true;

    private Projector projector;

    private void Start()
    {
        projector = gameObject.AddComponent<Projector>();
        projector.material = decalMaterial;
        projector.orthographic = true;
        projector.orthographicSize = projectionSize.x * 0.5f;
        projector.nearClipPlane = 0f;
        projector.farClipPlane = projectionSize.z;

        if (autoDestroy)
        {
            Destroy(gameObject, fadeTime);
        }
    }

    public static void CreateDecal(Vector3 position, Quaternion rotation, Material material)
    {
        GameObject decalObj = new GameObject("Decal");
        decalObj.transform.position = position;
        decalObj.transform.rotation = rotation;
        
        DecalProjector decal = decalObj.AddComponent<DecalProjector>();
        decal.decalMaterial = material;
    }
}
'''

    @staticmethod
    def generate_all():
        """Generate all decal systems"""
        return {
            'DecalProjector.cs': DecalSystemGenerator.generate_decal_projector(),
        }
