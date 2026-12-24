"""Check the included RUP-only LRAT proof, or print its SAT instance."""
import argparse
import gzip
from verify import SIZES, network_file, read_network, require


def inversion_formula(gates):
    wire = list(range(1, 101))
    n = 100
    clauses = []
    for i, j in gates:
        a, b = wire[i], wire[j]
        low, high = n + 1, n + 2
        n += 2
        # low = a AND b, high = a OR b
        clauses.extend([[-a, -b, low], [a, -low], [b, -low],
                        [a, b, -high], [-a, high], [-b, high]])
        wire[i], wire[j] = low, high

    inversions = []
    for a, b in zip(wire, wire[1:]):
        n += 1
        inversions.append(n)
        clauses.extend([[-n, a], [-n, -b], [n, -a, b]])
    clauses.append(inversions)
    return n, clauses


def rup(clause, hints, database):
    # Assume every literal in the proposed clause is false. A conflict
    # under the listed unit-propagation steps proves the clause.
    true = {-lit for lit in clause}
    if any(lit in true for lit in clause):
        return True
    for h in hints:
        require(h > 0, "this checker accepts positive RUP hints only")
        pending = None
        for lit in database[h]:
            if -lit in true:
                continue
            require(lit not in true and pending in (None, lit), "not a unit step")
            pending = lit
        if pending is None:
            return True
        true.add(pending)
    return False


def check(n, clauses, stream):
    database = dict(enumerate(clauses, start=1))
    last = len(clauses)
    count = 0
    empty = False
    for line in stream:
        fields = line.split()
        if not fields:
            continue
        require(fields[-1] == b"0", "unterminated proof line")
        if fields[1] == b"d":
            for ref in fields[2:-1]:
                database.pop(int(ref), None)
            continue

        index = int(fields[0])
        require(index > last, "proof index out of order")
        end = fields.index(b"0", 1)
        clause = list(map(int, fields[1:end]))
        require(all(1 <= abs(lit) <= n for lit in clause), "unknown variable")
        hints = map(int, fields[end + 1:-1])
        require(rup(clause, hints, database), f"invalid derivation {index}")
        database[index] = clause
        last = index
        count += 1
        empty |= not clause
    require(empty, "the empty clause was never derived")
    print(f"PASS  UNSAT. Checked {count} derivations from {len(clauses)} clauses.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, choices=SIZES, default=28)
    parser.add_argument("--cnf", action="store_true")
    args = parser.parse_args()
    n, clauses = inversion_formula(read_network(args.depth))
    if args.cnf:
        print("p cnf", n, len(clauses))
        for clause in clauses:
            print(*clause, 0)
    else:
        with gzip.open(network_file(args.depth).with_suffix(".lrat.gz"), "rb") as stream:
            check(n, clauses, stream)
