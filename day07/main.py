from fractions import Fraction
import math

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

# Each rule as a linear equation over points: sum(coef * point) = const
# "N is +dx,+dy from R" -> N - R = d        "M is between A and B" -> 2M - A - B = 0 (midpoint taken as exact)
def equations(between, froms):
    eqs = []
    for name, dx, dy, ref in froms:
        eqs.append((f"{name} is {dx:+},{dy:+} from {ref}", {name: 1, ref: -1}, (dx, dy)))
    for name, a, b in between:
        coefs = {name: 2}
        coefs[a] = coefs.get(a, 0) - 1
        coefs[b] = coefs.get(b, 0) - 1
        eqs.append((f"{name} is between {a} and {b}", coefs, (0, 0)))
    return eqs

# All rules still holding unknowns form a system of equations. Rules sharing unknowns (directly or through
# other rules) are grouped, and each group is solved by Gauss-Jordan elimination with exact fractions.
# An unknown is solved when its reduced row depends on nothing else.
def solve_systems(eqs, fixed):
    # rows: {unknown: coef}, right side x, right side y (known points moved to the right)
    rows = []
    for text, coefs, const in eqs:
        row = {}
        rx, ry = Fraction(const[0]), Fraction(const[1])
        for p, c in coefs.items():
            if c == 0:
                continue
            if p in fixed:
                rx -= c * fixed[p][0]
                ry -= c * fixed[p][1]
            else:
                row[p] = Fraction(c)
        if row:
            rows.append((row, rx, ry))

    # group rows sharing unknowns (union-find)
    parent = {}

    def find(p):
        while parent.setdefault(p, p) != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p

    for row, _, _ in rows:
        first, *rest = row
        for p in rest:
            parent[find(p)] = find(first)
        find(first)

    groups = {}
    for r in rows:
        groups.setdefault(find(next(iter(r[0]))), []).append(r)

    solved = 0
    for group in groups.values():
        # pivot unknown -> [row, rx, ry], meaning pivot + sum(coef * unknown) = (rx, ry)
        pivots = {}
        for row, rx, ry in group:
            row = dict(row)
            # substitute the pivots found so far
            for v in [v for v in row if v in pivots]:
                c = row.pop(v)
                prow, px, py = pivots[v]
                for w, cw in prow.items():
                    row[w] = row.get(w, 0) - c * cw
                    if row[w] == 0:
                        del row[w]
                rx -= c * px
                ry -= c * py
            # the rule adds nothing new
            if not row:
                continue
            # this row's first unknown becomes a new pivot
            v = next(iter(row))
            c = row.pop(v)
            row = {w: cw / c for w, cw in row.items()}
            rx /= c
            ry /= c
            # remove the new pivot from the previous pivot rows
            for entry in pivots.values():
                prow = entry[0]
                if v in prow:
                    k = prow.pop(v)
                    for w, cw in row.items():
                        prow[w] = prow.get(w, 0) - k * cw
                        if prow[w] == 0:
                            del prow[w]
                    entry[1] -= k * rx
                    entry[2] -= k * ry
            pivots[v] = [row, rx, ry]

        for v, (prow, px, py) in pivots.items():
            if not prow:
                fixed[v] = (math.floor(px), math.floor(py))
                solved += 1
    return solved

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

    # Part 2: passes over every line, completing any point (left or right side) that can be built from the known ones,
    # until X is found. When a pass adds nothing, the rules are solved as systems of equations.
    eqs = equations(between, froms)

    while "X" not in fixed:
        before = len(fixed)

        for name, dx, dy, ref in froms:
            if name not in fixed and ref in fixed:
                x, y = fixed[ref]
                fixed[name] = (x + dx, y + dy)
            elif ref not in fixed and name in fixed:
                x, y = fixed[name]
                fixed[ref] = (x - dx, y - dy)

        for name, a, b in between:
            if name not in fixed and a in fixed and b in fixed:
                ax, ay = fixed[a]
                bx, by = fixed[b]
                fixed[name] = ((ax + bx) // 2, (ay + by) // 2)
            elif name in fixed:
                mx, my = fixed[name]
                if a not in fixed and b in fixed:
                    bx, by = fixed[b]
                    fixed[a] = (2 * mx - bx, 2 * my - by)
                elif b not in fixed and a in fixed:
                    ax, ay = fixed[a]
                    fixed[b] = (2 * mx - ax, 2 * my - ay)

        # no single-unknown rule left: solve the rules as systems of equations
        if len(fixed) == before and solve_systems(eqs, fixed):
            continue

        # nothing else can be built: no X
        if len(fixed) == before:
            break

    return fixed["SHOVEL"], fixed.get("X", 0)


def test_day_07():
     assert day_07("test.txt") == ((10185, 13797), 0)

test_day_07()

p1, p2 = day_07("input.txt")

print("Part 1: ", p1)
print("Part 2: ", p2)
