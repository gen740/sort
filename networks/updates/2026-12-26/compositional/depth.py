"""Depth-aware row input assignment. Test the physical schedules after untangling."""
from collections import defaultdict,Counter
from functools import cache
from itertools import product
from pathlib import Path
import json,sys
from proofs import reference,cost,change
from compose import construct
from certify import HERE,ref,require,orient

def times(values,gates):
    d=list(values)
    for a,b in gates:d[a]=d[b]=1+max(d[a],d[b])
    return d

def localize(rows,front):
    n=sum(map(len,rows))
    cols=[[r[j] for r in rows if len(r)>j] for j in range(len(rows[0]))]
    idx={p:(i,j)for i,row in enumerate(rows)for j,p in enumerate(row)}
    x=[[] for c in cols]
    y=[[] for r in rows]
    before=True
    for a,b in front:
        i,j=idx[a];k,l=idx[b]
        if j==l:
            require(before and i<k,'column')
            x[j].append((i,k))
        else:
            before=False
            require(i==k and j<l,'row')
            y[i].append((j,l))
    return cols,list(map(tuple,x)),list(map(tuple,y))

def transpose(rows,front):
    cols,x,y=localize(rows,front)
    return cols,embed(rows,y)+embed(cols,x)

def embed(lines,bodies):
    return [(line[a],line[b]) for line,part in zip(lines,bodies,strict=True)for a,b in part]

@cache
def arrivals(w,seq):return tuple(times([0]*w,seq))

@cache
def reverse(w,q):return tuple(ref.mirror(w,q))

def assignment(incoming,remaining):
    # Pair the latest input with the shortest path to any final output.
    perm=[None]*len(incoming)
    for j,i in zip(sorted(range(len(incoming)),key=lambda t:(-incoming[t],t)),
                   sorted(range(len(remaining)),key=lambda t:(remaining[t],t)),strict=True):
        perm[i]=j
    return tuple(perm)

def groups(cols,x):
    classes=defaultdict(list)
    for i,(pins,seq) in enumerate(zip(cols,x)):classes[(len(pins),seq)].append(i)
    return list(classes.values())

def choose(rows,front,body):
    n=sum(map(len,rows))
    cols,x,y=localize(rows,front)
    after=times([0]*n,reversed(body))
    groups_=groups(cols,x)
    # The choices of row orientation and input permutation are independent
    # for fixed column orientations. Within identical column groups, only
    # the counts in each orientation matter.
    choices=[]
    for row,p in zip(rows,y):
        fut=tuple(after[v] for v in row)
        choices.append([tuple(times(fut,reversed(q)))for q in (p,reverse(len(row),p))])
    winners=[]
    for flip in product(*(range(1+len(js))for js in groups_)):
        swapped={p for k,js in zip(flip,groups_) for p in js[:k]}
        a=[arrivals(len(c),reverse(len(c),x[j])if j in swapped else x[j]) for j,c in enumerate(cols)]
        limit=[]
        for i,row in enumerate(rows):
            inc=[c[i] for c in a if i<len(c)]
            opts=[]
            for side,remaining in enumerate(choices[i]):
                perm=assignment(inc,remaining)
                end=max(inc[perm[k]]+v for k,v in enumerate(remaining))
                opts.append((end,side,perm))
            limit.append(min(opts))
        profile=tuple(sorted((a for a,_,_ in limit),reverse=True))
        winners.append((profile,flip,limit))
    profile,colflip,info=min(winners)
    return profile[0],list(colflip),[s for _,s,_ in info],[list(p)for _,_,p in info]

def materialize(rows,front,decision):
    cols,x,y=localize(rows,front)
    colflip,side,perms=decision
    swapped=set()
    for k,js in zip(colflip,groups(cols,x),strict=True):
        require(0<=k<=len(js),'number of reflections')
        swapped.update(js[:k])
    for j in swapped:x[j]=reverse(len(cols[j]),x[j])
    for i,(r,j,p) in enumerate(zip(rows,side,perms,strict=True)):
        require(j in (0,1) and sorted(p)==list(range(len(r))),'row inputs')
        y[i]=orient(p,reverse(len(r),y[i])if j else y[i])
    z=embed(cols,x)+embed(rows,y)
    require(len(z)==len(front),'cost')
    return z

def parent(n,tag=''):
    file=HERE/'recipes'/f'{n}{tag}.json'
    return json.loads(file.read_text()) if file.exists() else {'n':n,'changes':[]}

@cache
def shallow(n):
    p=parent(n,'-shallow')
    require(p['n']==n,'shallow width')
    rows,front,body=construct(p)
    require(all(len(r)<=len(rows[0]) and len(r)>0 for r in rows)
            and all(len(u)>=len(v) for u,v in zip(rows,rows[1:])),'left justified axes')
    cols,x,y=localize(rows,front)
    for c in rows+cols:
        require(c==sorted(c),'axis orientation')
    if 'columns192' in p:
        require(n==3072 and p['columns192']=='192-shallow.json' and
                all(len(c)==192 for c in cols),'column layout')
        other=tuple(shallow(192))
        require(len(other)==len(x[0]),'replacement size')
        front=embed(cols,[other]*len(cols))+embed(rows,y)
    if p.get('transpose'):rows,front=transpose(rows,front)
    if 'align' in p:front=materialize(rows,front,p['align'])
    return front+body

def inspect(n,tag=''):
    spec=parent(n,tag)
    rows,front,body=construct(spec)
    cols,x,y=localize(rows,front)
    q=choose(rows,front,body)
    best,a,b,p=q
    alt=materialize(rows,front,(a,b,p))
    s,d=cost(n,front+body)
    assert cost(n,alt+body)==(s,best)
    print(str(n)+tag,s,d,best,'flips',a,sum(b),'groups',list(map(len,groups(cols,x))),flush=True)
    return q

if __name__=='__main__':
    ref.templates()
    sizes=list(map(int,sys.argv[1:])) or [112,192,200,208,240,512,768,1024,1536,2048,3072,4096]
    for n in sizes:inspect(n)
    if 3072 in sizes:inspect(3072,'-fast')
