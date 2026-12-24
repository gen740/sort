"""Verify the published JSON directly, without relying on reproduce.py."""
import argparse
import json
from pathlib import Path

SIZES = {28: 1025, 26: 1029}


def network_file(depth):
    return Path(__file__).with_name(f"Sort_100_{SIZES[depth]}_{depth}.json")


FILE = network_file(28)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_network(depth=28):
    data = json.loads(network_file(depth).read_text())
    gates = data["nw"]
    require(data["N"] == 100 and len(gates) == data["L"] == SIZES[depth], "size")
    ready = [0] * 100
    for a, b in gates:
        require(type(a) is int and type(b) is int and 0 <= a < b < 100, "wire")
        ready[a] = ready[b] = 1 + max(ready[a], ready[b])
    require(max(ready) == data["D"] == depth, "depth")
    return gates


def check_product(groups, gates):
    """Each bit of a Python integer represents one tuple of sorted binary words."""
    n = sum(map(len, groups))
    require(sorted(i for g in groups for i in g) == list(range(n)), "partition")
    count = 1
    for g in groups:
        count *= len(g) + 1
    mask = (1 << count) - 1
    planes = [0] * n
    stride = 1
    for g in groups:
        period = stride * (len(g) + 1)
        for k, wire in enumerate(g):
            # Wire k holds a one exactly when the zero count is at most k.
            pattern = (1 << (stride * (k + 1))) - 1
            width = period
            while width < count:
                pattern |= pattern << width
                width *= 2
            planes[wire] = pattern & mask
        stride = period

    for a, b in gates:
        x, y = planes[a], planes[b]
        planes[a], planes[b] = x & y, x | y
    for k in range(n - 1):
        require(not (planes[k] & ~planes[k + 1]), f"inversion at {k}")
    return count


def column_blocks(gates):
    size = {1025: 130, 1029: 131}[len(gates)]
    for start in range(0, 4 * size, size):
        yield gates[start:start + size]


def verify_sort(gates):
    columns = []
    for block in column_blocks(gates):
        wires = sorted({w for pair in block for w in pair})
        require(len(wires) == 25, "column width")
        columns.append(wires)
        local = [(wires.index(a), wires.index(b)) for a, b in block]
        pairs = local[:12]
        free = set(range(25)) - {w for pair in pairs for w in pair}
        require(len(free) == 1, "first 12 pairs must be disjoint")
        states = check_product(pairs + [sorted(free)], local[12:])
        require(states == 2 * 3**12, "column coverage")

    # check_product also verifies that the four columns are disjoint.
    states = check_product(columns, gates[-505:])
    require(states == 26**4, "suffix coverage")
    print(f"PASS  100 inputs, {len(gates)} comparators. Suffix cases: {states}")


def run(bits, gates, skip=None):
    values = list(bits)
    for k, (i, j) in enumerate(gates):
        if k != skip and values[i] > values[j]:
            values[i], values[j] = values[j], values[i]
    return values


def verify_join(gates):
    # For each witness, some comparator must cross the specified cut inside
    # the active interval. The candidate sets for the 97 cuts are disjoint.
    prefix, join = gates[:-97], gates[-97:]
    columns = [sorted({i for pair in block for i in pair}) for block in column_blocks(gates)]
    covered = set()
    cases = [(b, d) for d in (2, 3) for b in range(48)] + [(47, 4)]
    for b, d in cases:
        bits = [1] * 100
        for j, column in enumerate(columns):
            zeros = 2 * min(12, max(0, b - 12 * j)) + int(j < d)
            for i in column[:zeros]:
                bits[i] = 0
        before = run(bits, prefix)
        require(run(before, join) == sorted(bits), "join construction")
        lo, hi = before.index(1), 99 - before[::-1].index(0)
        cut = lo + 2 if d == 3 and b < 47 else hi
        require(sum(before[:cut]) > sum(sorted(bits)[:cut]), "no zero deficit")
        candidates = {(i, j) for i in range(lo, cut) for j in range(cut, hi + 1)}
        require(candidates and covered.isdisjoint(candidates), "overlap")
        require(any((i, j) in candidates for i, j in join), "missing comparison")
        covered.update(candidates)
    print("PASS  Fixed-prefix join needs exactly 97 comparators.")


def verify_deletions(gates, path=FILE):
    rows = path.with_suffix(".witnesses").read_text().splitlines()
    require(len(rows) == len(gates), "witness count")
    for k, row in enumerate(rows):
        index, word = row.split()
        x = int(word, 16)
        require(int(index) == k and 0 <= x < 2**100, "witness format")
        bits = [(x >> i) & 1 for i in range(100)]
        require(run(bits, gates, k) != sorted(bits), f"bad witness {k}")
    print(f"PASS  Each of the {len(gates)} single deletions fails on its witness.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, choices=SIZES, default=28)
    args = parser.parse_args()
    sequence = read_network(args.depth)
    print(f"PASS  Depth {args.depth}.")
    verify_sort(sequence)
    verify_join(sequence)
    verify_deletions(sequence, network_file(args.depth))
