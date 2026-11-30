"""Exact duplicate counting by moments of forbidden-cube multiplicity."""
from collections import Counter
from itertools import combinations, product
from fractions import Fraction
from math import comb
from random import Random
from statistics import mean
from time import perf_counter

def cubes(n,k):
    for pos in combinations(range(n),k):
        for values in product((0,1),repeat=k):
            yield tuple(sum(1<<i for i,v in zip(pos,values) if v==b) for b in (0,1))

def oracle(n,cs):
    return Counter(sum((x&z)==0 and (x&o)==o for z,o in cs) for x in range(1<<n))

def moments(n,cs,L):
    """Binomial moments by compatible subsets of distinct cubes; group repetitions."""
    groups=list(Counter(cs).items()); B=[1<<n]+[0]*L; visits=0
    def visit(start,z,o,poly,d):
        nonlocal visits
        for i in range(start,len(groups)):
            (a,b),w=groups[i]; zz,oo=z|a,o|b
            if zz&oo: continue
            q=[0]*(L+1)
            for j in range(d,L):
                if poly[j]:
                    for h in range(1,min(w,L-j)+1):q[j+h]+=poly[j]*comb(w,h)
            visits+=1; weight=1<<(n-(zz|oo).bit_count())
            for j in range(d+1,L+1):B[j]+=q[j]*weight
            if d+1<L:visit(i+1,zz,oo,q,d+1)
    if L:visit(0,0,0,[1]+[0]*L,0)
    return ordinary(B),visits

def ordinary(B):
    P=[B[0]]; coeff=[1]
    for j in range(1,len(B)):
        q=[0]*(j+1)
        for i,v in enumerate(coeff):q[i]+=i*v;q[i+1]+=(i+1)*v
        coeff=q;P.append(sum(a*b for a,b in zip(coeff,B)))
    return P

def solve(A,b):
    n=len(b); M=[[Fraction(x) for x in row]+[Fraction(y)] for row,y in zip(A,b)]
    for i in range(n):
        p=next((j for j in range(i,n) if M[j][i]),None)
        if p is None:return None
        M[i],M[p]=M[p],M[i];q=M[i][i];M[i]=[x/q for x in M[i]]
        for j in range(n):
            if j!=i and M[j][i]:
                q=M[j][i];M[j]=[a-q*b for a,b in zip(M[j],M[i])]
    return [row[-1] for row in M]

def certify(P,k):
    """Recover union cardinality if positive multiplicity support has k points.
    Use P[1]..P[2*k+1]; certify by sum t*q(t)^2=0, no root finding."""
    a=solve([[P[i+j+1] for j in range(k)] for i in range(k)],[-P[i+k+1] for i in range(k)])
    if a is None:return None
    q=a+[Fraction(1)]
    residual=sum(a*b*P[i+j+1] for i,a in enumerate(q) for j,b in enumerate(q))
    assert residual>=0
    if residual or not q[0]:return None
    U=-sum(q[j]*P[j] for j in range(1,k+1))/q[0]
    assert U.denominator==1 and 0<=U<=P[0]
    return int(U)

def adaptive(P,K):
    if P[1]==0:return 0,0
    for k in range(1,K+1):
        U=certify(P,k)
        if U is not None:return k,U
    return None,None

def check(n,cs,K=3):
    H=oracle(n,cs);P,v=moments(n,cs,2*K+1)
    assert P==[sum(N*t**j for t,N in H.items()) for j in range(len(P))]
    k,U=adaptive(P,K);truek=sum(t>0 for t in H)
    assert k==(truek if truek<=K else None)
    if k is not None:assert U==(1<<n)-H[0]
    return truek,v

def run():
    pool=list(cubes(3,2));H=Counter();start=perf_counter()
    for mask in range(1<<len(pool)):
        k,v=check(3,[c for i,c in enumerate(pool) if mask>>i&1]);H[k]+=1
    print('exhaustive 3v',dict(sorted(H.items())),'seconds',round(perf_counter()-start,3),flush=True)
    pool=list(cubes(4,3));rng=Random(20261130)
    for m in (4,8,12,24):
        H=Counter();vis=[];start=perf_counter()
        for _ in range(500):
            k,v=check(4,rng.choices(pool,k=m));H[k]+=1;vis.append(v)
        print('random 4v width3',m,'N',sum(H.values()),'levels',dict(sorted(H.items())),'certified <=3',sum(v for k,v in H.items() if k<=3),'mean visits',round(mean(vis),2),'seconds',round(perf_counter()-start,3),flush=True)
    for n in (4,10000):
        cs=[(0,1),(0,2),(0,4)]*1000;start=perf_counter()
        P,v=moments(n,cs,7);k,U=adaptive(P,3);assert k==3 and U==7*(1<<(n-3))
        print('repeated 3-event example',n,'m',len(cs),'levels',k,'visits',v,'D digits',len(str(P[1]-U)),'ms',round((perf_counter()-start)*1000,3),flush=True)
    for n in (4,8,16,32,64):
        B=[comb(n,j)*(1<<(n-j)) if j<=n else 0 for j in range(8)]
        k,U=adaptive(ordinary(B),3);assert k is None
        print('adversarial independent single-bit cubes',n,'positive levels',n,'certified <=3',k,flush=True)
    for leaves in (10,30,100):
        n=leaves+1;cs=[]
        for i in range(1,n):cs.extend([(1<<i,1),(0,1|(1<<i))])
        start=perf_counter();P,v=moments(n,cs,3);k,U=adaptive(P,1);assert k==1 and U==(1<<leaves)
        print('connected star moment solver',n,'m',len(cs),'levels',k,'visits',v,'ms',round((perf_counter()-start)*1000,3),flush=True)
def stress():
    # A non-mergeable partition of a 3-dimensional cube, repeated on
    # disjoint triples of leaves with a shared hub fixed to one.
    partition=['000','01X','111','1X0','X01']
    for blocks in (5,20,40):
        n=3*blocks+1;cs=[]
        for i in range(blocks):
            for pat in partition:
                z=sum(1<<(1+3*i+j) for j,c in enumerate(pat) if c=='0')
                o=1|sum(1<<(1+3*i+j) for j,c in enumerate(pat) if c=='1')
                cs.append((z,o))
        assert len(set(cs))==len(cs)
        assert not any((z|o)==(a|b) and (o^b).bit_count()==1 for (z,o),(a,b) in combinations(cs,2))
        start=perf_counter();P,v=moments(n,cs,3);k,U=adaptive(P,1)
        assert k==1 and U==1<<(n-1) and P[1]-U==(blocks-1)*(1<<(n-1))
        print('blocked partition star',n,'m',len(cs),'levels',k,'visits',v,'ms',round((perf_counter()-start)*1000,3),flush=True)
    # Equal moments through degree q, different union sizes. Full cubes repeated.
    for q in (2,3,5,7):
        cs=[]
        for parity in (0,1):
            levels=[t for t in range(q+2) if t%2==parity for _ in range(comb(q+1,t))]
            assert len(levels)==1<<q
            cs.append([(((1<<q)-1)^x,x) for x,t in enumerate(levels) for _ in range(t)])
        A=oracle(q,cs[0]);B=oracle(q,cs[1]);PA=[sum(N*t**j for t,N in A.items()) for j in range(q+1)];PB=[sum(N*t**j for t,N in B.items()) for j in range(q+1)]
        assert PA==PB and A[0]!=B[0]
        print('moment collision',q,'moments',PA,'union', (1<<q)-A[0],(1<<q)-B[0],flush=True)
if __name__=='__main__':run();stress()
