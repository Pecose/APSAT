"""Native translation symmetries of forbidden cubes; exact boundary counting.
Python 3, standard library only. A cube is (support mask, pattern of ones).
A detected lift of a boundary unit flip gives a conditional bijection.
"""
from itertools import combinations, product
from collections import defaultdict, Counter
from time import perf_counter

def cubes(n,w):
    for pos in combinations(range(n),w):
        s=sum(1<<i for i in pos)
        for vals in product((0,1),repeat=w):
            yield s,sum(v<<i for i,v in zip(pos,vals))

def put(basis,v):
    while v:
        p=v.bit_length()-1
        if p in basis: v^=basis[p]
        else: basis[p]=v; return

def nullspace(rows,variables):
    """Basis of vectors orthogonal to rows, restricted to variables."""
    b={}
    for r in rows: put(b,r)
    free=variables
    for p in b: free &= ~(1<<p)
    out=[]
    while free:
        v=free&-free;free^=v
        for p in sorted(b):
            if (b[p]&v).bit_count()&1: v|=1<<p
        out.append(v)
    return out

def equations(cs):
    groups=defaultdict(set)
    for s,t in cs: groups[s].add(t)
    rows=[]
    for s,T in groups.items():
        t0=min(T)
        # Each possible symmetry must send t0 to another member of T.
        H=[t^t0 for t in T if all((u^t^t0) in T for u in T)]
        rows.extend(nullspace(H,s))
    return rows

def lifts(n,cs,border):
    """Return mapping of removable individual boundary bits to translation lifts."""
    rows=equations(cs); basis={}
    for v in nullspace(rows,(1<<n)-1):
        p=v&border
        while p:
            j=p.bit_length()-1
            if j in basis: q,w=basis[j];p^=q;v^=w
            else: basis[j]=(p,v);break
    out={}; todo=border
    while todo:
        bit=todo&-todo;todo^=bit;p=bit;v=0
        while p:
            j=p.bit_length()-1
            if j not in basis: break
            q,w=basis[j];p^=q;v^=w
        if not p: out[bit]=v
    return out

def restrict0(cs,bit):
    return sorted({(s&~bit,t) for s,t in cs if not t&bit})

def allowed(n,cs):
    return {x for x in range(1<<n) if all((x&s)!=t for s,t in cs)}

def signatures(A,border):
    c=Counter(x&border for x in A);return c

def mask(s,t,n): return sum(1<<x for x in range(1<<n) if x&s==t)

def translated_mask(A,v,n):
    return sum(1<<(x^v) for x in range(1<<n) if A>>x&1)

def count_tests(n,seqs):
    border=3; bit=1; universe=(1<<(1<<n))-1
    cache={c:mask(*c,n) for c in cubes(n,2)}
    stat=Counter();example=None
    for cs in seqs:
        if not any(s&bit for s,t in cs):continue
        U=0
        for c in cs: U|=cache[c]
        A=universe^U
        counts=[sum((A>>x)&1 for x in range(1<<n) if x&border==b) for b in range(4)]
        independent=counts[0]==counts[1] and counts[2]==counts[3]
        semantic=any(translated_mask(A,v|bit,n)==A for v in range(0,1<<n,4)) if independent else False
        found=lifts(n,cs,border).get(bit)
        stat['active']+=1;stat['independent']+=independent;stat['semantic_translation']+=semantic
        if found is not None:
            stat['detected']+=1;assert independent and semantic
            assert {(s,t^(s&found)) for s,t in cs}==set(cs)
            new=restrict0(cs,bit);B=allowed(n,new)
            assert signatures(B,border)==signatures({x for x in range(1<<n) if A>>x&1},border)
            stat['strict_reduction']+=len(new)<len(cs)
        if independent and not semantic and len(set(counts))>1 and all(counts) and example is None: example=(cs,counts)
    return stat,example

def make_large(k):
    # Boundary a (bit 0) and k arbitrary guards; private x,y (last 2).
    # Pairs a,x flip together; x,y flip together. No enumeration of guard assignments.
    a=1;x=1<<(k+1);y=1<<(k+2)
    cs=[]
    for i in range(1,k+1):
        b=1<<i
        cs.extend([(a|x|b,b),(a|x|b,a|x|b), (x|y|b,b), (x|y|b,x|y|b)])
    return k+3,cs,(1<<(k+1))-1

def run():
    c=list(cubes(3,2)); seq=([c[i] for i in range(len(c)) if j>>i&1] for j in range(1<<len(c)))
    print('3 variables, 4096 formulas, control a present:',count_tests(3,seq),flush=True)
    c=list(cubes(4,2)); seq=(cs for k in range(1,6) for cs in combinations(c,k))
    print('4 variables, 55454 formulas, control a present:',count_tests(4,seq),flush=True)
    for k in (2,10,100,1000):
        n,cs,border=make_large(k); t=perf_counter();L=lifts(n,cs,border); elapsed=perf_counter()-t
        assert L[1]==1|(1<<(k+1))|(1<<(k+2))
        assert {(s,v^(s&L[1])) for s,v in cs}==set(cs)
        after=restrict0(cs,1)
        # Remove a single member of a pair; the obvious syntactic symmetry is destroyed.
        assert 1 not in lifts(n,cs[:-1],border)
        if k==2:
            assert signatures(allowed(n,cs),border)==signatures(allowed(n,after),border)
        print('wide interface',k+1,'variables',n,'clauses',len(cs),'after',len(after),'removed boundary bits',len(L),'elapsed_ms',round(elapsed*1000,3),flush=True)
def global_reduction(n,cs):
    B={}
    for v in nullspace(equations(cs),(1<<n)-1): put(B,v)
    fixed=sum(1<<p for p in B)
    reduced=sorted({(s&~fixed,t) for s,t in cs if not t&fixed})
    return fixed,reduced

def parity_graph(k,edges):
    # Each pair (a_i,x_i) encodes a parity. Forbid both endpoint parities equal to 1.
    cs=[]
    for i,j in edges:
        pi=3<<(2*i);pj=3<<(2*j)
        for u in (1,2):
            for v in (1,2): cs.append((pi|pj,(u<<(2*i))|(v<<(2*j))))
    return cs

def test_global():
    from random import Random
    rng=Random(20261130)
    for k in range(2,7):
        for _ in range(50):
            edges=[(i,j) for i,j in combinations(range(k),2) if rng.randrange(2)]
            cs=parity_graph(k,edges); fixed,r=global_reduction(2*k,cs)
            assert len(allowed(2*k,cs))==len(allowed(2*k,r))
            assert len(allowed(2*k,cs))== (1<<k)*len({x for x in range(1<<k) if all(not (x>>i&1 and x>>j&1) for i,j in edges)})
    print('global random graphs verified',250,flush=True)
    for k in (5,50,500,5000):
        cs=parity_graph(k,[(i,i+1) for i in range(k-1)])
        t=perf_counter();fixed,r=global_reduction(2*k,cs);dt=perf_counter()-t
        assert fixed.bit_count()==k and len(r)==k-1
        assert all(s.bit_count()==2 and t==s for s,t in r)
        a,b=1,2
        for _ in range(k):a,b=b,a+b
        R=a*(1<<k)
        S=len(cs)*(1<<(2*k-4));D=S-(1<<(2*k))+R
        print('parity chain',2*k,'clauses',len(cs),'fixed',fixed.bit_count(),'reduced clauses',len(r),'R digits',len(str(R)),'D digits',len(str(D)),'reduce_ms',round(dt*1000,3),flush=True)
if __name__=='__main__':
    run();test_global()
