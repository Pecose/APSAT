"""APSAT: exact symmetric edge accounting and a single-edge counting reduction.
Standard library only. The exhaustive truth table is an oracle, not a polynomial solver.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb, factorial, lcm, prod
from random import Random
from pathlib import Path
import json

SEED = 202612010240
rng = Random(SEED)

def random_cube(n, width):
    c = ['X'] * n
    for i in rng.sample(range(n), width):
        c[i] = rng.choice('01')
    return ''.join(c)

def masks(n, cubes):
    out = []
    for c in cubes:
        a = b = 0
        for i, v in enumerate(c):
            if v != 'X':
                a |= 1 << i
                b |= int(v) << i
        out.append(sum(1 << x for x in range(1 << n) if x & a == b))
    return out

def rank_gf2(vectors):
    basis = {}
    for v in vectors:
        while v:
            p = v.bit_length() - 1
            if p in basis:
                v ^= basis[p]
            else:
                basis[p] = v
                break
    return len(basis)

def analyze(n, cubes):
    ms = masks(n, cubes)
    m = len(ms)
    hist = Counter()
    patterns = set()
    edge_counts = Counter()
    for x in range(1 << n):
        active = tuple(i for i, v in enumerate(ms) if v >> x & 1)
        t = len(active)
        hist[t] += 1
        patterns.add(active)
        for i, j in combinations(active, 2):
            edge_counts[i, j, t] += 1
    S = sum(v.bit_count() for v in ms)
    U = 0
    for v in ms:
        U |= v
    D = S - U.bit_count()
    P = sum((a & b).bit_count() for a, b in combinations(ms, 2))
    B = lcm(*range(1, m + 1)) if m else 1
    edge_credit = Counter()
    edge_raw = Counter()
    for (i, j, t), h in edge_counts.items():
        edge_credit[i, j] += h * 2 * (B // t)
        edge_raw[i, j] += h
    assert sum(edge_raw.values()) == P
    assert sum(edge_credit.values()) == D * B
    assert all(0 < v <= edge_raw[e] * B for e, v in edge_credit.items())
    assert sum(hist[t] * max(0, t-1) for t in hist) == D
    assert sum(hist[t] * comb(t,2) for t in hist) == P
    # Independently calculate ranks of vertex incidence and triangle boundary
    # for each distinct set of active clause labels, over GF(2).
    for active in patterns:
        edges = list(combinations(active, 2))
        r1 = rank_gf2((1 << i) | (1 << j) for i, j in edges)
        assert r1 == max(0, len(active)-1)
        index = {e:i for i,e in enumerate(edges)}
        r2 = rank_gf2(sum(1 << index[e] for e in combinations(tr,2))
                      for tr in combinations(active,3))
        assert r1 + r2 == len(edges)
    return hist, dict(credits={e:Fraction(v,B) for e,v in edge_credit.items()},
                      D=D,P=P,S=S,R=(1 << n)-U.bit_count(),patterns=len(patterns),
                      pair_count=len(edge_credit), fractional=sum(v % B != 0 for v in edge_credit.values()))

def recover_h0(m, query):
    # F(z)=sum h_t/(z+t); Q(z)=prod(z+t); P(z)=F(z)Q(z).
    # P has degree <=m. Lagrange interpolation at 0 gives h_0=P(0)/m!.
    zs = list(range(2, m+3))
    val = Fraction(0)
    for z in zs:
        p = query(z) * prod(z+t for t in range(m+1))
        l = prod(Fraction(-w,z-w) for w in zs if w != z)
        val += p*l
    return val/factorial(m)

def anchors(n, cubes, k):
    # Distinct anchors and distinct extra cubes. All original cubes are free
    # on the added coordinates. The two anchor cubes intersect on a face
    # fixing every added coordinate to zero.
    m = len(cubes)
    aux = m + 2
    a = 'X'*n + '0X' + '0'*m
    b = 'X'*n + 'X0' + '0'*m
    extras = ['X'*(n+2+i)+'0'+'X'*(m-i-1) for i in range(k)]
    return [c+'X'*aux for c in cubes]+[a,b]+extras

def direct_anchor_query(n, cubes, k):
    m = len(cubes)
    ms = masks(n+m+2, anchors(n,cubes,k))
    a,b = ms[m:m+2]
    inter = a & b
    f = Fraction(0)
    while inter:
        low = inter & -inter
        x = low.bit_length()-1
        t = sum(v >> x & 1 for v in ms)
        f += Fraction(1,t)
        inter ^= low
    return f

def main():
    rows = []
    for n in (4,5,6,8,10):
        counts = Counter()
        for _ in range(300):
            m = rng.randint(2,15)
            cs = [random_cube(n,rng.randint(1,n)) for _ in range(m)]
            if rng.random() < .25:
                cs[-1] = cs[0]
            hist,r = analyze(n,cs)
            counts.update(tests=1,assignments=1<<n,patterns=r['patterns'],
                          nonempty_pairs=r['pair_count'],fractional_pairs=r['fractional'],
                          unsat=int(r['R']==0))
        rows.append(dict(n=n,**counts))
    # Reduction via exact interpolation. Histograms evaluated by oracle.
    # Direct graph/cube construction checked separately on smaller cases.
    red = Counter()
    for n in (4,5,6,8,10,12):
        for _ in range(35):
            m = rng.randint(2,12)
            cs = [random_cube(n,rng.randint(1,n)) for _ in range(m)]
            ms = masks(n,cs)
            h = Counter(sum(v>>x&1 for v in ms) for x in range(1<<n))
            result = recover_h0(m, lambda z: sum(Fraction(c,z+t) for t,c in h.items()))
            assert result == h[0]
            red.update(tests=1,queries=m+1,unsat=int(h[0]==0))
    for n in (4,5,6):
        for _ in range(12):
            m = rng.randint(2,5)
            cs = [random_cube(n,rng.randint(1,n)) for _ in range(m)]
            ms = masks(n,cs)
            h = Counter(sum(v>>x&1 for v in ms) for x in range(1<<n))
            def query(z):
                r = direct_anchor_query(n,cs,z-2)
                assert r == sum(Fraction(c,z+t) for t,c in h.items())
                return r
            assert recover_h0(m,query) == h[0]
            red.update(direct_tests=1,direct_queries=m+1)
    cs=['0XXXX','X0XXX','XX0XX','XXX0X']
    h,r=analyze(5,cs)
    # Every triple has points absent from the fourth clause, so any global
    # triangle basis must select all four; on the common intersection rank=3.
    ms=masks(5,cs)
    triples=[]
    for tr in combinations(range(4),3):
        a=ms[tr[0]]&ms[tr[1]]&ms[tr[2]]
        other=next(i for i in range(4) if i not in tr)
        triples.append({'triple':tr,'exclusive':(a&~ms[other]).bit_count(),'weight':a.bit_count()})
    example=dict(cubes=cs,hist=dict(h),D=r['D'],P=r['P'],R=r['R'],
                 credits={str(e):str(v) for e,v in r['credits'].items()},triples=triples)
    out={'seed':SEED,'rows':rows,'reduction':dict(red),'example':example,
         'note':'All counting in tests is exhaustive or based on exhaustive histograms; no polynomial algorithm claimed.'}
    path=Path(__file__).with_suffix('.json')
    path.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
