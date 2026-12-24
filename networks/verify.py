"""Proof-directed expansion for the nine circuits. Uses Python's standard library only."""
import argparse
import hashlib
import json
import lzma
import sys
from array import array
from functools import cache
from itertools import chain, product
from pathlib import Path

from rup import ROOT, require, prove

PARTS = json.loads((ROOT / "parts/blocks.json").read_text())
EDITS = json.loads((ROOT / "parts/edits.json").read_text())
TARGETS = {
    100: (1025, 28), 761: (16046, 59), 1536: (39651, 69), 4096: (133111, 86),
    16384: (731727, 119), 32768: (1683911, 136), 131072: (8715143, 165),
    262144: (19616363, 192), 524288: (43850445, 214),
}
FACTS = {}


def record(name, **values):
    if name in FACTS:
        require(FACTS[name] == values, "inconsistent certificate " + name)
    else:
        FACTS[name] = values


def legal(n, stream):
    for a, b in stream:
        require(type(a) is int and type(b) is int and 0 <= a < b < n, f"invalid gate {a},{b}/{n}")
        yield a, b


def part(key, n):
    return list(legal(n, PARTS[key]))


def mirror(n, seq):
    return [(n - 1 - b, n - 1 - a) for a, b in seq]


def scatter(seq, count):
    for j in range(count):
        for a, b in seq:
            yield count * a + j, count * b + j


