TREE = "#"

def read_input(filename):
    lines = [line.strip() for line in open(filename, "r")]

    grids = []
    grid = []

    for line in lines:
        if line:
            grid.append(line)
        elif grid:
            grids.append(grid)
            grid = []

    if grid:
        grids.append(grid)

    return grids

def count_squares(grid):
    total = 0

    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell != TREE:
                continue

            for d in range(1, min(len(row) - x, len(grid) - y)):
                if row[x + d] == grid[y + d][x] == grid[y + d][x + d] == TREE:
                    total += 1

    return total

def count_rotated_squares(grid):
    trees = {
        (x, y)
        for y, row in enumerate(grid)
        for x, cell in enumerate(row)
        if cell == TREE
    }

    squares = set()

    for (x1, y1) in trees:
        for (x2, y2) in trees:
            if (x1, y1) == (x2, y2):
                continue

            dx, dy = x2 - x1, y2 - y1

            corner_3 = (x1 - dy, y1 + dx)
            corner_4 = (x2 - dy, y2 + dx)

            if corner_3 in trees and corner_4 in trees:
                squares.add(frozenset([(x1, y1), (x2, y2), corner_3, corner_4]))

    return len(squares)

def day_3_p1(filename):

    grids = read_input(filename)

    totals = [count_squares(grid) for grid in grids]

    return totals[0] if len(totals) == 1 else tuple(totals)


def day_3_p2(filename):

    grids = read_input(filename)

    totals = [count_rotated_squares(grid) for grid in grids]

    return totals[0] if len(totals) == 1 else tuple(totals)


def test_day_3_p1():
     assert day_3_p1("testp1.txt") == (1, 1, 1, 1, 2, 2, 2, 2, 5, 30)

def test_day_3_p2():
     assert day_3_p2("testp2.txt") == (1, 1, 1, 1, 6, 6, 5, 196)

test_day_3_p1()
test_day_3_p2()

p1 = day_3_p1("input.txt")
p2 = day_3_p2("input.txt")

print("Part 1: ", p1)
print("Part 2: ", p2)
