"""Replay local inequalities that forbid deletion of any nonempty subset.

Bit i in the input word is one for a zero key. A contact moves that token
to the lower endpoint if possible. Every row uses the same weight on both
ends of each intervening wire segment, so the changes telescope.
"""
from pathlib import Path
import gzip
import json
import sys


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def local(a, b, c, d):
    selected = [c * (u | v) + d * (u & v) - a * u - b * v
                for u in range(2) for v in range(2)]
    skipped = [(c - a) * u + (d - b) * v for u in range(2) for v in range(2)]
    return selected, max(selected), max(skipped)


PAYOFF = {(a, b, c, d): local(a, b, c, d)
          for a in range(2) for b in range(2)
          for c in range(2) for d in range(2)}


def verify_weights(n, gates, path, strict=True, *, allow=None, domain=None):
    count = len(gates)
    required = set()
    rows = 0
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt') as f:
        for line in f:
            rows += 1
            start, packed, *claimed = line.split()
            x = int(start)
            require(0 <= x < 1 << n, 'input width')
            if domain:
                require(domain(x), 'input outside domain')
            require(len(packed) == n + 2 * count and set(packed) <= {'0','1'},
                    'weight vector')
            potential = list(map(int, packed))
            w = potential[:n]
            raw = [(x >> k) & 1 for k in range(n)]
            values = raw.copy()
            forced = set()
            for i, (a, b) in enumerate(gates):
                require(0 <= a < b < n, 'invalid comparison')
                low, high = potential[n + 2*i:n + 2*i + 2]
                score, on, off = PAYOFF[w[a], w[b], low, high]
                left, right = values[a], values[b]
                actual = score[2*left + right]
                require(actual == on, f'row {rows}, comparator {i}, selected')
                if i not in required:
                    require(actual >= off, f'row {rows}, comparator {i}, omitted')
                    if actual > off:
                        forced.add(i)
                values[a], values[b] = left | right, left & right
                w[a], w[b] = low, high
            require(values == sorted(raw, reverse=True), 'unsorted reference row')
            require(forced and forced == set(map(int, claimed)), 'strict gains')
            required.update(forced)
    if allow is not None:
        require(required == set(range(count)) - set(allow), 'unexpected unforced contact')
    if strict:
        require(required == set(range(count)), f'only {len(required)} of {count} required')
    return len(required), rows


if __name__ == '__main__':
    net = json.loads(Path(sys.argv[1]).read_text())
    print(verify_weights(net['N'],net['nw'],Path(sys.argv[2])))
