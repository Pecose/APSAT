"""Diagnostic: universal factorization of intersection polynomial vs scalar factorization.
Exhaustive bitsets and subset enumeration are test oracles, not polynomial solvers.
Python 3. Run this file to reproduce the JSON alongside it.
"""
from itertools import product
from random import Random
from pathlib import Path
from collections import Counter
import json
SEED=20261201
rng=Random(SEED)

def masks(cubes,n):
    allbits=(1<<(1<<n))-1
    ones=[sum(1<<x for x in range(1<<n) if (x>>i)&1) for i in range(n)]
    out=[]
    for c in cubes:
        v=allbits
        for i,k in enumerate(c):
            if k=='0':v&=allbits^ones[i]
            elif k=='1':v&=ones[i]
        out.append(v)
    return out

def union(a):
    v=0
    for z in a:v|=z
    return v

def cube(n,j):
    k=rng.randrange(1,n+1) if j%4 else rng.randrange(n+1)
    c=['X']*n
    for i in rng.sample(range(n),k):c[i]=str(j%2) if j%4 in (1,2) else rng.choice('01')
    return ''.join(c)

def trial(cs,n):
    N=1<<n; m=len(cs); a=masks(cs,n); weights=[v.bit_count() for v in a]
    support=[sum(1<<j for j,v in enumerate(c) if v!='X') for c in cs]
    overlap=[0]*m
    for i in range(m):
        for j in range(i):
            shared=bool(support[i]&support[j])
            assert (N*(a[i]&a[j]).bit_count()!=weights[i]*weights[j])==shared
            if shared:overlap[i]|=1<<j;overlap[j]|=1<<i
    sz=1<<m; full=sz-1
    inter=[(1<<N)-1]*sz; uni=[0]*sz
    for s in range(1,sz):
        bit=s&-s;i=bit.bit_length()-1
        inter[s]=inter[s^bit]&a[i];uni[s]=uni[s^bit]|a[i]
    w=[v.bit_count() for v in inter];u=[v.bit_count() for v in uni]
    tally=Counter()
    for p in range(1,sz-1,2): # unordered nonempty cuts, bit0 in left
        q=full^p
        disconnected=not any(overlap[i]&q for i in range(m) if p>>i&1)
        fact=all(N*w[s]==w[s&p]*w[s&q] for s in range(sz))
        assert fact==disconnected
        # scalar evaluation at all z=-1: equivalently, independence of the two unions
        scalar=N*u[full] == N*(u[p]+u[q])-u[p]*u[q]
        assert not fact or scalar
        defect=N*(u[p]+u[q]-u[full])-u[p]*u[q]
        assert scalar==(defect==0)
        tally['cuts']+=1;tally['full_factorizations']+=fact;tally['scalar_factorizations']+=scalar
        tally['hidden_factorizations']+=scalar and not fact
        tally['nontrivial_hidden']+=scalar and not fact and 0<u[p]<N and 0<u[q]<N
        tally['positive_defects']+=defect>0;tally['negative_defects']+=defect<0
    return tally

def gadget(cs,n):
    N=1<<n; R=N-union(masks(cs,n)).bit_count()
    A=['0X'+'X'*n];B=['00'+'X'*n]+['10'+c for c in cs]
    a=union(masks(A,n+2));b=union(masks(B,n+2));M=4*N
    RA=M-a.bit_count();RB=M-b.bit_count();RAB=M-(a|b).bit_count()
    assert (RA,RB,RAB)==(2*N,2*N+R,N+R)
    assert M*RAB-RA*RB==2*N*R
    return R

def main():
    rows=[]
    for n in (4,5,6,8,10):
        t=Counter()
        for j in range(300):
            cs=[]
            for i in range(rng.randint(2,8)):
                cs.append(rng.choice(cs) if cs and rng.random()<.1 else cube(n,j))
            t.update(trial(cs,n))
            r=gadget(cs,n);t['gadget_tests']+=1;t['gadget_zero_defect']+=r==0
        rows.append(dict(n=n,benchmarks=300,**t))
    # Separate balanced example: A=00XXX; B=0X0XX or 1X1XX.
    A=['00XXX'];B=['0X0XX','1X1XX'];a,b=map(lambda c:union(masks(c,5)),(A,B))
    assert (a.bit_count(),b.bit_count(),(a&b).bit_count())==(8,16,4)
    result=dict(seed=SEED,rows=rows,totals=dict(sum((Counter({k:v for k,v in r.items() if k!='n'}) for r in rows),Counter())),example=dict(A=A,B=B,weight_A=8,weight_B=16,intersection=4),errors=0)
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
