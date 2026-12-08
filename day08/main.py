import math


def read_input(filename):
    lines = [line.strip() for line in open(filename, "r") if line.strip()]
    values = [line.split(":", 1)[1].strip() for line in lines]

    seed = values[0]
    offset = int(values[1])
    length = int(values[2])

    return seed, offset, length

def find_step(seed_length, position):
    # Smallest step N whose appended chunk contains position:
    # seed_length + N(N+1)/2 >= position
    k = position - seed_length
    n = (math.isqrt(8 * k + 1) - 1) // 2
    while n * (n + 1) // 2 < k:
        n += 1
    while n > 1 and (n - 1) * n // 2 >= k:
        n -= 1
    return n


def trace_back(seed_length, position):
    # Walk back until the position falls inside the fixed seed
    while position > seed_length:
        n = find_step(seed_length, position)
        chunk_start = seed_length + (n - 1) * n // 2  # length before step n
        j = position - chunk_start                    # 1..n inside the reversed chunk
        position = 2 * n - j                          # source position (1-indexed)
    return position


def get_password_backwards(seed, offset, length):
    password = ""
    for position in range(offset, offset + length):
        password += seed[trace_back(len(seed), position) - 1]
    return password


def day_08(filename):
    seed, offset, length = read_input(filename)

    p1 = get_password_backwards(seed, offset, length)
    p2 = get_password_backwards(seed, offset + 100000000000000, length)

    return p1, p2


def test_day_08():
     assert day_08("test.txt") == ("dceacbed", "edebcaac")

test_day_08()

p1, p2 = day_08("input.txt")

print("Part 1: ", p1)
print("Part 2: ", p2)
