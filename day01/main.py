def read_input(filename):
    lines = [int(line.strip()) for line in open(filename, "r") if line.strip()]

    return lines

def day_1(filename):

    values = read_input(filename)
    counts = {}

    for v in values:
        counts[v] = counts.get(v, 0) + 1

    top = sorted(counts, key=counts.get, reverse=True)[:3]

    p1 = 1
    for t in top:
        p1 *= t

    bottom = sorted(counts, key=counts.get)[:3]

    p2 = 1
    for b in bottom:
        p2 *= b

    return p1, p2


def test_day_1():
     assert day_1("test.txt") == (186276, 193050)

test_day_1()

p1, p2 = day_1("input.txt")

print("Part 1: ", p1)
print("Part 2: ", p2)
