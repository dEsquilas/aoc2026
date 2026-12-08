import sys

MAX_ITERATIONS = int(sys.argv[1]) if len(sys.argv) > 1 else 100


def read_input(filename):
    lines = [line.strip() for line in open(filename, "r") if line.strip()]
    values = [line.split(":", 1)[1].strip() for line in lines]

    seed = values[0]
    offset = int(values[1])
    length = int(values[2])

    return seed, offset, length

def get_password(seed, offset, length, max_iterations):
    i = 1
    while len(seed) < offset + length and i <= max_iterations:
        chunk = seed[i - 1:i - 1 + i]
        reversed_chunk = chunk[::-1]
        seed += reversed_chunk
        print(seed)
        i += 1

    password = seed[offset - 1:offset - 1 + length]

    return password


def day_08(filename, max_iterations=MAX_ITERATIONS):
    seed, offset, length = read_input(filename)

    p1 = get_password(seed, offset, length, max_iterations)
    p2 = get_password(seed, offset + 100000000000000, length, max_iterations)

    exit()
    return p1, p2


def test_day_08():
     assert day_08("test.txt") == ("dceacbed", "edebcaac")

test_day_08()

p1, p2 = day_08("input.txt")

print("Part 1: ", p1)
print("Part 2: ", p2)
