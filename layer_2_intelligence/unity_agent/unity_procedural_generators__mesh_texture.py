"""
Unity Procedural Generation - Mesh & Texture Generator
Module #179

Generates procedural mesh and texture synthesis systems.
"""


class MeshTextureGenerator:
    """Generator for mesh and texture systems"""
    
    def generate_mesh_generator(self) -> str:
        """
        Generate Procedural Mesh Generator
        
        Creates custom meshes procedurally
        """
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Procedural Mesh Generator - Creates custom meshes
/// Part of Module #179: Unity Procedural Generation
/// </summary>
public class ProceduralMeshGenerator : MonoBehaviour
{
    [Header("Mesh Settings")]
    [SerializeField] private MeshFilter meshFilter;
    [SerializeField] private MeshRenderer meshRenderer;
    [SerializeField] private MeshCollider meshCollider;
    
    [Header("Generation Type")]
    [SerializeField] private MeshType meshType = MeshType.Plane;
    
    [Header("Plane Settings")]
    [SerializeField] private int planeWidth = 10;
    [SerializeField] private int planeHeight = 10;
    [SerializeField] private float planeScale = 1f;
    
    [Header("Sphere Settings")]
    [SerializeField] private float sphereRadius = 1f;
    [SerializeField] private int sphereSegments = 32;
    [SerializeField] private int sphereRings = 16;
    
    [Header("Cylinder Settings")]
    [SerializeField] private float cylinderRadius = 0.5f;
    [SerializeField] private float cylinderHeight = 2f;
    [SerializeField] private int cylinderSegments = 32;
    
    [Header("Noise Displacement")]
    [SerializeField] private bool applyNoise = false;
    [SerializeField] private float noiseScale = 1f;
    [SerializeField] private float noiseStrength = 0.5f;
    
    public enum MeshType
    {
        Plane,
        Sphere,
        Cylinder,
        Cube,
        Pyramid,
        Torus
    }
    
    private void Start()
    {
        if (meshFilter == null)
        {
            meshFilter = GetComponent<MeshFilter>();
        }
        
        if (meshRenderer == null)
        {
            meshRenderer = GetComponent<MeshRenderer>();
        }
        
        GenerateMesh();
    }
    
    /// <summary>
    /// Generate mesh based on type
    /// </summary>
    public void GenerateMesh()
    {
        Mesh mesh = null;
        
        switch (meshType)
        {
            case MeshType.Plane:
                mesh = GeneratePlane();
                break;
            case MeshType.Sphere:
                mesh = GenerateSphere();
                break;
            case MeshType.Cylinder:
                mesh = GenerateCylinder();
                break;
            case MeshType.Cube:
                mesh = GenerateCube();
                break;
            case MeshType.Pyramid:
                mesh = GeneratePyramid();
                break;
            case MeshType.Torus:
                mesh = GenerateTorus();
                break;
        }
        
        if (mesh != null)
        {
            if (applyNoise)
            {
                ApplyNoiseDisplacement(mesh);
            }
            
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            
            if (meshFilter != null)
            {
                meshFilter.mesh = mesh;
            }
            
            if (meshCollider != null)
            {
                meshCollider.sharedMesh = mesh;
            }
        }
    }
    
    /// <summary>
    /// Generate plane mesh
    /// </summary>
    private Mesh GeneratePlane()
    {
        Mesh mesh = new Mesh();
        mesh.name = "ProceduralPlane";
        
        List<Vector3> vertices = new List<Vector3>();
        List<Vector2> uvs = new List<Vector2>();
        List<int> triangles = new List<int>();
        
        for (int y = 0; y <= planeHeight; y++)
        {
            for (int x = 0; x <= planeWidth; x++)
            {
                vertices.Add(new Vector3(x * planeScale, 0, y * planeScale));
                uvs.Add(new Vector2((float)x / planeWidth, (float)y / planeHeight));
            }
        }
        
        for (int y = 0; y < planeHeight; y++)
        {
            for (int x = 0; x < planeWidth; x++)
            {
                int i = y * (planeWidth + 1) + x;
                
                triangles.Add(i);
                triangles.Add(i + planeWidth + 1);
                triangles.Add(i + 1);
                
                triangles.Add(i + 1);
                triangles.Add(i + planeWidth + 1);
                triangles.Add(i + planeWidth + 2);
            }
        }
        
        mesh.SetVertices(vertices);
        mesh.SetUVs(0, uvs);
        mesh.SetTriangles(triangles, 0);
        
        return mesh;
    }
    
