"""Exact model counting for forbidden Boolean cubes. No external dependencies.
Compare clause-identity frontier vs canonical residual cubes vs absorption.
All tests use deterministic variable order (bit 0 first).
"""
from collections import defaultdict
from itertools import combinations, product
from random import Random
from time import perf_counter
from statistics import mean

def brute(n,cs):
    return sum(not any((v&z)==0 and (v&o)==o for z,o in cs) for v in range(1<<n))

def frontier(n,cs,cap=200000):
    if (0,0) in cs: return 0,1,0
    starts=[0]*n; ends=[0]*n; kills=[[0,0] for _ in range(n)]
    for j,(z,o) in enumerate(cs):
        mask=z|o; b=1<<j
        starts[(mask&-mask).bit_length()-1]|=b
        ends[mask.bit_length()-1]|=b
        while mask:
            bit=mask&-mask; mask-=bit; i=bit.bit_length()-1
            kills[i][0 if o&bit else 1]|=b
    dp={0:1}; peak=1; transitions=0
    for i in range(n):
        nxt=defaultdict(int)
        for state,w in dp.items():
            for kill in kills[i]:
                transitions+=1; t=(state|starts[i])&~kill
                if not t&ends[i]: nxt[t]+=w
        peak=max(peak,len(nxt))
        if peak>cap: return None,peak,transitions
        dp=nxt
    return dp.get(0,0),peak,transitions

def normalize(cs,absorb):
    unique=set(cs)
    if (0,0) in unique: return None
    if not absorb: return tuple(sorted(unique))
    kept=[]
    for z,o in sorted(unique,key=lambda c:((c[0]|c[1]).bit_count(),c)):
        if not any((a&z)==a and (b&o)==b for a,b in kept): kept.append((z,o))
    return tuple(sorted(kept))

def residual(n,cs,absorb=True,cap=200000):
    start=normalize(cs,absorb)
    if start is None: return 0,1,0
    dp={start:1}; peak=1; transitions=0
    for i in range(n):
        bit=1<<i; nxt=defaultdict(int)
        for state,w in dp.items():
            for val in [0,1]:
                transitions+=1
                r=normalize(((z&~bit,o&~bit) for z,o in state if not ((z if val else o)&bit)),absorb)
                if r is not None: nxt[r]+=w
        peak=max(peak,len(nxt))
        if peak>cap: return None,peak,transitions
        dp=nxt
    return dp.get((),0),peak,transitions

def cubes(n,k):
    return [(sum(1<<i for i,v in zip(pos,vals) if not v),sum(1<<i for i,v in zip(pos,vals) if v)) for pos in combinations(range(n),k) for vals in product(range(2),repeat=k)]

def fan(n):
    # n leaves in a path, plus a universal center processed last. For n>=3 all column signatures distinct (n>=4).
    return [(0,(1<<i)|(1<<n)) for i in range(n)]+[(0,(1<<i)|(1<<(i+1))) for i in range(n-1)]

def fib(n):
    a,b=0,1
    for _ in range(n): a,b=b,a+b
    return a

def run():
    cs=cubes(3,2); totals=[0,0,0]; maxs=[0,0,0]
    for m in range(1<<len(cs)):
        seq=[c for i,c in enumerate(cs) if m>>i&1]; ref=brute(3,seq)
        rs=[frontier(3,seq),residual(3,seq,False),residual(3,seq,True)]
        assert all(r[0]==ref for r in rs)
        for i,r in enumerate(rs): totals[i]+=r[1]; maxs[i]=max(maxs[i],r[1])
    print('exhaustive 3 variables:',1<<len(cs),'avg peaks',[x/(1<<len(cs)) for x in totals],'max',maxs,flush=True)
    rng=Random(1729)
    for n,m,k,count in [(4,8,2,1000),(4,8,3,1000),(8,16,3,300),(12,24,3,200),(16,32,3,50)]:
        pool=cubes(n,k); rows=[]
        for _ in range(count):
            seq=rng.sample(pool,m); ref=brute(n,seq)
            rs=[frontier(n,seq),residual(n,seq,False),residual(n,seq,True)]
            assert all(r[0]==ref for r in rs)
            rows.append([r[1] for r in rs])
        print('random',n,m,k,count,'average peaks',[round(mean(x[i] for x in rows),3) for i in range(3)],'max',[max(x[i] for x in rows) for i in range(3)],flush=True)
    for n in [5,10,15,20,25,100,200]:
        seq=fan(n); ref=fib(n+2)+1
        a=frontier(n+1,seq,cap=150000) if n<=25 else (None,None,None)
        t=perf_counter(); b=residual(n+1,seq,False); t1=perf_counter(); c=residual(n+1,seq,True); t2=perf_counter()
        assert all(r[0] in [ref,None] for r in [a,b,c])
        print('fan',n+1,len(seq),'frontier peak',a[1], 'theoretical',fib(n+2),'residual peak',b[1], 'absorbed',c[1], 'transitions',a[2],b[2],c[2],'ms',round((t1-t)*1000,3),round((t2-t1)*1000,3),flush=True)

def comb(k,interleaved=False):
    left=[2*i if interleaved else i for i in range(k)]
    right=[2*i+1 if interleaved else k+i for i in range(k)]
    return [(0,(1<<a)|(1<<b)) for a,b in zip(left,right)]+[(0,(1<<a)|(1<<b)) for a,b in zip(left,left[1:])]

def counterexamples():
    for k in [5,10,15,18]:
        r=residual(2*k,comb(k),True)
        s=residual(2*k,comb(k,True),True)
        a,b=1,3
        for _ in range(2,k+1): a,b=b,2*b+2*a
        assert r[0]==s[0]==b
        assert r[1]>=fib(k+2)
        print('comb',2*k,2*k-1,'peaks grouped/interleaved',r[1],s[1],'count',b,flush=True)

if __name__=='__main__':
    run()
    counterexamples()
