"""Build and verify a recursive merger from certified axes and a short edit list."""
from functools import cache
from pathlib import Path
import json
from proofs import reference, change, cost
from certify import ref, require, REPORT, HERE


def patch_list(n,rows,body,changes):
    for side,w,seq in changes:
        require(side in (0,1), 'tail direction')
        body=change(n,rows,body,w,seq,bool(side))
    return body


def construct(spec):
    n=spec['n']
    rows,front,body=reference(n)
    if 'child' in spec:
        child=spec['child']
        u=child['n']
        g=n//u
        require(g in (2,4) and g*u==n,'bad residue count')
        parts,_,small=construct(child)
        # Check embeddings before applying the inductive step.
        require(len(rows)==g*len(parts) and all(len(row)==16 for row in rows),'axis stride')
        for i,row in enumerate(rows):
            t,r=divmod(i,g)
            require(row==[g*j+r for j in parts[t]],'noncanonical embedding')
        body=list(ref.scatter(small,g))+list(ref.period(n,g,16))
    body=patch_list(n,rows,body,spec['changes'])
    return rows,front,body


def padded(spec):
    # Seven +infinity constants in the last column, below 41 real entries.
    rows,_,body=construct(spec)
    require(len(rows)==48 and all(len(row)==16 for row in rows),'padding shape')
    if spec.get('flip'):
        body=ref.mirror(768,body)
        for i,row in enumerate(rows):
            require(row==[767-x for x in rows[47-i][::-1]],'asymmetric padded layout')
    omitted={row[-1] for row in rows[41:]}
    keep=iter(range(761))
    label=[761 if q in omitted else next(keep) for q in range(768)]
    rows=[[v for v in row if v not in omitted] for row in rows]
    cols=[[row[j]for row in rows if j<len(row)]for j in range(16)]
    gates=[]
    for pins in cols+rows:
        for a,b in ref.line(len(pins)):
            gates.append((label[pins[a]],label[pins[b]]))
    skipped=0
    for a,b in body:
        label[a],label[b]=sorted((label[a],label[b]))
        if label[b]==761:
            skipped+=1
        else:
            gates.append((label[a],label[b]))
    require(label==list(range(761))+[761]*7,'sentinel output order')
    REPORT['padding_761']=dict(removed=skipped,columns=list(map(len,cols)))
    return gates


def circuit(n,spec):
    if n==761:
        require(spec['n']==768,'padded base')
        return padded(spec)
    require(spec['n']==n,'wrong width')
    _,front,body=construct(spec)
    return front+body


if __name__=='__main__':
    import sys
    ref.templates()
    for path in sys.argv[1:]:
        obj=json.loads(Path(path).read_text())
        n=int(Path(path).stem)
        print(n,cost(n,circuit(n,obj)),flush=True)