    /// <summary>
    /// Generate sphere mesh
    /// </summary>
    private Mesh GenerateSphere()
    {
        Mesh mesh = new Mesh();
        mesh.name = "ProceduralSphere";
        
        List<Vector3> vertices = new List<Vector3>();
        List<Vector2> uvs = new List<Vector2>();
        List<int> triangles = new List<int>();
        
        for (int ring = 0; ring <= sphereRings; ring++)
        {
            float phi = Mathf.PI * ring / sphereRings;
            
            for (int segment = 0; segment <= sphereSegments; segment++)
            {
                float theta = 2f * Mathf.PI * segment / sphereSegments;
                
                float x = sphereRadius * Mathf.Sin(phi) * Mathf.Cos(theta);
                float y = sphereRadius * Mathf.Cos(phi);
                float z = sphereRadius * Mathf.Sin(phi) * Mathf.Sin(theta);
                
                vertices.Add(new Vector3(x, y, z));
                uvs.Add(new Vector2((float)segment / sphereSegments, (float)ring / sphereRings));
            }
        }
        
        for (int ring = 0; ring < sphereRings; ring++)
        {
            for (int segment = 0; segment < sphereSegments; segment++)
            {
                int current = ring * (sphereSegments + 1) + segment;
                int next = current + sphereSegments + 1;
                
                triangles.Add(current);
                triangles.Add(next);
                triangles.Add(current + 1);
                
                triangles.Add(current + 1);
                triangles.Add(next);
                triangles.Add(next + 1);
            }
        }
        
        mesh.SetVertices(vertices);
        mesh.SetUVs(0, uvs);
        mesh.SetTriangles(triangles, 0);
        
        return mesh;
    }
    
    /// <summary>
    /// Generate cylinder mesh
    /// </summary>
    private Mesh GenerateCylinder()
    {
        Mesh mesh = new Mesh();
        mesh.name = "ProceduralCylinder";
        
        List<Vector3> vertices = new List<Vector3>();
        List<Vector2> uvs = new List<Vector2>();
        List<int> triangles = new List<int>();
        
        float halfHeight = cylinderHeight * 0.5f;
        
        // Bottom cap center
        vertices.Add(new Vector3(0, -halfHeight, 0));
        uvs.Add(new Vector2(0.5f, 0.5f));
        
        // Bottom cap vertices
        for (int i = 0; i <= cylinderSegments; i++)
        {
            float angle = 2f * Mathf.PI * i / cylinderSegments;
            float x = cylinderRadius * Mathf.Cos(angle);
            float z = cylinderRadius * Mathf.Sin(angle);
            
            vertices.Add(new Vector3(x, -halfHeight, z));
            uvs.Add(new Vector2((float)i / cylinderSegments, 0));
        }
        
        // Top cap vertices
        for (int i = 0; i <= cylinderSegments; i++)
        {
            float angle = 2f * Mathf.PI * i / cylinderSegments;
            float x = cylinderRadius * Mathf.Cos(angle);
            float z = cylinderRadius * Mathf.Sin(angle);
            
            vertices.Add(new Vector3(x, halfHeight, z));
            uvs.Add(new Vector2((float)i / cylinderSegments, 1));
        }
        
        // Top cap center
        vertices.Add(new Vector3(0, halfHeight, 0));
        uvs.Add(new Vector2(0.5f, 0.5f));
        
        // Side triangles
        int bottomStart = 1;
        int topStart = cylinderSegments + 2;
        
        for (int i = 0; i < cylinderSegments; i++)
        {
            triangles.Add(bottomStart + i);
            triangles.Add(topStart + i);
            triangles.Add(bottomStart + i + 1);
            
            triangles.Add(bottomStart + i + 1);
            triangles.Add(topStart + i);
            triangles.Add(topStart + i + 1);
        }
        
        // Bottom cap triangles
        for (int i = 0; i < cylinderSegments; i++)
        {
            triangles.Add(0);
            triangles.Add(bottomStart + i + 1);
            triangles.Add(bottomStart + i);
        }
        
        // Top cap triangles
        int topCenter = vertices.Count - 1;
        for (int i = 0; i < cylinderSegments; i++)
        {
            triangles.Add(topCenter);
            triangles.Add(topStart + i);
            triangles.Add(topStart + i + 1);
        }
        
        mesh.SetVertices(vertices);
        mesh.SetUVs(0, uvs);
        mesh.SetTriangles(triangles, 0);
        
        return mesh;
    }
    
