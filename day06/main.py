from collections import deque
from itertools import combinations


def read_input(filename):
    lines = [line.strip() for line in open(filename, "r")]
    nodes = {}

    for line in lines:
        node_id, right = line.split("-")
        for target in right.split(","):
            nodes.setdefault(node_id, []).append(target)
            nodes.setdefault(target, []).append(node_id)

    return nodes

def shortest_path(nodes, start, end):
    queue = deque([[start]])
    visited = {start}

    while queue:
        path = queue.popleft()
        current = path[-1]
        if current == end:
            return path
        for neighbor in nodes[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(path + [neighbor])

    return None

def distances_from(nodes, start):
    distances = {start: 0}
    queue = deque([start])

    while queue:
        current = queue.popleft()
        for neighbor in nodes[current]:
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                queue.append(neighbor)

    return distances

def local_coordinates(nodes, corners):
    origin = corners[0]
    origin_distances = distances_from(nodes, origin)
    side_corners = sorted(corners[1:], key=lambda corner: origin_distances[corner])[:2]
    x_corner = side_corners[0]
    width = origin_distances[x_corner]
    x_distances = distances_from(nodes, x_corner)

    coordinates = {}
    for key in nodes:
        x = (origin_distances[key] - x_distances[key] + width) // 2
        y = origin_distances[key] - x
        coordinates[key] = (x, y)

    return coordinates

def orient(coordinates, anchors):
    p1, p2, p3 = (coordinates[key] for key in ("1", "2", "3"))
    t1, t2, t3 = (anchors[key] for key in ("1", "2", "3"))
    u = (p2[0] - p1[0], p2[1] - p1[1])
    v = (p3[0] - p1[0], p3[1] - p1[1])
    tu = (t2[0] - t1[0], t2[1] - t1[1])
    tv = (t3[0] - t1[0], t3[1] - t1[1])

    det = u[0] * v[1] - v[0] * u[1]
    x_axis = ((tu[0] * v[1] - tv[0] * u[1]) // det, (tu[1] * v[1] - tv[1] * u[1]) // det)
    y_axis = ((tv[0] * u[0] - tu[0] * v[0]) // det, (tv[1] * u[0] - tu[1] * v[0]) // det)

    oriented = {}
    for key, (x, y) in coordinates.items():
        dx, dy = x - p1[0], y - p1[1]
        oriented[key] = (t1[0] + dx * x_axis[0] + dy * y_axis[0], t1[1] + dx * x_axis[1] + dy * y_axis[1])

    return oriented

def day_06(filename, anchors, target):
    nodes = read_input(filename)

    corners = [key for key, node in nodes.items() if len(node) == 2]

    paths = []
    for start, end in combinations(corners, 2):
        paths.append(shortest_path(nodes, start, end))

    sides = sorted(paths, key=len)[:4]
    midpoints = []
    for path in sides:
        half = (len(path) - 1) // 2
        midpoints.append((path[half], half))

    midpoint_distances = [(distances_from(nodes, midpoint), half) for midpoint, half in midpoints]
    common = [key for key in nodes if all(distances.get(key) == half for distances, half in midpoint_distances)]

    coordinates = local_coordinates(nodes, corners)
    oriented = orient(coordinates, anchors)

    return int(common[0]), oriented[target]


def test_day_06():
     assert day_06("test.txt", {"1": (11, 20), "2": (10, 22), "3": (12, 20)}, "7") == (6, (12, 22))

test_day_06()

p1, p2 = day_06("input.txt", {"1": (47, 30), "2": (29, 59), "3": (56, 35)}, "2026")

print("Part 1: ", p1)
print("Part 2: ", p2)
