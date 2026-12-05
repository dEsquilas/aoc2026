def read_input(filename):
    lines = [line.strip() for line in open(filename, "r")]
    items = [item.strip("[]") for line in lines for item in line.split()]

    return items


def op_number(value, n):
    return str(int(value + str(n)))


def op_mul(value, n):
    return str(int(value or "0") * n)


def op_div(value, n):
    return str(int(value or "0") // n)


def op_replace(value, a, b):
    return value.replace(a, b)


def op_oct(value):
    return format(int(value or "0"), "o")


def op_bksp(value):
    return value[:-1] or "0"


def parse(item):
    if item == "oct":
        return op_oct, ()
    if item == "bksp":
        return op_bksp, ()
    if item.startswith("*"):
        return op_mul, (int(item[1:]),)
    if item.startswith("/"):
        return op_div, (int(item[1:]),)
    if "->" in item:
        a, b = item.split("->")
        return op_replace, (a, b)
    if item.isdigit():
        return op_number, (int(item),)
    raise ValueError(f"operación desconocida: {item}")


def apply(value, ops):
    for func, args in ops:
        value = func(value, *args)
    return value


def build_tree(value, buttons, depth):
    if depth == 0:
        return []
    nodes = []
    for label, (func, args) in buttons:
        result = func(value, *args)
        nodes.append((label, result, build_tree(result, buttons, depth - 1)))
    return nodes


def leaves(nodes):
    results = []
    for _, result, children in nodes:
        results += leaves(children) if children else [result]
    return results


def solutions(tree):
    return {"0"} | set(leaves(tree))


def reachable(buttons, max_digits=4):
    seen = {"0"}
    pending = ["0"]
    while pending:
        value = pending.pop()
        for _, (func, args) in buttons:
            result = func(value, *args)
            if len(result) > max_digits or result in seen:
                continue
            seen.add(result)
            pending.append(result)
    return seen


def day_5(filename):
    buttons = [(item, parse(item)) for item in read_input(filename)]
    tree = build_tree("0", buttons, 3)
    p1 = sum(int(s) for s in solutions(tree))
    p2 = sum(int(s) for s in reachable(buttons))

    return p1, p2


def test_day_5():
     assert day_5("test.txt") == (4268, 35332647)

test_day_5()

p1, p2 = day_5("input.txt")

print("Part 1: ", p1)
print("Part 2: ", p2)