def pos(k, swap=False):
    def address(i, j):
        row, rem = divmod(i, k)
        bit = row % 2 + 2 * (j % 2) if swap else 2 * (row % 2) + j % 2
        return (32 * (row // 2) + 4 * (j // 2) + bit) * k + rem
    return address


def grid(m, k):
    return lambda i, j: ((i // k) * m + j) * k + i % k


# One bit per case. A set bit means that this wire carries a zero.
def apply(x, gates):
    x = x.copy()
    for a, b in gates:
        if x[b]:
            x[a], x[b] = x[a] | x[b], x[a] & x[b]
    return x


def monotone(x, label):
    for i in range(1, len(x)):
        require(not (x[i] & ~x[i - 1]), f"{label}: inversion at wire {i}")


def diagrams(rows, cols, max_area):
    def walk(prefix, cap, left):
        yield prefix
        if len(prefix) < rows:
            for j in range(1, min(cap, left) + 1):
                yield from walk(prefix + (j,), j, left - j)
    return walk((), cols, max_area)


def planes(n, samples):
    storage = {}
    count = 0
    for word in samples:
        j, bit = divmod(count, 8)
        for w in word:
            if w not in storage:
                storage[w] = bytearray()
            b = storage[w]
            if j >= len(b):
                b.extend(bytes(j + 1 - len(b)))
            b[j] |= 1 << bit
        count += 1
    result = [0] * n
    for i, bits in storage.items():
        result[i] = int.from_bytes(bits, "little")
    return result, count


def images(rows, cols, address, limit):
    def cases():
        for lengths in diagrams(rows, cols, limit):
            yield (address(i, j) for i, r in enumerate(lengths) for j in range(r))
    return planes(rows * cols, cases())


def terminal(gates, width):
    # Extract the maximal final subcircuit on the first width wires.
    rest, local, used = [], [], set()
    for a, b in reversed(gates):
        if b < width and a not in used and b not in used:
            local.append((a, b))
        else:
            rest.append((a, b))
            used.update((a, b))
    return rest[::-1], local[::-1]


def end_parts(n, seq, width):
    left, low = terminal(seq, width)
    inner, high = terminal(mirror(n, left), width)
    return mirror(n, inner), low, high


def check_ends(name, rows, cols, address, w, old, new):
    n = rows * cols
    require(2 * w <= n, "overlapping ends")
    body, a, b = end_parts(n, old, w)
    new_body, c, d = end_parts(n, new, w)
    require(body == new_body, f"{name}: changed interior")
    for i in range(rows):
        for j in range(cols):
            require(address(i, j) + address(rows-1-i, cols-1-j) == n-1, "reflection")
    samples, count = images(rows, cols, address, w-1)
    for middle, left, right in [(body, a, c), (mirror(n, body), b, d)]:
        x = apply(samples, middle)[:w]
        require(apply(x, left) == apply(x, right), f"{name}: invalid end edit")
    record(name, width=w, profiles_per_side=count, before=[len(a), len(b)], after=[len(c), len(d)])
    return new


def patch(name, rows, cols, address, seq, key, fast=False):
    n = rows * cols
    spec = PARTS["tail" + key]
    w = spec["width"]
    gate_data = PARTS["fast" + key] if fast else spec["gates"]
    changes = list(legal(w, gate_data))
    base = end_parts(n, seq, w)[0]
    return check_ends(name, rows, cols, address, w, seq, base + changes + mirror(n, changes))


def joint(h):
    # Work down the rows and keep the last row length plus four counts.
    states = {(16, 0, 0, 0, 0)}
    for i in range(h):
        next_set = set()
        for cap, a, b, c, d in states:
            counts = [a, b, c, d]
            for j in range(cap + 1):
                next_set.add((j, *counts))
                t = i % 2 + 2*(j % 2) if h == 12 else 2*(i % 2) + j % 2
                counts[t] += 1
        states = next_set
    return {state[1:] for state in states}


@cache
def base(h):
    n = h * 16
    size = n // 4
    sub = part(f"Y{h//2}", size)
    join = part(f"J{h//2}", n)
    tests, count = images(h//2, 8, lambda i, j: 8*i+j, size)
    for circuit in (sub, mirror(size, sub)):
        monotone(apply(tests, circuit), f"Y{h//2}")
    tuples = joint(h)
    cases = ((4*i+j for j, lim in enumerate(v) for i in range(lim)) for v in tuples)
    words, num = planes(n, cases)
    monotone(apply(words, join), "parity join")
    record(f"grid_{h}x16", subgrid_words=count, joint_zero_counts=num)
    if h == 12:
        return list(scatter(sub, 4)) + join
    require(h == 16, "unknown base")
    old = [(4*a+j, 4*b+j) for j in (3, 2, 1, 0)
           for a, b in (sub if j == 3 else mirror(size, sub))] + join
    return check_ends("M16", 16, 16, pos(1), 37, old, part("M16", 256))


B2 = ((2, 4), (3, 5), (1, 2), (3, 4))
B4 = ((2, 8), (3, 9), (1, 4), (3, 6), (3, 8), (2, 4), (3, 5), (3, 4))


def period(n, g, bound):
    require(g in (2, 4) and n % g == 0 and bound > 0 and not bound & (bound - 1), "period")
    while bound > 1:
        pattern = ((1, 2),) if g == 2 else (B2 if bound == 2 else B4)
        bound = max(1, bound // g)
        for a, b in pattern:
            offset = (b // g) * bound * g
            for x in range(0, n - offset, g):
                yield x + a, x + offset + b % g


def templates():
    for g, width in ((2, 2), (4, 2), (4, 4)):
        def columns():
            for v in product(range(width + 1), repeat=g):
                if list(v) == sorted(v, reverse=True):
                    yield (g*i+j for j, limit in enumerate(v) for i in range(limit))
        words, count = planes(width*g, columns())
        monotone(apply(words, list(period(width*g, g, width))), "periodic join")
        record(f"period_{g}_{width}", profiles=count)


@cache
def rect(k, fast=False):
    if k == 1:
        return base(16)
    g = 2 if k in (2, 8) else 4
    n = 256 * k
    raw = list(scatter(rect(k//g), g)) + list(period(n, g, 16))
    label = str(n)
    return patch("rect_" + label + ("_fast" if fast else ""), 16*k, 16, pos(k),
                 raw, label, fast)


@cache
def line(width):
    if width <= 128:
        seq = part(f"S{width}", width)
        steps = prove(width, seq)
        record(f"S{width}", comparators=len(seq), lrat_derivations=steps)
        return seq
    require(width in (256, 512, 1024, 2048), "unsupported axis")
    return list(axes(width//16, 16, pos(width//256))) + rect(width//256, width >= 1024)


def axes(rows, cols, address):
    for j in range(cols):
        for a, b in line(rows):
            yield address(a, j), address(b, j)
    for i in range(rows):
        for a, b in line(cols):
            yield address(i, a), address(i, b)



def test_branch(n, ray, seq, label, pivot_wire=1):
    # If the low pivot starts at one, zeros occupy only earlier rows.
    # The high branch is obtained by reflection and complementation.
    m = len(ray)
    if pivot_wire == 1:
        count = m + 1
        z = [0] * n
        all_bits = (1 << count) - 1
        for j, pin in enumerate(ray):
            z[pin] = all_bits ^ ((1 << (j+1)) - 1)
    else:
        require(pivot_wire == 2 and n == 4*m*m and ray == list(range(0, 4*m, 4)),
                "two-row check requires the four-way grid")
        # A diagram is determined by its two nonincreasing row lengths.
        def cases():
            for a in range(m+1):
                for b in range(a+1):
                    yield chain(ray[:a], (wire+1 for wire in ray[:b]))
        z, count = planes(n, cases())
        require(count == (m+1)*(m+2)//2, "two-row case count")
    lo, hi = z.copy(), z.copy()
    for a, b in seq:
        require(b != pivot_wire and a != n-1-pivot_wire, "invalid bypass")
        if lo[b]:
            lo[a], lo[b] = lo[a] | lo[b], lo[a] & lo[b]
        x, y = n-1-b, n-1-a
        if hi[y]:
            hi[x], hi[y] = hi[x] | hi[y], hi[x] & hi[y]
        yield a, b
    monotone(lo, label)
    monotone(hi, label)
    record(label, cases_per_side=count)


def pivot(label, n, ray, seq, *, pivot_wire=1):
    low, high = pivot_wire, n-1-pivot_wire
    # Index edits before an original comparator. They never change the
    # relative order of gates outside the two bypass tracks.
    schedule = {}
    for suffix in ("l", "h"):
        for index, pin in EDITS[label+suffix]:
            require(low < pin < high and index >= 0, "pivot port")
            pair = (low, pin) if suffix == "l" else (n-1-pin, high)
            schedule.setdefault(index, []).append(pair)

    def edit():
        removed = retained = 0
        i = -1
        for i, (a, b) in enumerate(seq):
            if i in schedule:
                yield from schedule.pop(i)
            require(b != low and a != high, "invalid original bypass")
            if a == low or b == high:
                removed += 1
            else:
                retained += 1
                yield a, b
        yield from schedule.pop(i+1, [])
        require(not schedule, "unused edit")
        inserted = len(EDITS[label+"l"]) + len(EDITS[label+"h"])
        record("edit_" + label, old=retained+removed, removed=removed, inserted=inserted)

    yield from test_branch(n, ray, edit(), "pivot_" + label, pivot_wire)


def raw_narrow(k):
    if k == 1:
        return base(12)
    n = k * 192
    g = 2 if k == 8 else 4
    original = list(scatter(raw_narrow(k//g), g)) + list(period(n, g, 16))
    current = original
    for _ in range(2):
        if k == 4:
            rest, end = terminal(current, 33)
            end.remove((1, 16))
            end.insert(0, (1, 16))
            end.remove((2, 32))
            end.insert(end.index((16, 32)), (2, 32))
            end.remove((2, 16))
            current = mirror(n, rest + end)
        else:
            require(k == 8, "bad aspect")
            end = current.copy()
            end.remove((1, 16))
            end.remove((1, 8))
            end.insert(end.index((4, 64)), (1, 64))
            current = mirror(n, end)
    address = pos(k, True)
    if k == 4:
        return check_ends("rect_768", 48, 16, address, 33, original, current)
    def fixed(s):
        return [(a,b) for a,b in s if a != 1 and b != n-2]
    require(fixed(original) == fixed(current), "unrelated edit")
    return list(test_branch(n, [address(0, j) for j in range(16)], current, "rect_1536"))


def narrow(k):
    # A lane of this layout is a 6 by 8 subdiagram. Commute a whole
    # Y6 through disjoint gates only, then optionally use its reflected form.
    original = raw_narrow(k)
    spec = PARTS[f"reflect{192*k}"]
    stride = 4*k
    groups = [[] for _ in range(stride)]
    rest, blocked = [], set()
    y6 = part("Y6", 48)
    for a, b in original:
        j = a % stride
        if j not in spec["leave"] and b % stride == j and len(groups[j]) < len(y6):
            require(j not in blocked, "noncommuting group move")
            groups[j].append((a//stride, b//stride))
        else:
            rest.append((a, b))
            blocked.update((j, b % stride))
    out = []
    for j, group in enumerate(groups):
        if j in spec["leave"]:
            continue
        require(group == y6, "different parity block")
        if j in spec["flip"]:
            group = mirror(48, group)
        out.extend((stride*a+j, stride*b+j) for a,b in group)
    require(len(out) + len(rest) == len(original), "lost a gate")
    record(f"reflected_{k}", changed=spec["flip"], unchanged_in_place=spec["leave"])
    return out + rest


def short_column():
    address = pos(4, True)
    excluded = {address(i, 15) for i in range(41, 48)}
    names = iter(range(761))
    labels = [761 if i in excluded else next(names) for i in range(768)]
    rows = [[address(i, j) for j in range(16) if address(i, j) not in excluded]
            for i in range(48)]
    columns = [[row[j] for row in rows if j < len(row)] for j in range(16)]
    for wires in columns + rows:
        for a, b in line(len(wires)):
            yield labels[wires[a]], labels[wires[b]]
    skipped = 0
    for a, b in narrow(4):
        if labels[a] > labels[b]:
            labels[a], labels[b] = labels[b], labels[a]
        if labels[b] < 761:
            yield labels[a], labels[b]
        else:
            skipped += 1
    require(labels == list(range(761)) + [761]*7, "output permutation")
    record("sentinels", omitted_merger_gates=skipped, sentinel_ports=sorted(excluded))



@cache
def packet_inputs():
    # Section 5.3 of Akiba (2026). Cases with z0 >= 32 give all zero keys.
    profiles = set()
    count = 0
    for a in range(32):
        for b, c in product(range(a+1), repeat=2):
            for d in range(min(b, c)+1):
                delta = abs(a+d-b-c)
                if delta*(delta-1)//2 > d:
                    continue
                count += 1
                sums = [sum((z+7-j)//8 for z in (a,b,c,d)) for j in range(8)]
                profiles.add(tuple(w for w in range(24) if sums[(w//2)%8] > 2*(w//16)+w%2))
    require((count, len(profiles)) == (39036, 237) and tuple(range(24)) in profiles,
            "packet profile coverage")
    record("packet_profiles", quadruples=count, patterns=len(profiles))
    return planes(24, profiles)[0]


def packets(side):
    # Unedited layers implement the packet lemma. The low/high replacements
    # are verified independently before their comparisons are emitted.
    n = side**2
    for a in range(1, n-side, 2):
        yield a, a+side-1
    s = side//4
    low, high, middle, touched = [], [], [], set()
    while s:
        row = 2*s
        last = n//row-2
        def stage():
            for t in range(1, last+1, 2):
                for a in range(t*row, (t+1)*row):
                    yield a, a+row
            for t in range(last+1):
                for j in range(s):
                    if not t%2 and s > 1:
                        if s == 2 and t in (0, last):
                            continue
                        if s >= 4 and (min(t,last-t) < s or
                                       (t == s and j < s//2) or
                                       (last-t == s and j >= s//2)):
                            continue
                    a = t*row + 2*j + 1
                    yield a, a+row-1
        if s > 4:
            yield from stage()
        else:
            border = 15 if s == 1 else 16
            for a, b in stage():
                if a < border or b >= n-border:
                    require(a not in touched and b not in touched, "patch crosses dependency")
                    (low if a < border else high).append((a, b))
                else:
                    touched.update((a, b))
                    middle.append((a, b))
        s //= 2
    small = part("patch", 24)
    require(len(low) == len(high) == 40 and len(small) == 36, "patch lengths")
    x = packet_inputs()
    for old in (low, mirror(n, high)):
        require(apply(x, legal(24, old)) == apply(x, small), "bad packet patch")
    record("square_join_" + str(side), old_per_side=40, new_per_side=36)
    yield from small
    yield from mirror(n, small)
    yield from middle


@cache
def square32():
    labels = [0]*256
    address = pos(1)
    for i in range(16):
        for j in range(16):
            labels[address(i, j)] = 16*i+j
    local = []
    for a, b in base(16):
        labels[a], labels[b] = sorted((labels[a], labels[b]))
        local.append((labels[a], labels[b]))
    require(labels == list(range(256)), "wrong output order")
    circuit = []
    for v, u in product(range(2), repeat=2):
        pins = [32*(2*(w//16)+v) + 2*(w%16)+u for w in range(256)]
        circuit.extend((pins[a], pins[b]) for a,b in local)
    circuit.extend(packets(32))
    require(len(circuit) == 11263, "square base size")
    return patch("square_32", 32, 32, grid(32,1), circuit, "G32")


def square(m):
    # One residue pair per independent child. The loops serialize the
    # disjoint child lists in the same order as the saved comparator stream.
    require(m in (32, 64, 128, 256), "unsupported square")
    step = m//32
    for i, j in product(range(step), repeat=2):
        pins = [(step*(v//32)+i)*m + step*(v%32)+j for v in range(1024)]
        for a, b in square32():
            yield pins[a], pins[b]
    side = 64
    while side <= m:
        step = m//side
        for a,b in packets(side):
            x = step * ((a//side)*m + a%side)
            y = step * ((b//side)*m + b%side)
            for i in range(step):
                offset = i*m
                for j in range(step):
                    yield x+offset+j, y+offset+j
        side *= 2


def lifted(m, k):
    for a, b in square(m):
        for j in range(k):
            yield k*a+j, k*b+j
    yield from period(m*m*k, k, m)


def replace_stream(m, k, key):
    # Delay only the gates inside the two terminal intervals. Flush their
    # ancestors before any dependent exterior comparison. Everything left
    # in pending at end is a disjoint pair of terminal circuits.
    spec = PARTS["tail" + key]
    w = spec["width"]
    replacement = list(legal(w, spec["gates"]))
    n = m*m*k
    require(w == 33 and n >= 2*w, "unexpected window")
    pending, last = [], [-1]*n

    def flush(i):
        if i < 0 or pending[i] is None:
            return
        a, b, left, right = pending[i]
        pending[i] = None
        yield from flush(left)
        yield from flush(right)
        yield a, b

    def circuit():
        for a, b in lifted(m, k):
            if b < w or a >= n-w:
                idx = len(pending)
                pending.append((a,b,last[a],last[b]))
                last[a] = last[b] = idx
            else:
                if last[a] >= 0:
                    yield from flush(last[a])
                if last[b] >= 0:
                    yield from flush(last[b])
                last[a] = last[b] = -1
                yield a, b
        yield from replacement
        yield from mirror(n, replacement)

    # Check both ends on actual legal diagrams, before any subsequent edits.
    lo, count = images(m*k, m, grid(m,k), w-1)
    hi = lo.copy()
    for a,b in circuit():
        if lo[b]:
            lo[a], lo[b] = lo[a] | lo[b], lo[a] & lo[b]
        x, y = n-1-b, n-1-a
        if hi[y]:
            hi[x], hi[y] = hi[x] | hi[y], hi[x] & hi[y]
        yield a,b
    monotone(lo, "low terminal")
    monotone(hi, "high terminal")
    before = sum(op is not None for op in pending)
    record(f"terminal_{m}_{k}", key=key, width=w, profiles_per_side=count,
           removed=before, inserted=2*len(replacement))


def big_merger(m, k):
    n = m*m*k
    if (m,k) == (256,8):
        def children():
            for a, b in big_merger(256,4):
                yield n-2-2*b, n-2-2*a
                yield 2*a+1, 2*b+1
            yield from period(n, 2, m)
        source = children()
    elif (m,k) == (256,2):
        source = lifted(m,k)
    else:
        require((m,k) in ((64,4), (128,2), (256,4)), "geometry")
        source = replace_stream(m, k, "G64x4" if k == 4 else "G128x2")
    first = list(range(0, m*k, k))
    merger = pivot(f"{m}_{k}", n, first, source)
    if k == 4:
        merger = pivot(f"{m}_4_row3", n, first, merger, pivot_wire=2)
    yield from merger


def expand(n):
    if n == 100:
        yield from line(100)
    elif n == 761:
        yield from short_column()
    elif n in (1536, 4096):
        address = pos(8, True) if n == 1536 else pos(16)
        yield from axes(n//16, 16, address)
        first = [address(0,j) for j in range(16)]
        if n == 1536:
            source = narrow(8)
        else:
            source = chain(scatter(rect(8), 2), period(n, 2, 16))
        yield from pivot(str(n), n, first, source)
    else:
        m = {16384: 64, 32768: 128}.get(n, 256)
        k = n//(m*m)
        yield from axes(m*k, m, grid(m,k))
        yield from big_merger(m,k)



def replay(n, out=None):
    size, depth = TARGETS[n]
    name = f"Sort_{n}_{size}_{depth}.u32le.xz"
    path = ROOT / "circuits" / name
    digest = hashlib.sha256()
    levels = [0]*n
    buf = array("I")
    require(buf.itemsize == 4, "expected uint32")
    count = 0

    def flush(f):
        if sys.byteorder != "little":
            buf.byteswap()
        raw = buf.tobytes()
        digest.update(raw)
        if out is None:
            require(f.read(len(raw)) == raw, f"stream differs at or before gate {count} of {name}")
        else:
            f.write(raw)
        del buf[:]

    if out is None:
        stream = lzma.open(path, "rb")
    else:
        filters = [dict(id=lzma.FILTER_DELTA, dist=8), dict(id=lzma.FILTER_LZMA2, preset=1)]
        stream = lzma.open(out / name, "xb", format=lzma.FORMAT_XZ, filters=filters)
    with stream as f:
        for a, b in expand(n):
            if not (0 <= a < b < n):
                raise ValueError(f"invalid comparator {a}, {b} at {count}")
            level = levels[a] if levels[a] >= levels[b] else levels[b]
            levels[a] = levels[b] = level + 1
            buf.append(a)
            buf.append(b)
            count += 1
            if len(buf) >= 131072:
                flush(f)
        if buf:
            flush(f)
        if out is None:
            require(not f.read(1), f"extra comparator data {name}")
    require(count == size and max(levels) == depth, f"metrics {n}: {count} gates, {max(levels)} layers")
    return dict(inputs=n, comparators=count, depth=max(levels), name=name,
                bytes=8*count, sha256_decoded=digest.hexdigest())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("widths", type=int, nargs="*", help="default: all nine")
    p.add_argument("--json", action="store_true", help="write report to stdout")
    p.add_argument("--rebuild", type=Path, help="reconstruct into a new directory instead of comparing")
    args = p.parse_args()
    widths = args.widths or list(TARGETS)
    if any(n not in TARGETS for n in widths):
        p.error("valid widths are " + ", ".join(map(str, TARGETS)))
    if args.rebuild:
        args.rebuild.mkdir()
    templates()
    results = []
    for n in widths:
        r = replay(n, args.rebuild)
        results.append(r)
        action = "REBUILT" if args.rebuild else "PASS"
        print(action, n, r["comparators"], r["depth"], r["sha256_decoded"], file=sys.stderr, flush=True)
    if args.json:
        print(json.dumps(dict(circuits=results, checks=FACTS), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
