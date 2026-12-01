"""APSAT: exact Boolean-ring projector and independent relation generators.
Exhaustive bit masks are verification oracles, NOT the proposed polynomial circuit.
Run: python apsat_rang_symbolique.py
"""
from random import Random
from collections import Counter
from pathlib import Path
import json

SEED = 2026120103
rng = Random(SEED)

def cube_mask(c):
    n=len(c)
    return sum(1<<x for x in range(1<<n) if all(v=='X' or int(v)==((x>>(n-1-i))&1) for i,v in enumerate(c)))

def gf2_rank(vectors):
    pivots={}
    for v in vectors:
        while v:
            k=v.bit_length()-1
            if k in pivots: v ^= pivots[k]
            else: pivots[k]=v; break
    return len(pivots)

def check(cs,n):
    m=len(cs); allbits=(1<<(1<<n))-1
    c=[cube_mask(s) for s in cs]
    seen=0; a=[]; d=[]
    for v in c:
        a.append(v & (allbits ^ seen)) # first active clause
        d.append(v & seen)            # non-first active clause
        seen |= v
    assert sum(v.bit_count() for v in a)==seen.bit_count()
    # P = diag(c) - a c^T; in GF(2) minus is XOR.
    P=[[((c[j] if i==j else 0) ^ (a[i]&c[j])) for j in range(m)] for i in range(m)]
    assert all(P[i][i]==d[i] for i in range(m))
    assert all(not P[i][j] for i in range(m) for j in range(i))
    assert all(not (P[i][j] & (allbits ^ d[j])) for i in range(m) for j in range(m))
    for i in range(m):
        for j in range(m):
            v=0
            for k in range(m): v ^= P[i][k]&P[k][j]
            assert v==P[i][j]
    # Thresholds: DP builds shared AND/OR circuit, no subset expansion.
    T=[allbits]+[0]*m
    for j,v in enumerate(c,1):
        for k in range(j,0,-1): T[k] |= v & T[k-1]
    histogram=Counter(sum(((v>>x)&1)<<i for i,v in enumerate(c)) for x in range(1<<n))
    ref_D=0; max_rank=0
    for mask,freq in histogram.items():
        active=[i for i in range(m) if mask>>i&1]
        t=len(active); expected=max(0,t-1); max_rank=max(max_rank,expected)
        ref_D += freq*expected
        cols=[(1<<j)^(1<<active[0]) for j in active[1:]]
        pairs=[(1<<i)^(1<<j) for k,i in enumerate(active) for j in active[k+1:]]
        assert gf2_rank(cols)==gf2_rank(pairs)==expected
        assert gf2_rank(cols+pairs)==expected
    rank_via_generators=sum(v.bit_count() for v in d)
    rank_via_thresholds=sum(v.bit_count() for v in T[2:])
    assert ref_D==rank_via_generators==rank_via_thresholds==sum(v.bit_count() for v in c)-seen.bit_count()
    assert sum(v!=0 for v in T[2:])==max_rank
    return dict(D=ref_D,R=(1<<n)-seen.bit_count(),max_pointwise_rank=max_rank,active_generators=sum(v!=0 for v in d),patterns=len(histogram),matrix_entries=m*m,assignments=1<<n)

def make(n,case):
    m=rng.randint(2,16)
    mode=case%6
    cs=[]
    for _ in range(m):
        if mode==2 and cs and rng.random()<.35: cs.append(rng.choice(cs));continue
        k=(rng.randint(0,n) if mode in (0,2,5) else rng.randint(1,min(3,n)) if mode==1 else rng.randint(max(1,n-2),n) if mode==3 else rng.randint(1,n))
        s=['X']*n
        for i in rng.sample(range(n),k): s[i]='0' if mode==4 else rng.choice('01')
        cs.append(''.join(s))
    if mode==5: cs.append('X'*n)
    return cs

def main():
    rows=[]
    for n in (4,5,6,8,10):
        counts=Counter()
        for case in range(300):
            r=check(make(n,case),n)
            counts.update(benchmarks=1,assignments=r['assignments'],patterns=r['patterns'],matrix_entries=r['matrix_entries'],strict_generator_gap=int(r['active_generators']>r['max_pointwise_rank']),unsat=int(r['R']==0))
        rows.append(dict(n=n,**counts));print(rows[-1],flush=True)
    # A cube with one fixed coordinate can hide arbitrary union-counting in its last generator.
    reduction_checks=0
    for n in (4,5,6,8,10):
        for case in range(60):
            cs=make(n,case); U=0
            for s in cs: U|=cube_mask(s)
            before=check([s+'X' for s in cs],n+1)
            after=check([s+'X' for s in cs]+['X'*n+'0'],n+1)
            assert after['D']-before['D']==U.bit_count()
            reduction_checks+=1
    # Same ordinary generic polynomial rank (1) but Boolean ranks differ.
    examples={
        'disjoint':check(['0XXXX','1XXXX'],5),
        'identical':check(['0XXXX','0XXXX'],5),
        'all_equal':check(['XXXXX']*8,5),
        'order_dependent_generators':check(['0XXXX','X0XXX','1XXXX'],5),
    }
    result=dict(seed=SEED,rows=rows,reduction_checks=reduction_checks,examples=examples)
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
