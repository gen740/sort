"""Reconstruct circuits from proved components; no search code is imported."""
import argparse
import hashlib
import json
import lzma
import struct
import sys
from functools import cache
from itertools import combinations_with_replacement
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'reference'))
import verify as ref
from rup import require

SOURCES = HERE / 'sources'
REPORT = {}


@cache
def check_line(n, gates):
    require(1 <= n <= 16, 'bad width for exhaustive line check')
    size = 1 << n
    mask = (1 << size) - 1
    inputs = [mask // ((1 << (1 << k)) + 1) for k in range(n)]
    ref.monotone(ref.apply(inputs, ref.legal(n, gates)), 'line ' + str(n))
    return gates


def verify_lines(groups, seq):
    slots = {w:(i,j) for i,g in enumerate(groups) for j,w in enumerate(g)}
    require(len(slots)==sum(map(len,groups)), 'overlapping axes')
    pieces = [[] for _ in groups]
    for a,b in seq:
        i,j = slots[a]
        k,l = slots[b]
        require(i==k, 'gate crosses axes')
        pieces[i].append((j,l))
    for wires, block in zip(groups,pieces):
        check_line(len(wires),tuple(block))


def orient(names, seq):
    """Map the logical order to a physical order, checking the output names."""
    labels = names.copy()
    out = []
    for a,b in seq:
        labels[a],labels[b] = sorted((labels[a],labels[b]))
        out.append((labels[a],labels[b]))
    require(labels == list(range(len(labels))), 'unpaid output permutation')
    return out


def grid(rows,cols,addr):
    n = rows*cols
    names = [-1]*n
    for i in range(rows):
        for j in range(cols):
            w = addr(i,j)
            require(0<=w<n and names[w]==-1, 'not a bijection')
            names[w] = i*cols+j
            require(not i or addr(i-1,j)<w, 'column order')
            require(not j or addr(i,j-1)<w, 'row order')
            require(addr(rows-i-1,cols-j-1)==n-1-w, 'bad reflection')
    return names


@cache
def line192():
    raw = json.loads((SOURCES/'Sort_192_2527_40.json').read_text())
    front = list(ref.legal(192, raw['nw'][:1344]))
    verify_lines([range(j,192,16) for j in range(16)],front[:624])
    verify_lines([range(i,i+16) for i in range(0,192,16)],front[624:])
    addr = ref.pos(1,True)
    names = grid(12,16,addr)
    baseline = ref.base(12)  # proves both Y6 orientations and the join
    require(orient(names,baseline)==list(map(tuple,raw['nw'][1344:])), 'source mismatch')
    y = ref.part('Y6',48)
    out = [(4*a+q,4*b+q) for q in range(4)
           for a,b in (ref.mirror(48,y) if q==0 else y)]
    out.extend(ref.part('J6',192))
    REPORT['192'] = dict(lines=[12,16],reflected=[0])
    return front+orient(names,out)


def branches(n, cols, addr, old, new, r):
    # These two sets are downsets/upsets in wire order. In the ordinary
    # case their values are fixed before and throughout either circuit.
    require(r>0 and 2*r+2<n and [addr(i,0) for i in range(r+1)]==list(range(r+1)),
            'wrong border coordinates')
    strip = lambda body: [(a,b) for a,b in body if a>r and b<n-1-r]
    require(strip(old)==strip(new), 'changed uncontrolled gates')
    count = 0
    for body in (new,ref.mirror(n,new)):
        def cases():
            for s in combinations_with_replacement(range(cols+1),r):
                yield [addr(i,j) for i,length in enumerate(reversed(s)) for j in range(length)]
        x,count = ref.planes(n,cases())
        require(count==comb(cols+r,r), 'profile count')
        ref.monotone(ref.apply(x,body),'failed corner')
    REPORT['branch'+str(n)] = dict(profiles_per_side=count,before=len(old),after=len(new))
    return new


def merged3072():
    n = 3072
    addr = ref.pos(16,True)
    grid(192,16,addr)
    # 4 verified 48x16 mergers, followed by the periodic join.
    base = list(ref.scatter(ref.raw_narrow(4),4))+list(ref.period(n,4,16))
    require(len(base)==43221, 'changed reference merger')
    seq = base
    for p,q in [(7606,7618),(30947,30963)]:
        seq = [(1,32)]+[(a,b) for a,b in seq if a!=1]
        work = [(a,b) for a,b in seq if a!=2]
        seq = [(2,33)]+work[:p]+[(2,24)]+work[p:q]+[(2,4)]+work[q:]
        seq = ref.mirror(n,seq)
    return branches(n,16,addr,base,seq,2)


def network(n,tag=""):
    if tag=="-shallow":
        from depth import shallow
        yield from shallow(n)
        return
    if n==192:
        yield from line192()
        return
    if n in (262144,524288):
        from large import expand
        spec=json.loads((HERE/'recipes'/f'{n//256}.json').read_text())
        yield from expand(n,spec)
        return
    from compose import circuit
    spec=json.loads((HERE/'recipes'/f'{n}{tag}.json').read_text())
    yield from circuit(n,spec)


TARGETS = {
    112:(1193,31), 192:(2527,39), 200:(2696,40), 208:(2815,41), 240:(3375,40),
    761:(16045,62), 768:(16161,62), 1024:(23031,58), 1536:(39639,75),
    2048:(55911,72), 3072:(95145,92), 4096:(133099,83),
    262144:(19615339,190), 524288:(43848909,212)
}


ALTERNATIVES = {
    192: {"-shallow":(2527,37)}, 200: {"-shallow":(2696,39)},
    208: {"-shallow":(2815,40)}, 1024: {"-shallow":(23031,57)},
    3072: {"-shallow":(95145,91),"-fast":(95153,86)}
}


def check(n,dest=None,tag=""):
    size,depth = ALTERNATIVES[n][tag] if tag else TARGETS[n]
    name = f'Sort_{n}_{size}_{depth}.u32le.xz'
    times = [0]*n
    count = 0
    digest = hashlib.sha256()
    buf = bytearray()
    if dest:
        options=[dict(id=lzma.FILTER_DELTA,dist=8),dict(id=lzma.FILTER_LZMA2,preset=2)]
        f=lzma.open(dest/name,'xb',format=lzma.FORMAT_XZ,filters=options)
    else:
        f=lzma.open(HERE/'circuits'/name,'rb')
    def flush():
        digest.update(buf)
        if dest:
            f.write(buf)
        else:
            require(f.read(len(buf))==buf, f'wrong circuit bytes, up to comparator {count}')
        buf.clear()
    with f:
        for a,b in ref.legal(n,network(n,tag)):
            times[a]=times[b]=1+max(times[a],times[b])
            count+=1
            buf.extend(struct.pack('<II',a,b))
            if len(buf)>=524288:
                flush()
        flush()
        if not dest:
            require(not f.read(1), 'extra data at end of circuit')
    require((count,max(times))==(size,depth),f'wrong cost {n} {count} {max(times)}')
    return dict(n=n,size=size,depth=depth,sha256_decoded=digest.hexdigest(),file=name)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('widths',type=int,nargs='*')
    p.add_argument('--write',type=Path,help='create new files only, in an existing folder')
    args=p.parse_args()
    ref.templates()
    circuits=[]
    for n, tag in [(112, ''), (192, '-shallow'), (200, '-shallow'), (208, '-shallow'), (240, ''), (761, ''), (768, ''), (1024, '-shallow'), (1536, ''), (2048, ''), (3072, '-shallow'), (3072, '-fast'), (4096, ''), (262144, ''), (524288, '')]:
        if args.widths and n not in args.widths: continue
        c=check(n,args.write,tag)
        if tag: c['recipe']=tag
        circuits.append(c)
        print('GENERATED' if args.write else 'PASS',n,c['size'],c['depth'],file=sys.stderr)
    print(json.dumps(dict(circuits=circuits,checks=REPORT,components=ref.FACTS),
                     indent=2,sort_keys=True))


if __name__=='__main__':
    sys.modules['certify']=sys.modules[__name__]
    main()
