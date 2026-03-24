using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.AI
{
    /// <summary>
    /// A* pathfinding implementation
    /// </summary>
    public class AStarPathfinder
    {
        public class Node
        {
            public Vector3 Position;
            public int GridX, GridY;
            public bool Walkable;
            public float GCost, HCost;
            public Node Parent;
            
            public float FCost => GCost + HCost;
            
            public Node(Vector3 position, int gridX, int gridY, bool walkable)
            {
                Position = position;
                GridX = gridX;
                GridY = gridY;
                Walkable = walkable;
            }
        }
        
        private Node[,] grid;
        private int gridSizeX, gridSizeY;
        private float nodeSize;
        private Vector3 gridWorldPosition;
        private LayerMask unwalkableMask;
        
        public AStarPathfinder(Vector3 worldPosition, Vector2 gridWorldSize, float nodeSize, LayerMask unwalkableMask)
        {
            this.gridWorldPosition = worldPosition;
            this.nodeSize = nodeSize;
            this.unwalkableMask = unwalkableMask;
            
            gridSizeX = Mathf.RoundToInt(gridWorldSize.x / nodeSize);
            gridSizeY = Mathf.RoundToInt(gridWorldSize.y / nodeSize);
            
            CreateGrid();
        }
        
        private void CreateGrid()
        {
            grid = new Node[gridSizeX, gridSizeY];
            Vector3 worldBottomLeft = gridWorldPosition - Vector3.right * (gridSizeX * nodeSize) / 2 
                                                         - Vector3.forward * (gridSizeY * nodeSize) / 2;
            
            for (int x = 0; x < gridSizeX; x++)
            {
                for (int y = 0; y < gridSizeY; y++)
                {
                    Vector3 worldPoint = worldBottomLeft + Vector3.right * (x * nodeSize + nodeSize / 2) 
                                                          + Vector3.forward * (y * nodeSize + nodeSize / 2);
                    
                    bool walkable = !Physics.CheckSphere(worldPoint, nodeSize / 2, unwalkableMask);
                    grid[x, y] = new Node(worldPoint, x, y, walkable);
                }
            }
        }
        
        /// <summary>
        /// Find path from start to target
        /// </summary>
        public List<Vector3> FindPath(Vector3 startPos, Vector3 targetPos)
        {
            Node startNode = NodeFromWorldPoint(startPos);
            Node targetNode = NodeFromWorldPoint(targetPos);
            
            if (startNode == null || targetNode == null || !targetNode.Walkable)
                return null;
            
            List<Node> openSet = new List<Node>();
            HashSet<Node> closedSet = new HashSet<Node>();
            openSet.Add(startNode);
            
            while (openSet.Count > 0)
            {
                Node currentNode = openSet[0];
                for (int i = 1; i < openSet.Count; i++)
                {
                    if (openSet[i].FCost < currentNode.FCost || 
                        (openSet[i].FCost == currentNode.FCost && openSet[i].HCost < currentNode.HCost))
                    {
                        currentNode = openSet[i];
                    }
                }
                
                openSet.Remove(currentNode);
                closedSet.Add(currentNode);
                
                if (currentNode == targetNode)
                {
                    return RetracePath(startNode, targetNode);
                }
                
                foreach (Node neighbor in GetNeighbors(currentNode))
                {
                    if (!neighbor.Walkable || closedSet.Contains(neighbor))
                        continue;
                    
                    float newMovementCostToNeighbor = currentNode.GCost + GetDistance(currentNode, neighbor);
                    if (newMovementCostToNeighbor < neighbor.GCost || !openSet.Contains(neighbor))
                    {
                        neighbor.GCost = newMovementCostToNeighbor;
                        neighbor.HCost = GetDistance(neighbor, targetNode);
                        neighbor.Parent = currentNode;
                        
                        if (!openSet.Contains(neighbor))
                            openSet.Add(neighbor);
                    }
                }
            }
            
            return null;
        }
        
        private List<Vector3> RetracePath(Node startNode, Node endNode)
        {
            List<Node> path = new List<Node>();
            Node currentNode = endNode;
            
            while (currentNode != startNode)
            {
                path.Add(currentNode);
                currentNode = currentNode.Parent;
            }
            
            path.Reverse();
            return path.Select(n => n.Position).ToList();
        }
        
        private List<Node> GetNeighbors(Node node)
        {
            List<Node> neighbors = new List<Node>();
            
            for (int x = -1; x <= 1; x++)
            {
                for (int y = -1; y <= 1; y++)
                {
                    if (x == 0 && y == 0)
                        continue;
                    
                    int checkX = node.GridX + x;
                    int checkY = node.GridY + y;
                    
                    if (checkX >= 0 && checkX < gridSizeX && checkY >= 0 && checkY < gridSizeY)
                    {
                        neighbors.Add(grid[checkX, checkY]);
                    }
                }
            }
            
            return neighbors;
        }
        
        private float GetDistance(Node nodeA, Node nodeB)
        {
            int dstX = Mathf.Abs(nodeA.GridX - nodeB.GridX);
            int dstY = Mathf.Abs(nodeA.GridY - nodeB.GridY);
            
            if (dstX > dstY)
                return 14 * dstY + 10 * (dstX - dstY);
            return 14 * dstX + 10 * (dstY - dstX);
        }
        
        private Node NodeFromWorldPoint(Vector3 worldPosition)
        {
            float percentX = (worldPosition.x - gridWorldPosition.x + (gridSizeX * nodeSize) / 2) / (gridSizeX * nodeSize);
            float percentY = (worldPosition.z - gridWorldPosition.z + (gridSizeY * nodeSize) / 2) / (gridSizeY * nodeSize);
            percentX = Mathf.Clamp01(percentX);
            percentY = Mathf.Clamp01(percentY);
            
            int x = Mathf.RoundToInt((gridSizeX - 1) * percentX);
            int y = Mathf.RoundToInt((gridSizeY - 1) * percentY);
            
            if (x >= 0 && x < gridSizeX && y >= 0 && y < gridSizeY)
                return grid[x, y];
            
            return null;
        }
        
        /// <summary>
        /// Smooth the path
        /// </summary>
        public List<Vector3> SmoothPath(List<Vector3> path)
        {
            if (path == null || path.Count <= 2)
                return path;
            
            List<Vector3> smoothedPath = new List<Vector3> { path[0] };
            int currentIndex = 0;
            
            while (currentIndex < path.Count - 1)
            {
                for (int i = path.Count - 1; i > currentIndex; i--)
                {
                    if (HasLineOfSight(path[currentIndex], path[i]))
                    {
                        smoothedPath.Add(path[i]);
                        currentIndex = i;
                        break;
                    }
                }
                
                if (currentIndex == smoothedPath.Count - 1)
                    currentIndex++;
            }
            
            return smoothedPath;
        }
        
        private bool HasLineOfSight(Vector3 from, Vector3 to)
        {
            Vector3 direction = to - from;
            float distance = direction.magnitude;
            
            return !Physics.Raycast(from, direction.normalized, distance, unwalkableMask);
        }
        
        /// <summary>
        /// Update grid dynamically
        /// </summary>
        public void UpdateGrid()
        {
            CreateGrid();
        }
    }
}