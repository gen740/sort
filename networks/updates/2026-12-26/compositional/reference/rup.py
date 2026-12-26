"""Construct the inversion CNF anew and check a positive-hint (RUP) LRAT proof."""
import gzip
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def require(test, message):
    if not test:
        raise ValueError(message)


def inversion(n, network):
    ids = list(range(1, n + 1))
    clauses = []
    top = n
    for i, j in network:
        require(0 <= i < j < n, "comparator outside its component")
        x, y = ids[i], ids[j]
        a, b = top + 1, top + 2
        clauses.extend([(-x, -y, a), (x, -a), (y, -a),
                        (x, y, -b), (-x, b), (-y, b)])
        ids[i], ids[j] = a, b
        top += 2
    bad = []
    for x, y in zip(ids, ids[1:]):
        top += 1
        bad.append(top)
        clauses.extend([(-top, x), (-top, -y), (top, -x, y)])
    clauses.append(tuple(bad))
    return top, clauses


def conflict(db, clause, hints):
    assigned = {-lit for lit in clause}
    if any(lit in assigned for lit in clause):
        return True
    for label in hints:
        if label <= 0:
            return False
        single = 0
        for x in db[label]:
            if -x in assigned:
                continue
            if x in assigned or (single and x != single):
                return False
            single = x
        if single == 0:
            return True
        assigned.add(single)
    return False


def prove(n, gates):
    top, clauses = inversion(n, gates)
    db = dict(enumerate(clauses, 1))
    last = len(db)
    steps = 0
    empty = False
    with gzip.open(ROOT.parents[3] / "proofs" / f"S{n}.lrat.gz", "rb") as proof:
        for line in proof:
            fields = line.split()
            if not fields:
                continue
            require(fields[-1] == b"0", "truncated LRAT")
            if fields[1] == b"d":
                for k in fields[2:-1]:
                    db.pop(int(k), None)
                continue
            idx = int(fields[0])
            require(idx > last, "LRAT identifier reused")
            p = fields.index(b"0", 1)
            clause = tuple(map(int, fields[1:p]))
            require(all(1 <= abs(a) <= top for a in clause), "unknown literal")
            hints = map(int, fields[p + 1:-1])
            require(conflict(db, clause, hints), f"invalid derivation {idx}")
            empty |= not clause
            db[idx] = clause
            last = idx
            steps += 1
    require(empty, f"no contradiction for {n}")
    return steps
