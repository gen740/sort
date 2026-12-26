"""Use the updated public merger, and substitute a whole new sorting axis."""
import sys,json
from pathlib import Path
from itertools import chain
from certify import ref,require,SOURCES,REPORT
from compose import circuit


EDITS=json.loads((SOURCES/'row3.json').read_text())


def bypass(label,m,k,baseline,r):
    n=m*m*k
    at={}
    for side in (0,1):
        for t,q in EDITS[label+('h'if side else 'l')]:
            require(0<=t and r<q<n-1-r,'invalid schedule')
            gate=(n-1-q,n-1-r)if side else(r,q)
            at.setdefault(t,[]).append(gate)
    def patched():
        t=-1
        for t,(a,b)in enumerate(baseline):
            require(b!=r and a!=n-1-r,'pivot is not extremal')
            yield from at.pop(t,())
            if a!=r and b!=n-1-r:
                yield a,b
        yield from at.pop(t+1,())
        require(not at,'late pivot port')

    # The first r+1 wires are leading cells of consecutive rows.
    addr=ref.grid(m,k)
    require(1<=r<k and addr(r,0)==r,'wrong pivot')
    if r==1:
        cases=(range(0,a*k,k)for a in range(m+1))
    else:
        require(r==2,'unsupported pivot')
        cases=(chain(range(0,a*k,k),range(1,b*k,k))for a in range(m+1)for b in range(a+1))
    low,count=ref.planes(n,cases)
    high=low.copy()
    for a,b in patched():
        if low[b]:
            low[a],low[b]=low[a]|low[b],low[a]&low[b]
        x,y=n-1-b,n-1-a
        if high[y]:
            high[x],high[y]=high[x]|high[y],high[x]&high[y]
        yield a,b
    ref.monotone(low,label)
    ref.monotone(high,label+' reflected')
    REPORT['public_'+label]=dict(cases_per_side=count)


def public(m,k):
    n=m*m*k
    if k==4:
        yield from bypass(f'{m}_4_row3',m,k,ref.big_merger(m,4),2)
    else:
        require(m==256 and k==8,'unexpected large geometry')
        def source():
            for a,b in public(m,4):
                yield n-2-2*b,n-2-2*a
                yield 2*a+1,2*b+1
            yield from ref.period(n,2,m)
        yield from bypass('256_8',m,k,source(),1)


def expand(n,spec):
    m=256
    k=n//(m*m)
    require(n in (262144,524288),'unexpected width')
    sig=m*k
    address=ref.grid(m,k)
    col=circuit(sig,spec)
    row=ref.line(m)
    for j in range(m):
        for a,b in col:
            yield address(a,j),address(b,j)
    for i in range(sig):
        for a,b in row:
            yield address(i,a),address(i,b)
    yield from public(m,k)
