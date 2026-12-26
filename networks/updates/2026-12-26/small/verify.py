"""Replay proof-carrying comparator networks without any external packages."""
import argparse
import gzip
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
from necessity import verify_weights


def inversion(n, gates):
    # This verifier uses ordinary bits, min=AND and max=OR. The numbers
    # of the intermediate wires and the order of clauses define the LRAT
    # interface, matching the companion sort-certificates experiment.
    ports = list(range(1,n+1))
    clauses = []
    last = n
    for i, j in gates:
        a, b = ports[i], ports[j]
        left, right = last+1, last+2
        clauses += [(-a,-b,left), (a,-left), (b,-left),
                    (a,b,-right), (-a,right), (-b,right)]
        ports[i], ports[j] = left, right
        last += 2
    errors = []
    for i in range(1,n):
        last += 1
        a, b = ports[i-1:i+1]
        clauses += [(-last,a), (-last,-b), (last,-a,b)]
        errors.append(last)
    return last, clauses + [tuple(errors)]


def conflict(db, clause, hints):
    # Under the negated candidate clause every indicated step must
    # reduce to a unit clause or an immediate contradiction.
    known = set(-x for x in clause)
    if any(x in known for x in clause):
        return True
    for label in hints:
        unit = None
        for x in db[label]:
            if -x in known:
                continue
            if x in known or (unit is not None and x != unit):
                return False
            unit = x
        if unit is None:
            return True
        known.add(unit)
    return False


def check(value, text):
    if not value:
        raise ValueError(text)


def pack(n, gates):
    check(type(n) is int and 2 <= n <= 64, 'width')
    check(type(gates) is list, 'network')
    last = [0]*n
    levels = []
    for pair in gates:
        check(type(pair) is list and len(pair) == 2 and all(type(i) is int for i in pair), 'pair')
        i,j = pair
        check(0 <= i < j < n, 'order')
        layer = max(last[i],last[j])
        last[i] = last[j] = layer + 1
        if len(levels) <= layer:
            levels.append([])
        levels[layer].append(pair)
    return [sorted(level) for level in levels]


def read_text(file):
    data = file.read_text().splitlines()
    n, length = map(int,data[0].split())
    nw = [list(map(int,line.split())) for line in data[1:]]
    check(len(nw) == length, 'length')
    return n, nw


def make_record(n, gates):
    layers = pack(n, gates)
    return {'N':n,'L':len(gates),'D':len(layers),'nw':sum(layers,[])}


def write_record(net, folder):
    folder.mkdir(exist_ok=True,parents=True)
    path = folder/'Sort_{N}_{L}_{D}.json'.format(**net)
    with path.open('w') as f:
        f.write('{{"N":{N},"L":{L},"D":{D},"nw":[\n'.format(**net))
        f.write(',\n'.join(json.dumps(row,separators=(',',':'))[1:-1]
                           for row in pack(net['N'],net['nw'])))
        f.write(']}\n')
    return path


def dimacs(n, gates, path):
    top, clauses = inversion(n,gates)
    with path.open('w') as f:
        print('p cnf',top,len(clauses),file=f)
        for clause in clauses:
            print(*clause,0,file=f)


def certify(net,proof,solver):
    # The proof is for the complete network, not for an intermediate cut.
    with tempfile.TemporaryDirectory() as tmp:
        cnf = Path(tmp)/'bad.cnf'
        raw = Path(tmp)/'proof.lrat'
        dimacs(net['N'],net['nw'],cnf)
        run = subprocess.run([solver,'-q','--lrat','--no-binary',cnf,raw],
                             capture_output=True,text=True)
        check(run.returncode == 20 and 's UNSATISFIABLE' in run.stdout,
              'sorting not proved '+run.stdout[:160])
        proof.parent.mkdir(exist_ok=True,parents=True)
        data = gzip.compress(raw.read_bytes(),compresslevel=8,mtime=0)
        # Control: the last operator should be essential on our final networks.
        dimacs(net['N'],net['nw'][:-1],cnf)
        neg = subprocess.run([solver,'-q',cnf],capture_output=True,text=True)
        check(neg.returncode == 10 and 's SATISFIABLE' in neg.stdout,'control did not fail')
        assignment = [int(i) for line in neg.stdout.splitlines() if line.startswith('v ')
                      for i in line.split()[1:]]
        got = {abs(i):int(i>0) for i in assignment if i}
        control = [got[i] for i in range(1,net['N']+1)]
        check(apply(control,net['nw'][:-1])!=sorted(control),'bad control witness')
        check(apply(control,net['nw'])==sorted(control),'bad restoration')
        proof.write_bytes(data)
        return ''.join(map(str,control))


def apply(x,gates):
    x=x.copy()
    for i,j in gates:
        if x[i]>x[j]:
            x[i],x[j]=x[j],x[i]
    return x


def verify(net,proof):
    n, gates = net['N'], net['nw']
    check(make_record(n,gates)==net,'metadata or layer order')
    top, clauses=inversion(n,gates)
    db=dict(enumerate(clauses,1))
    last=len(db)
    additions=0
    refuted=False
    with gzip.open(proof,'rt') as f:
        for line in f:
            fields=line.split()
            check(len(fields)>=3 and fields[-1]=='0','truncated proof')
            if fields[1]=='d':
                for index in fields[2:-1]:
                    db.pop(int(index),None)
                continue
            current=int(fields[0])
            check(current>last,'unordered clause')
            pivot=fields.index('0',1)
            clause=tuple(map(int,fields[1:pivot]))
            check(all(1<=abs(x)<=top for x in clause),'unknown variable')
            hints=tuple(map(int,fields[pivot+1:-1]))
            check(hints and all(x>0 for x in hints),'non-RUP step')
            check(conflict(db,clause,hints),'proof step failed')
            db[current]=clause
            last=current
            additions+=1
            if not clause:
                refuted=True
    check(refuted,'no refutation')
    return additions


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--generate',metavar='CADICAL')
    parser.add_argument('--require-weights',action='store_true')
    parser.add_argument('--folder',type=Path,default=ROOT)
    parser.add_argument('networks',type=Path,nargs='*')
    args=parser.parse_args()
    folder=args.folder
    paths=args.networks or sorted((folder/'networks').glob('Sort_*.json'))
    check(paths,'no networks')
    for path in paths:
        if path.suffix=='.net':
            check(args.generate,'use --generate for search output')
            net=make_record(*read_text(path))
        else:
            net=json.loads(path.read_text())
        stem='Sort_{N}_{L}_{D}'.format(**net)
        proof=folder/'proofs'/(stem+'.lrat.gz')
        control='-'
        if args.generate:
            control=certify(net,proof,args.generate)
        count=verify(net,proof)
        if args.generate:
            write_record(net,folder/'networks')
        else:
            check(path.stem==stem,'filename mismatch')
        pressure = folder/'proofs'/(stem+'.dual.gz')
        summary = []
        if pressure.exists() or args.require_weights:
            forced, rows = verify_weights(net['N'], net['nw'], pressure)
            summary = [forced,'required',rows,'weight assignments']
        print(stem,'OK',count,'RUP',*summary,control,flush=True)


if __name__=='__main__':
    main()
