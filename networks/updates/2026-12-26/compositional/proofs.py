"""Check axis sorters and joins, then verify replacement tails on all induced inputs."""
from functools import cache
import json
from pathlib import Path
from itertools import chain
from certify import verify_lines, require, ref, line192, REPORT, SOURCES, grid

HERE = Path(__file__).resolve().parent


def rowsizes(n, width):
    return [min(width, n-i) for i in range(0, n, width)]


def diagrams(bounds):
    """Order ideals. Row j has a prefix of zeros no longer than that in row j-1."""
    def generate(i, cap, state):
        if i == len(bounds):
            yield state
        else:
            for k in range(min(bounds[i],cap)+1):
                yield from generate(i+1,k,state+(k,))
    yield from generate(0,bounds[0],())


def small_axes(n, obj):
    width = 8 if n==112 else 16
    meta = obj['stagger' if n==112 else 'grid']
    addr = meta.get('layout',list(range(n)))
    require(sorted(addr)==list(range(n)), 'axis numbering')
    rows=[addr[i:i+width] for i in range(0,n,width)]
    cols=[addr[j::width] for j in range(width)]
    for line in rows+cols:
        require(line==sorted(line), 'wire orientation')
    gates=list(ref.legal(n,obj['nw']))
    a,b,*stops=meta['ends']
    require(0<a<b<len(gates) and sorted(stops)==stops and
            stops[-1]==len(gates), 'bad segmentation')
    verify_lines(cols,gates[:a])
    verify_lines(rows,gates[a:b])
    return rows,gates[:b],gates[b:],[i-b for i in stops]


def split_rows(rows, count):
    require(count in (2,4), 'unexpected number of groups')
    return {q: [r[q//2::count//2] for r in rows[q%2::2]]
            for q in range(count)}


def profiles(rows, count):
    states={(len(rows[0]),)+(0,)*count}
    for i,row in enumerate(rows):
        next_set=set()
        for cap,*nums in states:
            for length in range(min(len(row),cap)+1):
                next_set.add((length,*nums))
                if length<len(row):
                    nums[i%2+2*(length%(count//2))]+=1
        states=next_set
    return sorted(set(state[1:] for state in states))


def check_groups(n, rows, seq, stops):
    count=len(stops)-1
    groups=split_rows(rows,count)
    total=[]
    words=[]
    a=0
    for q,b in enumerate(stops[:-1]):
        local=groups[q]
        wires=list(chain.from_iterable(local))
        require(sorted(wires)==wires, 'group order')
        ids={j:i for i,j in enumerate(wires)}
        circ=list(ref.legal(len(wires), ((ids[u],ids[v])for u,v in seq[a:b])))
        limits=list(map(len,local))
        require(limits==sorted(limits,reverse=True), 'group shape')
        cases,howmany=ref.planes(len(wires),
             ([ids[j] for r,k in zip(local,shape) for j in r[:k]]
              for shape in diagrams(limits)))
        ref.monotone(ref.apply(cases,circ),f'{n} group {q}')
        total.append(wires)
        words.append(howmany)
        a=b
    require(sorted(chain.from_iterable(total))==list(range(n)), 'groups partition')
    counts=profiles(rows,count)
    cases,num=ref.planes(n, ([i for group,k in zip(total,nums) for i in group[:k]]
                             for nums in counts))
    ref.monotone(ref.apply(cases,seq[a:]),f'{n} join')
    REPORT[f'grid_{n}']=dict(ideals=words,joint_counts=num)


@cache
def reference(n):
    """Return the original axes and the proven merger in the order used by the search."""
    if n in (112,192,200,208,240):
        obj=json.loads(next(SOURCES.glob(f'Sort_{n}_*.json')).read_text())
        rows,front,seq,stops=small_axes(n,obj)
        check_groups(n,rows,seq,stops)
        return rows,front,seq
    k=n//256
    if n in (512,1024,2048,4096):
        addr=ref.pos(k)
        if n==4096:
            seq=list(ref.scatter(ref.rect(8),2))+list(ref.period(n,2,16))
        else:
            seq=ref.rect(k)
    elif n in (768,1536,3072):
        k=n//192
        addr=ref.pos(k,True)
        if n==3072:
            seq=list(ref.scatter(ref.raw_narrow(4),4))+list(ref.period(n,4,16))
        else:
            seq=ref.narrow(k)
    else:
        raise ValueError(n)
    grid(n//16,16,addr)
    rows=[[addr(i,j) for j in range(16)]for i in range(n//16)]
    if n==3072:
        front=[(addr(a,j),addr(b,j)) for j in range(16) for a,b in line192()]
        front.extend((addr(i,a),addr(i,b)) for i in range(192) for a,b in ref.line(16))
    else:
        front=list(ref.axes(n//16,16,addr))
    return rows,front,seq


def limited(rows, area, reverse):
    """Enumerate shapes with at most area zeros, or that many ones at the opposite end.

    A short last row uses the same column indices as the full rows. In reverse order,
    the row above may have an extra suffix beyond the end of the shorter one.
    """
    n=sum(map(len,rows))
    w=len(rows[0])
    if reverse:
        order=[r[::-1] for r in reversed(rows)]
        def walk(i, cap, remain, state):
            if i==len(order):
                yield state
                return
            row=order[i]
            for q in range(min(len(row),cap,remain)+1):
                bound=q if i+1==len(order) else q+len(order[i+1])-len(row)
                if q==0 and (len(row)==w or i+1==len(order)):
                    yield state
                else:
                    yield from walk(i+1,bound,remain-q,state+[n-1-u for u in row[:q]])
        yield from walk(0,w,area,[])
    else:
        for shape in ref.diagrams(len(rows),w,area):
            if len(shape)==len(rows) and shape[-1]>len(rows[-1]):continue
            yield [j for row,q in zip(rows,shape)for j in row[:q]]


def change(n, rows, seq, w, new, reverse=False):
    require(1<=w<=n and sum(map(len,rows))==n, 'tail geometry')
    src=ref.mirror(n,seq) if reverse else seq
    body,old=ref.terminal(src,w)
    new=list(ref.legal(w,new))
    # Whenever the full network outputs >= w zeros, all first w wires have
    # to be zero *before* the old tail: its number of zeros cannot change.
    cases,count=ref.planes(n,limited(rows,w-1,reverse))
    x=ref.apply(cases,body)
    y=ref.apply(x,old)
    ref.monotone(y,'reference end')
    require(ref.apply(x,new)==y, f'{n} invalid end of width {w}')
    key=f'{n}_'+('high' if reverse else 'low')
    REPORT.setdefault(key,[]).append(dict(w=w,cases=count,old=len(old),new=len(new)))
    return ref.mirror(n,body+new) if reverse else body+new


def edited(n, changes):
    rows,front,seq=reference(n)
    for side,w,tail in changes:
        require(side in (0,1), 'unexpected direction')
        seq=change(n,rows,seq,w,tail,bool(side))
    return front+seq


def cost(n, full):
    levels=[0]*n
    count=0
    for a,b in ref.legal(n,full):
        count+=1
        levels[a]=levels[b]=max(levels[a],levels[b])+1
    return count,max(levels)


if __name__=='__main__':
    import sys
    ref.templates()
    for n in map(int,sys.argv[1:]):
        seq=edited(n,[])
        print(n,cost(n,seq),REPORT.get(f'grid_{n}'),flush=True)