    /// <summary>
    /// Generate cube mesh
    /// </summary>
    private Mesh GenerateCube()
    {
        Mesh mesh = new Mesh();
        mesh.name = "ProceduralCube";
        
        Vector3[] vertices = {
            // Front
            new Vector3(-0.5f, -0.5f, -0.5f),
            new Vector3(0.5f, -0.5f, -0.5f),
            new Vector3(0.5f, 0.5f, -0.5f),
            new Vector3(-0.5f, 0.5f, -0.5f),
            // Back
            new Vector3(-0.5f, -0.5f, 0.5f),
            new Vector3(0.5f, -0.5f, 0.5f),
            new Vector3(0.5f, 0.5f, 0.5f),
            new Vector3(-0.5f, 0.5f, 0.5f)
        };
        
        int[] triangles = {
            0, 2, 1, 0, 3, 2, // Front
            5, 7, 4, 5, 6, 7, // Back
            4, 3, 0, 4, 7, 3, // Left
            1, 6, 5, 1, 2, 6, // Right
            3, 6, 2, 3, 7, 6, // Top
            4, 1, 5, 4, 0, 1  // Bottom
        };
        
        mesh.vertices = vertices;
        mesh.triangles = triangles;
        
        return mesh;
    }
    
    /// <summary>
    /// Generate pyramid mesh
    /// </summary>
    private Mesh GeneratePyramid()
    {
        Mesh mesh = new Mesh();
        mesh.name = "ProceduralPyramid";
        
        Vector3[] vertices = {
            new Vector3(-0.5f, 0, -0.5f),
            new Vector3(0.5f, 0, -0.5f),
            new Vector3(0.5f, 0, 0.5f),
            new Vector3(-0.5f, 0, 0.5f),
            new Vector3(0, 1, 0)
        };
        
        int[] triangles = {
            0, 2, 1, 0, 3, 2, // Base
            0, 1, 4, // Side 1
            1, 2, 4, // Side 2
            2, 3, 4, // Side 3
            3, 0, 4  // Side 4
        };
        
        mesh.vertices = vertices;
        mesh.triangles = triangles;
        
        return mesh;
    }
    
    /// <summary>
    /// Generate torus mesh
    /// </summary>
    private Mesh GenerateTorus()
    {
        Mesh mesh = new Mesh();
        mesh.name = "ProceduralTorus";
        
        float majorRadius = 1f;
        float minorRadius = 0.3f;
        int majorSegments = 32;
        int minorSegments = 16;
        
        List<Vector3> vertices = new List<Vector3>();
        List<int> triangles = new List<int>();
        
        for (int i = 0; i <= majorSegments; i++)
        {
            float u = 2f * Mathf.PI * i / majorSegments;
            
            for (int j = 0; j <= minorSegments; j++)
            {
                float v = 2f * Mathf.PI * j / minorSegments;
                
                float x = (majorRadius + minorRadius * Mathf.Cos(v)) * Mathf.Cos(u);
                float y = minorRadius * Mathf.Sin(v);
                float z = (majorRadius + minorRadius * Mathf.Cos(v)) * Mathf.Sin(u);
                
                vertices.Add(new Vector3(x, y, z));
            }
        }
        
        for (int i = 0; i < majorSegments; i++)
        {
            for (int j = 0; j < minorSegments; j++)
            {
                int current = i * (minorSegments + 1) + j;
                int next = current + minorSegments + 1;
                
                triangles.Add(current);
                triangles.Add(next);
                triangles.Add(current + 1);
                
                triangles.Add(current + 1);
                triangles.Add(next);
                triangles.Add(next + 1);
            }
        }
        
        mesh.SetVertices(vertices);
        mesh.SetTriangles(triangles, 0);
        
        return mesh;
    }
    
