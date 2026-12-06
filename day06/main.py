from collections import deque
from itertools import combinations


# Build an undirected adjacency list: "id-a,b,c" links id with a, b and c in both directions
def read_input(filename):
    lines = [line.strip() for line in open(filename, "r")]
    nodes = {}

    for line in lines:
        node_id, right = line.split("-")
        for target in right.split(","):
            nodes.setdefault(node_id, []).append(target)
            nodes.setdefault(target, []).append(node_id)

    return nodes

# BFS from start: distance (number of wires) to every node and the node each one was reached from
def bfs(nodes, start):
    distances = {start: 0}
    parents = {start: None}
    queue = deque([start])

    while queue:
        current = queue.popleft()
        for neighbor in nodes[current]:
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                parents[neighbor] = current
                queue.append(neighbor)

    return distances, parents

# Place the grid with one corner at (0,0) and a neighbouring corner at (width,0)
def local_coordinates(nodes, corners):
    # The two closest corners share a side with the origin; the farthest one is the diagonal
    origin = corners[0]
    origin_distances, _ = bfs(nodes, origin)
    side_corners = sorted(corners[1:], key=lambda corner: origin_distances[corner])[:2]
    x_corner = side_corners[0]
    width = origin_distances[x_corner]
    x_distances, _ = bfs(nodes, x_corner)

    # In a grid, d(origin) = x + y and d(x_corner) = (width - x) + y, so solve for x and y
    coordinates = {}
    for key in nodes:
        x = (origin_distances[key] - x_distances[key] + width) // 2
        y = origin_distances[key] - x
        coordinates[key] = (x, y)

    return coordinates

# Rotate/flip and translate the local grid so lights 1, 2 and 3 land on their anchor coordinates
def orient(coordinates, anchors):
    # Vectors from light 1 to lights 2 and 3, before (local) and after (anchors)
    p1, p2, p3 = (coordinates[key] for key in ("1", "2", "3"))
    t1, t2, t3 = (anchors[key] for key in ("1", "2", "3"))
    u = (p2[0] - p1[0], p2[1] - p1[1])
    v = (p3[0] - p1[0], p3[1] - p1[1])
    tu = (t2[0] - t1[0], t2[1] - t1[1])
    tv = (t3[0] - t1[0], t3[1] - t1[1])

    # Solve the 2x2 linear map that sends (u, v) to (tu, tv): its columns are the new images of (1,0) and (0,1)
    det = u[0] * v[1] - v[0] * u[1]
    x_axis = ((tu[0] * v[1] - tv[0] * u[1]) // det, (tu[1] * v[1] - tv[1] * u[1]) // det)
    y_axis = ((tv[0] * u[0] - tu[0] * v[0]) // det, (tv[1] * u[0] - tu[1] * v[0]) // det)

    # Apply the new axes to each node's offset from light 1, then translate to light 1's anchor
    oriented = {}
    for key, (x, y) in coordinates.items():
        dx, dy = x - p1[0], y - p1[1]
        oriented[key] = (t1[0] + dx * x_axis[0] + dy * y_axis[0], t1[1] + dx * x_axis[1] + dy * y_axis[1])

    return oriented

def day_06(filename, anchors, target):
    nodes = read_input(filename)

    # Corners are the only lights with exactly two wires
    corners = [key for key, node in nodes.items() if len(node) == 2]

    # Shortest path between every pair of corners
    paths = []
    for start, end in combinations(corners, 2):
        _, parents = bfs(nodes, start)
        path = [end]
        while path[-1] != start:
            path.append(parents[path[-1]])
        path.reverse()
        paths.append(path)

    # The four shortest paths are the sides of the square (the other two are diagonals); keep each side's midpoint
    sides = sorted(paths, key=len)[:4]
    midpoints = []
    for path in sides:
        half = (len(path) - 1) // 2
        midpoints.append((path[half], half))

    # Part 1: the center is the node at half a side's distance from all four midpoints
    midpoint_distances = [(bfs(nodes, midpoint)[0], half) for midpoint, half in midpoints]
    common = [key for key in nodes if all(distances.get(key) == half for distances, half in midpoint_distances)]

    # Part 2: lay out the grid locally, orient it with the anchors and read the target's position
    coordinates = local_coordinates(nodes, corners)
    oriented = orient(coordinates, anchors)

    return int(common[0]), oriented[target]


def test_day_06():
     assert day_06("test.txt", {"1": (11, 20), "2": (10, 22), "3": (12, 20)}, "7") == (6, (12, 22))

test_day_06()

p1, p2 = day_06("input.txt", {"1": (47, 30), "2": (29, 59), "3": (56, 35)}, "2026")

print("Part 1: ", p1)
print("Part 2: ", p2)
