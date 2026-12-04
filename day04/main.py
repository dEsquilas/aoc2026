import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import Event

COLORS = "roygbv"
WILDCARD = "?"
CHUNKS = 216
STOP_CHECK_EVERY = 1_000

_stop = None

def read_input(filename):
    lines = [line.strip() for line in open(filename, "r") if line.strip()]

    return lines

def decode(n, length):
    pattern = []
    for _ in range(length):
        n, d = divmod(n, len(COLORS))
        pattern.append(COLORS[d])

    return pattern

def worst_mismatch(line, pattern):
    length = len(pattern)
    worst = -1
    for i, c in enumerate(line):
        if c != WILDCARD and c != pattern[i % length]:
            j = i % length
            if j == length - 1:
                return j
            worst = max(worst, j)

    return worst

def search_range(line, length, start, end):
    idx = start
    steps = 0
    while idx < end:
        steps += 1
        if _stop is not None and steps % STOP_CHECK_EVERY == 0 and _stop.is_set():
            return False

        j = worst_mismatch(line, decode(idx, length))
        if j < 0:
            return True

        block = len(COLORS) ** j
        idx = (idx // block + 1) * block

    return False

def solve_line(line):
    for length in range(1, len(line) + 1):
        if search_range(line, length, 0, len(COLORS) ** length):
            return length

    return len(line)

def _init_worker(stop):
    global _stop
    _stop = stop

def solve_line_parallel(line):
    stop = Event()

    with ProcessPoolExecutor(os.cpu_count(), initializer=_init_worker, initargs=(stop,)) as pool:
        for length in range(1, len(line) + 1):
            total = len(COLORS) ** length

            if total < CHUNKS * 1000:
                if search_range(line, length, 0, total):
                    return length
                continue

            stop.clear()
            size = -(-total // CHUNKS)
            futures = [pool.submit(search_range, line, length, s, min(s + size, total))
                       for s in range(0, total, size)]

            found = False
            for future in as_completed(futures):
                if future.result():
                    found = True
                    stop.set()

            if found:
                return length

    return len(line)

def day_4_p1(filename):
    lines = read_input(filename)

    return sum(solve_line(line) for line in lines)

def day_4_p2(filename):
    lines = read_input(filename)

    return solve_line_parallel("".join(lines))


def test_day_4_p1():
     assert day_4_p1("testp1.txt") == 16

def test_day_4_p2():
     assert day_4_p2("testp2.txt") == 16


if __name__ == "__main__":
    test_day_4_p1()
    test_day_4_p2()

    p1 = day_4_p1("input.txt")
    p2 = day_4_p2("input.txt")

    print("Part 1: ", p1)
    print("Part 2: ", p2)
