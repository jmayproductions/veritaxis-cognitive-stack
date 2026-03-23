import heapq

class Node:
    def __init__(self, position, g_cost=0, h_cost=0):
        self.position = position
        self.g_cost = g_cost
        self.h_cost = h_cost
        self.f_cost = g_cost + h_cost
        self.parent = None

    def __lt__(self, other):
        return self.f_cost < other.f_cost

def a_star(start, end, grid):
    open_list = []
    closed_list = []

    start_node = Node(start)
    end_node = Node(end)

    heapq.heappush(open_list, start_node)

    while open_list:
        current_node = heapq.heappop(open_list)
        closed_list.append(current_node)

        if current_node.position == end_node.position:
            path = []
            while current_node:
                path.append(current_node.position)
                current_node = current_node.parent
            return path[::-1]

        for neighbor_pos in get_neighbors(current_node.position, grid):
            if neighbor_pos in [node.position for node in closed_list]:
                continue

            g_cost = current_node.g_cost + 1
            h_cost = abs(neighbor_pos[0] - end[0]) + abs(neighbor_pos[1] - end[1])
            neighbor_node = Node(neighbor_pos, g_cost, h_cost)

            if all(neighbor_node.f_cost < node.f_cost for node in open_list):
                neighbor_node.parent = current_node
                heapq.heappush(open_list, neighbor_node)

    return None  # No path found

def get_neighbors(position, grid):
    neighbors = []
    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # Up, Right, Down, Left
    for direction in directions:
        new_pos = (position[0] + direction[0], position[1] + direction[1])
        if 0 <= new_pos[0] < len(grid) and 0 <= new_pos[1] < len(grid[0]) and grid[new_pos[0]][new_pos[1]] == 0:
            neighbors.append(new_pos)
    return neighbors

# Example Grid (0 = Walkable, 1 = Obstacle)
grid = [
    [0, 0, 1, 0, 0],
    [0, 1, 1, 0, 0],
    [0, 0, 0, 1, 0],
    [1, 0, 1, 1, 0],
    [0, 0, 0, 0, 0]
]

# A* Pathfinding Test
start = (0, 0)
end = (4, 4)
path = a_star(start, end, grid)
print("Path:", path)
