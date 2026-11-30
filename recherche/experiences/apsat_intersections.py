from itertools import combinations, product
from collections import defaultdict
from random import Random
from time import perf_counter
from statistics import mean

# A cube is a pair of bitmasks (required zeroes, required ones).
def cube(s):
    return (sum(1<<i for i,c in enumerate(s) if c=='0'), sum(1<<i for i,c in enumerate(s) if c=='1'))
def show(c,n):
    z,o=c
    return ''.join('0' if z>>i&1 else '1' if o>>i&1 else 'X' for i in range(n))
def intersection(a,b):
    z,o=a[0]|b[0],a[1]|b[1]
    return None if z&o else (z,o)
def weight(c,n): return 1<<(n-(c[0]|c[1]).bit_count())
def brute(n,cs):
    return sum(not any(not (v&z) and (v&o)==o for z,o in cs) for v in range(1<<n))

def signed(n,cs):
    coeff={}; raw={}; peak=0
    for c in cs:
        delta=defaultdict(int); delta[c]+=1
        for a,k in coeff.items():
            b=intersection(a,c)
            if b is not None: delta[b]-=k
        for a,k in delta.items():
            t=coeff.get(a,0)+k
            if t: coeff[a]=t
            else: coeff.pop(a,None)
        peak=max(peak,len(coeff))
        delta=defaultdict(int); delta[c]+=1
        for a,k in raw.items():
            b=intersection(a,c)
            if b is not None: delta[b]+=k
        for a,k in delta.items(): raw[a]=raw.get(a,0)+k
    count=(1<<n)-sum(k*weight(c,n) for c,k in coeff.items())
    return count, sum(raw.values()),len(raw),len(coeff),peak,coeff

def dual(n,cs,group=True):
    if (0,0) in cs: return 0,0,0
    p=[0]*n; q=[0]*n
    for j,(z,o) in enumerate(cs):
        for a,b in [(z,q),(o,p)]:
            while a:
                bit=a&-a; a-=bit; b[bit.bit_length()-1]|=1<<j
    blocks={}
    for i,(a,b) in enumerate(zip(p,q)):
        if a>b: a,b=b,a  # same pattern up to bit complementation
        key=(a,b) if group else (a,b,i)
        blocks[key]=blocks.get(key,0)+1
    groups=[(key[0],key[1],r) for key,r in blocks.items()]
    starts=[]; ends=[0]*len(groups); seen=0
    for a,b,r in groups:
        mask=a|b; starts.append(mask&~seen); seen|=mask
    seen=0
    for i in reversed(range(len(groups))):
        a,b,r=groups[i]; mask=a|b; ends[i]=mask&~seen; seen|=mask
    dp={0:1}; peak=1
    for (a,b,r),s,e in zip(groups,starts,ends):
        options=defaultdict(int); options[a]+=1; options[b]+=1
        if r>1: options[a|b]+=(1<<r)-2
        nxt=defaultdict(int)
        for v,k in dp.items():
            for kill,w in options.items():
                t=(v|s)&~kill
                if not t&e: nxt[t]+=k*w
        dp=nxt; peak=max(peak,len(dp))
        if not dp: break
    assert not dp or set(dp)=={0}
    return dp.get(0,0),len(groups),peak

def width_cubes(n,k):
    return [(sum(1<<i for i,v in zip(pos,vals) if not v),sum(1<<i for i,v in zip(pos,vals) if v)) for pos in combinations(range(n),k) for vals in product(range(2),repeat=k)]

def test(n,sets):
    rows=[]
    for cs in sets:
        expected=brute(n,cs); r,raw,distinct,nonzero,peak,co=signed(n,cs); d,g,p=dual(n,cs); u,_,p0=dual(n,cs,False)
        assert r==d==u==expected,(n,cs,r,d,u,expected)
        rows.append((raw,distinct,nonzero,peak,g,p,p0,distinct>nonzero))
    return rows

def report(label,rows):
    print(label,'N=',len(rows),'means=',[round(mean(r[i] for r in rows),3) for i in range(7)],'cancellation=',sum(r[-1] for r in rows),'max peak dual=',max(r[5] for r in rows))

def run():
    cs=width_cubes(3,2)
    report('3 variables, all subsets of 12 width-2 cubes',test(3,([c for i,c in enumerate(cs) if m>>i&1] for m in range(1<<len(cs)))))
    rng=Random(20261130); all4=[c for k in range(1,5) for c in width_cubes(4,k)]
    for m in [4,8,12,24]:
        report(f'4 variables, {m} mixed-width clauses, with replacement',test(4,([rng.choice(all4) for _ in range(m)] for _ in range(1000))))
    example=[cube(s) for s in ['00XX','X00X','XX00']]
    r,raw,dist,nonzero,peak,co=signed(4,example)
    print('PATH3 example',r,raw,dist,nonzero,[(show(c,4),v) for c,v in co.items()])
    for n in [20,100,1000,10000]:
        chain=[(0,(1<<i)|(1<<(i+1))) for i in range(n-1)]
        a,b=1,2
        for _ in range(n): a,b=b,a+b
        # number of binary strings of length n with no adjacent ones = F_(n+2)
        expected=a
        t=perf_counter(); r,g,p=dual(n,chain); dt=perf_counter()-t
        assert r==expected,(n,r,expected)
        print('CHAIN',n,'groups',g,'peak',p,'solutions digits',len(str(r)),'seconds',round(dt,6))
        if n==20:
            rs,raw,di,no,pk,_=signed(n,chain); assert r==rs
            print('CHAIN SIGNED',n,raw,di,no,pk)
    # 100 groups of variables with same roles would be independent; instead make a connected path of 20 blocks.
    for bsize in [1,5,50,500]:
        k=20;n=k*bsize; block=[((1<<bsize)-1)<<(i*bsize) for i in range(k)]
        cs=[(0,block[i]|block[i+1]) for i in range(k-1)]
        r,g,p=dual(n,cs)
        # each block either all ones (weight 1), or not (weight 2^bsize-1).
        a,b=1,0;w=(1<<bsize)-1
        for _ in range(k): a,b=(a+b)*w,a
        assert r==a+b
        print('BLOCK CHAIN',n,'m',len(cs),'groups',g,'peak',p,'solution digits',len(str(r)))

    for n in [5,10,15,19]:
        first=[(0,1|(1<<i)) for i in range(1,n)]
        last=[(0,(1<<(n-1))|(1<<i)) for i in range(n-1)]
        r,_,p=dual(n,first); r2,_,p2=dual(n,last)
        assert r==r2==(1<<(n-1))+1
        print('STAR',n,'peak hub first',p,'peak hub last',p2)
    for n,m in [(8,12),(12,20)]:
        pool=width_cubes(n,3)
        rows=test(n,([rng.choice(pool) for _ in range(m)] for _ in range(100)))
        report(f'{n} variables, {m} width-3 clauses, with replacement',rows)

if __name__=='__main__': run()
