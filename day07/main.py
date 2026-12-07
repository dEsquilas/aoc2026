import sys

# locate nests once per extra point it needs, deeper than the default 1000
sys.setrecursionlimit(10000)


# Split lines into fixed coords ("is at"), betweens ("is between X and Y") and froms ("is +dx,+dy from X")
def read_input(filename):
    lines = [line.strip() for line in open(filename, "r")]
    fixed = {}
    between = []
    froms = []

    for line in lines:
        if " is at " in line:
            name, coords = line.split(" is at ")
            x, y = coords.split(",")
            fixed[name] = (int(x), int(y))
        elif " is between " in line:
            name, right = line.split(" is between ")
            a, b = right.split(" and ")
            between.append((name, a, b))
        elif " from " in line:
            name, right = line.split(" is ")
            offset, ref = right.split(" from ")
            dx, dy = offset.split(",")
            froms.append((name, int(dx), int(dy), ref))

    return fixed, between, froms

# Backtracking: try every definition of current and every item that references it, yielding each path to a known point, one by one.
# Each step is (current, text, nxt, extra, compute): current = compute(coords of nxt, coords of extra)
def walk_back(current, fixed, between, froms, seen, blocked=frozenset()):
    if current in fixed:
        yield []
        return

    options = []
    for name, dx, dy, ref in froms:
        if name == current:
            options.append((current, f"{current} is {dx:+},{dy:+} from {ref}", ref, None,
                            lambda n, e, dx=dx, dy=dy: (n[0] + dx, n[1] + dy)))
    for name, a, b in between:
        if name == current:
            for nxt, extra in ((a, b), (b, a)):
                options.append((current, f"{current} is between {a} and {b}", nxt, extra,
                                lambda n, e: ((n[0] + e[0]) // 2, (n[1] + e[1]) // 2)))
    for name, dx, dy, ref in froms:
        if ref == current:
            options.append((current, f"{current} is {-dx:+},{-dy:+} from {name}", name, None,
                            lambda n, e, dx=dx, dy=dy: (n[0] - dx, n[1] - dy)))
    for name, a, b in between:
        if current in (a, b):
            other = b if current == a else a
            options.append((current, f"{current} is {other} mirrored across {name}", name, other,
                            lambda n, e: (2 * n[0] - e[0], 2 * n[1] - e[1])))

    for step in options:
        nxt, extra = step[2], step[3]
        if nxt in seen or extra in blocked:
            continue
        seen.add(nxt)
        for path in walk_back(nxt, fixed, between, froms, seen, blocked):
            yield [step] + path
        # nxt is free again for the other paths
        seen.discard(nxt)

# Find a path from point to a known one, then rebuild it backwards; any extra point a step needs is located the same way.
# blocked holds the points being located higher up, so a nested search never goes through them.
# If an extra point can't be located, go back and try the next path
def locate(point, fixed, between, froms, blocked):
    if point in fixed:
        return fixed[point]
    if point in blocked:
        return None

    blocked = blocked | {point}
    for path in walk_back(point, fixed, between, froms, set(blocked), blocked):
        for _, text, _, _, _ in path:
            print(text)
        end = path[-1][2]
        print(f"{end} is at {fixed[end]}")

        rebuilt = True
        for current, _, nxt, extra, compute in reversed(path):
            e = None
            if extra is not None:
                e = locate(extra, fixed, between, froms, blocked)
                if e is None:
                    print(f"{extra} can't be located, trying another path for {point}")
                    rebuilt = False
                    break
            fixed[current] = compute(fixed[nxt], e)

        if rebuilt:
            return fixed[point]

    print(f"No known point found going back from {point}")
    return None

def day_07(filename):
    fixed, between, froms = read_input(filename)
    # Resolve froms and betweens until an iteration adds nothing new
    iteration = 0
    while True:
        iteration += 1
        before = len(fixed)

        for name, dx, dy, ref in froms:
            if name not in fixed and ref in fixed:
                x, y = fixed[ref]
                fixed[name] = (x + dx, y + dy)

        for name, a, b in between:
            if name not in fixed and a in fixed and b in fixed:
                ax, ay = fixed[a]
                bx, by = fixed[b]
                fixed[name] = ((ax + bx) // 2, (ay + by) // 2)

        if len(fixed) == before:
            break

    x = locate("X", fixed, between, froms, set())

    return fixed["SHOVEL"], x if x is not None else 0


def test_day_07():
     assert day_07("test.txt") == ((10185, 13797), 0)

test_day_07()

p1, p2 = day_07("input.txt")

print("Part 1: ", p1)
print("Part 2: ", p2)
