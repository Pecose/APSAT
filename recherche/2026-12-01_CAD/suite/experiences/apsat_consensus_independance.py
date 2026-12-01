"""Tests APSAT: independence of projection/consensus and two-coordinate commutation.
Exhaustive bitsets/assignments are oracles, not polynomial algorithms.
Python 3 standard library. Run without options; JSON written alongside.
"""
from itertools import product, combinations
from collections import Counter
from random import Random
from pathlib import Path
import json
SEED=2026120104
rng=Random(SEED)

def masks(cubes,n):
    universe=(1<<(1<<n))-1
    ones=[sum(1<<x for x in range(1<<n) if (x>>i)&1) for i in range(n)]
    result=[]
    for c in cubes:
        assert len(c)==n
        a=universe
        for i,b in enumerate(c):
            if b=='1': a &= ones[i]
            elif b=='0': a &= universe ^ ones[i]
            else: assert b=='X'
        result.append(a)
    return result

def union(a):
    u=0
    for z in a: u|=z
    return u

def S(a):return sum(z.bit_count() for z in a)
def D(a):return S(a)-union(a).bit_count()
def random_cubes(n,j):
    m=rng.randrange(0,19)
    cs=[]
    for _ in range(m):
        if cs and rng.random()<.13: cs.append(rng.choice(cs));continue
        k=rng.randrange(n+1) if j%4==0 else rng.randrange(1,n+1)
        c=['X']*n
        for i in rng.sample(range(n),k):
            c[i]='0' if j%4==1 else ('1' if j%4==2 else rng.choice('01'))
        cs.append(''.join(c))
    return cs

def projection(cubes,n,i):
    p=masks([c[:i]+c[i+1:] for c in cubes],n-1)
    a=[p[j] for j,c in enumerate(cubes) if c[i]=='0']
    b=[p[j] for j,c in enumerate(cubes) if c[i]=='1']
    f=[p[j] for j,c in enumerate(cubes) if c[i]=='X']
    cross=[x&y for x in a for y in b if x&y]
    return p,f+cross,S(cross)

def embed(F,G,n):
    cs=['00'+c for c in F]+['01'+'X'*n]+['11'+c for c in G]
    df,dg=D(masks(F,n)),D(masks(G,n)); sg=S(masks(G,n))
    p,c,w=projection(cs,n+2,0)
    original=D(masks(cs,n+2))
    assert w==sg and D(p)==df+sg and D(c)==dg
    assert original==df+dg==D(p)+D(c)-w
    # Remove G cubes from the projected list, because the 1X...X cube absorbs them.
    normalized=masks(['0'+z for z in F]+['1'+'X'*n],n+1)
    assert union(normalized)==union(p) and D(normalized)==df
    assert union(c)&~union(p)==0
    return dict(D_F=df,D_G=dg,D_P=D(p),D_C=D(c),W=w,D_original=original)

def four(a,b,c,d):
    # rows: x=0,1; columns: y=0,1. E=OR; A=AND.
    ea=(a&b)|(c&d) # E_x A_y
    ae=(a|c)&(b|d) # A_y E_x
    ea2=(a&c)|(b&d) # E_y A_x
    ae2=(a|b)&(c|d) # A_x E_y
    checker=int((a,d,b,c)==(1,1,0,0) or (a,d,b,c)==(0,0,1,1))
    assert ae-ea==ae2-ea2==checker
    assert ea+ae2==ea2+ae
    v=a+b+c+d
    both_or=a|b|c|d;both_and=a&b&c&d
    assert both_or+both_and+ea+ae2==v
    mixed=sorted([ea,ae2],reverse=True)
    assert [both_or,*mixed,both_and]==[int(v>=r) for r in range(1,5)]
    return checker, v, ea, ae2

def fibers(u,n,i,j):
    other=[k for k in range(n) if k not in (i,j)]
    for z in range(1<<(n-2)):
        base=sum(((z>>k)&1)<<v for k,v in enumerate(other))
        yield tuple((u>>x)&1 for x in (base,base|(1<<j),base|(1<<i),base|(1<<i)|(1<<j)))

def main():
    rows=[]
    for bits in product((0,1),repeat=4):four(*bits)
    for n in (4,5,6,8,10):
        tally=Counter()
        for trial in range(300):
            f=random_cubes(n,trial);g=random_cubes(n,trial+1)
            result=embed(f,g,n);tally['independent_embeddings']+=1
            tally['both_positive']+=result['D_F']>0 and result['D_G']>0
            # Test all coordinate pairs of the base instance.
            u=union(masks(f,n))
            for i,j in combinations(range(n),2):
                cc=0
                for bits in fibers(u,n,i,j):
                    check,_,_,_=four(*bits);cc+=check;tally['faces']+=1
                tally['coordinate_pairs']+=1
                tally['checkerboard_faces']+=cc
                tally['pairs_with_defect']+=cc>0
            # Universal gadget: f'(x,y,z)=(x=y) OR ((x,y)=(0,1) AND f(z)).
            ext=['00'+'X'*n,'11'+'X'*n]+['01'+c for c in f]
            u2=union(masks(ext,n+2));v=0; mixed=0
            for bits in fibers(u2,n+2,0,1):
                check,_,a,b=four(*bits);v+=check;mixed+=a+b
                assert any(bits) and not all(bits)
            r=(1<<n)-u.bit_count()
            assert v==r and mixed==2*(1<<n)-r
            tally['checkerboard_reductions']+=1
        rows.append(dict(n=n,benchmarks=300,**tally))
    A=['00XX','0X0X','X00X']; B=['00XX','0X0X','0XX0']
    examples=[dict(F=f,G=g,**embed(a,b,4)) for f,a in [('A',A),('B',B)] for g,b in [('A',A),('B',B)]]
    report=dict(seed=SEED,truth_tables=16,rows=rows,totals=dict(sum((Counter({k:v for k,v in r.items() if k!='n'}) for r in rows),Counter())),examples=examples,errors=0)
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
