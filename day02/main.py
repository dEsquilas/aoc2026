SEQUENCE = "roygbv"

DISTANCES = {
    (origin, target): (j - i) % len(SEQUENCE) or len(SEQUENCE)
    for i, origin in enumerate(SEQUENCE)
    for j, target in enumerate(SEQUENCE)
}

def read_input(filename):
    lines = [line.strip() for line in open(filename, "r") if line.strip()]

    return lines

def day_2_p1(filename):

    lines = read_input(filename)

    totals = []

    for line in lines:
        distances = [DISTANCES[(a, b)] for a, b in zip(SEQUENCE[0] + line, line)]
        totals.append(sum(distances))

    return totals[0] if len(totals) == 1 else tuple(totals)


def day_2_p2(filename):

    lines = read_input(filename)

    totals = []

    for line in lines:
        pending = list(line)
        current = SEQUENCE[0]
        total = 0

        while pending:
            target = max(pending, key=lambda letter: DISTANCES[(current, letter)])
            total += DISTANCES[(current, target)]
            pending.remove(target)
            current = target

        totals.append(total)

    return totals[0] if len(totals) == 1 else tuple(totals)


def test_day_2_p1():
     assert day_2_p1("testp1.txt") == (16, 11, 30, 35)

def test_day_2_p2():
     assert day_2_p2("testp2.txt") == (32, 33, 55, 103)

test_day_2_p1()
test_day_2_p2()

p1 = day_2_p1("input.txt")
p2 = day_2_p2("input.txt")

print("Part 1: ", p1)
print("Part 2: ", p2)