    /// <summary>
    /// Apply noise displacement to mesh
    /// </summary>
    private void ApplyNoiseDisplacement(Mesh mesh)
    {
        Vector3[] vertices = mesh.vertices;
        Vector3[] normals = mesh.normals;
        
        for (int i = 0; i < vertices.Length; i++)
        {
            float noise = Mathf.PerlinNoise(
                vertices[i].x * noiseScale,
                vertices[i].z * noiseScale
            );
            
            vertices[i] += normals[i] * noise * noiseStrength;
        }
        
        mesh.vertices = vertices;
    }
}
'''
    
    def generate_texture_generator(self) -> str:
        """
        Generate Procedural Texture Generator
        
        Creates textures procedurally using noise and patterns
        """
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Procedural Texture Generator - Creates textures using noise
/// Part of Module #179: Unity Procedural Generation
/// </summary>
public class ProceduralTextureGenerator : MonoBehaviour
{
    [Header("Texture Settings")]
    [SerializeField] private int textureWidth = 512;
    [SerializeField] private int textureHeight = 512;
    [SerializeField] private TextureFormat textureFormat = TextureFormat.RGBA32;
    
    [Header("Pattern Type")]
    [SerializeField] private PatternType patternType = PatternType.PerlinNoise;
    
    [Header("Noise Settings")]
    [SerializeField] private float noiseScale = 20f;
    [SerializeField] private int octaves = 4;
    [SerializeField] private float persistence = 0.5f;
    [SerializeField] private float lacunarity = 2f;
    [SerializeField] private int seed = 0;
    
    [Header("Color Settings")]
    [SerializeField] private Gradient colorGradient;
    [SerializeField] private bool useGradient = true;
    [SerializeField] private Color baseColor = Color.white;
    [SerializeField] private Color secondaryColor = Color.black;
    
    [Header("Cellular Settings")]
    [SerializeField] private int cellCount = 20;
    [SerializeField] private CellularDistanceType distanceType = CellularDistanceType.Euclidean;
    
    [Header("Output")]
    [SerializeField] private Renderer targetRenderer;
    [SerializeField] private string materialTextureProperty = "_MainTex";
    
    public enum PatternType
    {
        PerlinNoise,
        SimplexNoise,
        Cellular,
        Checkerboard,
        Stripes,
        Circles,
        Wood,
        Marble,
        Clouds
    }
    
    public enum CellularDistanceType
    {
        Euclidean,
        Manhattan,
        Chebyshev
    }
    
    private Texture2D generatedTexture;
    
    private void Start()
    {
        GenerateTexture();
    }
    
    /// <summary>
    /// Generate texture
    /// </summary>
    public void GenerateTexture()
    {
        generatedTexture = new Texture2D(textureWidth, textureHeight, textureFormat, false);
        generatedTexture.name = "ProceduralTexture";
        
        Color[] pixels = new Color[textureWidth * textureHeight];
        
        switch (patternType)
        {
            case PatternType.PerlinNoise:
                pixels = GeneratePerlinNoise();
                break;
            case PatternType.SimplexNoise:
                pixels = GenerateSimplexNoise();
                break;
            case PatternType.Cellular:
                pixels = GenerateCellular();
                break;
            case PatternType.Checkerboard:
                pixels = GenerateCheckerboard();
                break;
            case PatternType.Stripes:
                pixels = GenerateStripes();
                break;
            case PatternType.Circles:
                pixels = GenerateCircles();
                break;
            case PatternType.Wood:
                pixels = GenerateWood();
                break;
            case PatternType.Marble:
                pixels = GenerateMarble();
                break;
            case PatternType.Clouds:
                pixels = GenerateClouds();
                break;
        }
        
        generatedTexture.SetPixels(pixels);
        generatedTexture.Apply();
        
        ApplyTexture();
    }
    
    /// <summary>
    /// Generate Perlin noise texture
    /// </summary>
    private Color[] GeneratePerlinNoise()
    {
        Color[] pixels = new Color[textureWidth * textureHeight];
        System.Random prng = new System.Random(seed);
        Vector2[] octaveOffsets = new Vector2[octaves];
        
        for (int i = 0; i < octaves; i++)
        {
            float offsetX = prng.Next(-100000, 100000);
            float offsetY = prng.Next(-100000, 100000);
            octaveOffsets[i] = new Vector2(offsetX, offsetY);
        }
        
        for (int y = 0; y < textureHeight; y++)
        {
            for (int x = 0; x < textureWidth; x++)
            {
                float amplitude = 1f;
                float frequency = 1f;
                float noiseValue = 0f;
                
                for (int i = 0; i < octaves; i++)
                {
                    float sampleX = x / noiseScale * frequency + octaveOffsets[i].x;
                    float sampleY = y / noiseScale * frequency + octaveOffsets[i].y;
                    
                    float perlin = Mathf.PerlinNoise(sampleX, sampleY) * 2 - 1;
                    noiseValue += perlin * amplitude;
                    
                    amplitude *= persistence;
                    frequency *= lacunarity;
                }
                
                noiseValue = (noiseValue + 1f) * 0.5f;
                pixels[y * textureWidth + x] = GetColor(noiseValue);
            }
        }
        
        return pixels;
    }
    
    /// <summary>
    /// Generate simplex noise texture (approximation using Perlin)
    /// </summary>
    private Color[] GenerateSimplexNoise()
    {
        return GeneratePerlinNoise(); // Unity doesn't have built-in simplex noise
    }
    
    /// <summary>
    /// Generate cellular/Voronoi texture
    /// </summary>
    private Color[] GenerateCellular()
    {
        Color[] pixels = new Color[textureWidth * textureHeight];
        System.Random prng = new System.Random(seed);
        
        Vector2[] cellPoints = new Vector2[cellCount];
        for (int i = 0; i < cellCount; i++)
        {
            cellPoints[i] = new Vector2(
                prng.Next(0, textureWidth),
                prng.Next(0, textureHeight)
            );
        }
        
        for (int y = 0; y < textureHeight; y++)
        {
            for (int x = 0; x < textureWidth; x++)
            {
                float minDistance = float.MaxValue;
                
                foreach (var point in cellPoints)
                {
                    float distance = GetDistance(
                        new Vector2(x, y),
                        point,
                        distanceType
                    );
                    
                    if (distance < minDistance)
                    {
                        minDistance = distance;
                    }
                }
                
                float normalizedDistance = minDistance / Mathf.Max(textureWidth, textureHeight);
                pixels[y * textureWidth + x] = GetColor(normalizedDistance);
            }
        }
        
        return pixels;
    }
    
    /// <summary>
    /// Get distance based on type
    /// </summary>
    private float GetDistance(Vector2 a, Vector2 b, CellularDistanceType type)
    {
        switch (type)
        {
            case CellularDistanceType.Euclidean:
                return Vector2.Distance(a, b);
                
            case CellularDistanceType.Manhattan:
                return Mathf.Abs(a.x - b.x) + Mathf.Abs(a.y - b.y);
                
            case CellularDistanceType.Chebyshev:
                return Mathf.Max(Mathf.Abs(a.x - b.x), Mathf.Abs(a.y - b.y));
                
            default:
                return Vector2.Distance(a, b);
        }
    }
    
    /// <summary>
    /// Generate checkerboard pattern
    /// </summary>
    private Color[] GenerateCheckerboard()
    {
        Color[] pixels = new Color[textureWidth * textureHeight];
        int squareSize = textureWidth / 8;
        
        for (int y = 0; y < textureHeight; y++)
        {
            for (int x = 0; x < textureWidth; x++)
            {
                bool isWhite = ((x / squareSize) + (y / squareSize)) % 2 == 0;
                pixels[y * textureWidth + x] = isWhite ? baseColor : secondaryColor;
            }
        }
        
        return pixels;
    }
    
    /// <summary>
    /// Generate stripes pattern
    /// </summary>
    private Color[] GenerateStripes()
    {
        Color[] pixels = new Color[textureWidth * textureHeight];
        int stripeWidth = textureWidth / 10;
        
        for (int y = 0; y < textureHeight; y++)
        {
            for (int x = 0; x < textureWidth; x++)
            {
                bool isStripe = (x / stripeWidth) % 2 == 0;
                pixels[y * textureWidth + x] = isStripe ? baseColor : secondaryColor;
            }
        }
        
        return pixels;
    }
    
    /// <summary>
    /// Generate circles pattern
    /// </summary>
    private Color[] GenerateCircles()
    {
        Color[] pixels = new Color[textureWidth * textureHeight];
        Vector2 center = new Vector2(textureWidth / 2f, textureHeight / 2f);
        float maxDistance = Vector2.Distance(Vector2.zero, center);
        
        for (int y = 0; y < textureHeight; y++)
        {
            for (int x = 0; x < textureWidth; x++)
            {
                float distance = Vector2.Distance(new Vector2(x, y), center);
                float normalizedDistance = distance / maxDistance;
                pixels[y * textureWidth + x] = GetColor(normalizedDistance);
            }
        }
        
        return pixels;
    }
    
    /// <summary>
    /// Generate wood pattern
    /// </summary>
    private Color[] GenerateWood()
    {
        Color[] pixels = new Color[textureWidth * textureHeight];
        Vector2 center = new Vector2(textureWidth / 2f, textureHeight / 2f);
        
        for (int y = 0; y < textureHeight; y++)
        {
            for (int x = 0; x < textureWidth; x++)
            {
                float distance = Vector2.Distance(new Vector2(x, y), center);
                float noise = Mathf.PerlinNoise(x / noiseScale, y / noiseScale);
                float value = Mathf.Sin(distance / 10f + noise * 5f) * 0.5f + 0.5f;
                
                pixels[y * textureWidth + x] = GetColor(value);
            }
        }
        
        return pixels;
    }
    
    /// <summary>
    /// Generate marble pattern
    /// </summary>
    private Color[] GenerateMarble()
    {
        Color[] pixels = new Color[textureWidth * textureHeight];
        
        for (int y = 0; y < textureHeight; y++)
        {
            for (int x = 0; x < textureWidth; x++)
            {
                float noise1 = Mathf.PerlinNoise(x / noiseScale, y / noiseScale);
                float noise2 = Mathf.PerlinNoise(x / (noiseScale * 2f), y / (noiseScale * 2f));
                float value = Mathf.Sin((x + y) / 20f + noise1 * 10f + noise2 * 5f) * 0.5f + 0.5f;
                
                pixels[y * textureWidth + x] = GetColor(value);
            }
        }
        
        return pixels;
    }
    
    /// <summary>
    /// Generate clouds pattern
    /// </summary>
    private Color[] GenerateClouds()
    {
        return GeneratePerlinNoise();
    }
    
    /// <summary>
    /// Get color from value
    /// </summary>
    private Color GetColor(float value)
    {
        if (useGradient && colorGradient != null)
        {
            return colorGradient.Evaluate(value);
        }
        else
        {
            return Color.Lerp(secondaryColor, baseColor, value);
        }
    }
    
    /// <summary>
    /// Apply texture to renderer
    /// </summary>
    private void ApplyTexture()
    {
        if (targetRenderer != null && generatedTexture != null)
        {
            targetRenderer.material.SetTexture(materialTextureProperty, generatedTexture);
        }
    }
    
    /// <summary>
    /// Save texture to file
    /// </summary>
    public void SaveTexture(string filename)
    {
        if (generatedTexture != null)
        {
            byte[] bytes = generatedTexture.EncodeToPNG();
            string path = Application.dataPath + "/" + filename + ".png";
            System.IO.File.WriteAllBytes(path, bytes);
            Debug.Log($"Saved texture to: {path}");
        }
    }
    
    public Texture2D GetTexture() => generatedTexture;
}
'''
    
    def generate_all_mesh_texture_systems(self) -> dict:
        """Generate all mesh and texture systems"""
        return {
            "ProceduralMeshGenerator.cs": self.generate_mesh_generator(),
            "ProceduralTextureGenerator.cs": self.generate_texture_generator(),
        }
