"""APSat: exact coordinate-forgetting law and rank of averaged projectors.
The bitset and exhaustive assignment loops are verification oracles, NOT polynomial counters.
Python 3 standard library only.
"""
from itertools import product
from random import Random
from fractions import Fraction
from collections import Counter
from pathlib import Path
import json

rng = Random(2026120103)

def masks(cubes, n):
    universe = (1 << (1 << n)) - 1
    half = []
    for i in range(n):
        half.append(sum(1 << x for x in range(1<<n) if (x >> i)&1))
    result=[]
    for c in cubes:
        a=universe
        for i,b in enumerate(c):
            if b=='1': a &= half[i]
            elif b=='0': a &= universe ^ half[i]
        result.append(a)
    return result

def union(a):
    u=0
    for z in a: u |= z
    return u

def D(a): return sum(x.bit_count() for x in a)-union(a).bit_count()

def check(cubes,n):
    original=masks(cubes,n); d=D(original)
    counts=Counter()
    for i in range(n):
        p=masks([c[:i]+c[i+1:] for c in cubes],n-1)
        z=[p[j] for j,c in enumerate(cubes) if c[i]=='0']
        o=[p[j] for j,c in enumerate(cubes) if c[i]=='1']
        f=[p[j] for j,c in enumerate(cubes) if c[i]=='X']
        ghost=(union(z)&union(o)&~union(f)).bit_count()
        shared=D(f); projected=D(p)
        assert d==projected+shared-ghost
        # Consensus: remove the coordinate and keep X cubes + every 0/1 intersection.
        cross=[a&b for a in z for b in o if a&b]
        cons=f+cross
        cross_weight=sum(a.bit_count() for a in cross)
        assert d==projected+D(cons)-cross_weight
        assert union(cons)==(union(z)|union(f)) & (union(o)|union(f))
        counts['consensus_cubes']+=len(cons)
        counts['consensus_larger_than_original']+=len(cons)>len(cubes)
        
        assert d==D(z+f)+D(o+f)
        counts['coordinate_checks']+=1
        counts['phantom_nonzero']+=ghost>0
        counts['shared_nonzero']+=shared>0
        counts['both_nonzero']+=ghost>0 and shared>0
        counts['unchanged']+=d==projected
        counts['increase_after_projection']+=projected>d
        counts['decrease_after_projection']+=projected<d
    return counts

def matrix_rank(a):
    a=[[Fraction(v) for v in row] for row in a]; r=0
    if not a:return 0
    for j in range(len(a[0])):
        p=next((k for k in range(r,len(a)) if a[k][j]),None)
        if p is None:continue
        a[r],a[p]=a[p],a[r]; q=a[r][j];a[r]=[v/q for v in a[r]]
        for k in range(r+1,len(a)):
            q=a[k][j]
            if q:a[k]=[v-q*w for v,w in zip(a[k],a[r])]
        r+=1
        if r==len(a):break
    return r

def components(a):
    remaining=set(range(len(a))); k=0
    while remaining:
        todo=[remaining.pop()];k+=1
        while todo:
            v=todo.pop()
            nbr={w for w in remaining if a[v]&a[w]}
            remaining-=nbr;todo.extend(nbr)
    return k

def verify_rank(cubes,n):
    a=masks(cubes,n);m=len(a); q=[[Fraction(0) for _ in a] for _ in a]; l=[[0 for _ in a] for _ in a]
    patterns=Counter(tuple(i for i,z in enumerate(a) if (z>>x)&1) for x in range(1<<n))
    for s,k in patterns.items():
        t=len(s)
        if t==0:continue
        for i in s:
            q[i][i]+=k;l[i][i]+=k*t
            for j in s:
                q[i][j]-=Fraction(k,t);l[i][j]-=k
    assert sum(q[i][i] for i in range(m))==D(a)
    assert matrix_rank(q)==matrix_rank(l)==m-components(a)
    assert sum(l[i][i] for i in range(m))==2*sum((a[i]&a[j]).bit_count() for i in range(m) for j in range(i))
    return sum(q[i][i] for i in range(m)),matrix_rank(q),l

def random_cubes(n,j):
    m=rng.randrange(1,17)
    out=[]
    for _ in range(m):
        if out and rng.random()<.12:out.append(rng.choice(out));continue
        k=rng.randrange(0,n+1) if j%3==0 else rng.randrange(1,n+1)
        c=['X']*n
        for i in rng.sample(range(n),k):c[i]='0' if j%3==1 else rng.choice('01')
        out.append(''.join(c))
    return out

def main():
    rows=[];tests=0;rank_tests=0;hard_tests=0
    for n in (4,5,6,8,10):
        totals=Counter()
        for j in range(300):
            c=random_cubes(n,j);totals.update(check(c,n));tests+=1
            if j<60:verify_rank(c,n);rank_tests+=1
            # Encode any original model count as phantom links for a fresh variable.
            f=masks(c,n); u=union(f); allmask=(1<<(1<<n))-1
            extended=['X'+z for z in c]+['0'+'X'*n,'1'+'X'*n]
            p=masks([z[1:] for z in extended],n)
            h=(p[-1]&p[-2]&~union(p[:-2])).bit_count()
            assert h==(1<<n)-u.bit_count()
            assert D(p[:-2])-h==sum(z.bit_count() for z in f)-(1<<n)
            hard_tests+=1
        rows.append(dict(n=n,benchmarks=300,rank_tests=60,**totals))
    a=['00XX','0X0X','X00X'];b=['00XX','0X0X','0XX0']
    da,ra,la=verify_rank(a,4);db,rb,lb=verify_rank(b,4)
    assert la==lb and da!=db
    result=dict(seed=2026120103,benchmarks=tests,rank_tests=rank_tests,hard_reduction_tests=hard_tests,rows=rows,example=dict(A=a,B=b,D_A=int(da),D_B=int(db),rank_A=ra,rank_B=rb,common_L_sum=la),errors=0)
    p=Path(__file__).with_suffix('.json');p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
