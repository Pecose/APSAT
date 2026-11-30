"""Exact small-instance research: numerical boundary equivalence of forbidden cubes.
No dependencies. All sets are explicit only in the small-instance oracle.
"""
from itertools import combinations, product
from collections import defaultdict, Counter
from random import Random
from time import perf_counter

def cubes(n,k):
    for idx in combinations(range(n),k):
        for vals in product('01',repeat=k):
            s=['X']*n
            for i,v in zip(idx,vals): s[i]=v
            yield ''.join(s)

def mask(s):
    return sum(1<<i for i in range(1<<len(s)) if all(c=='X' or int(c)==(i>>(len(s)-1-j)&1) for j,c in enumerate(s)))

def boundary(allowed,n,b):
    stride=1<<(n-b); low=(1<<stride)-1
    return tuple(((allowed>>(i*stride))&low).bit_count() for i in range(1<<b))

def connected(cs,n):
    adj=[set() for _ in range(n)]
    for c in cs:
        pos=[i for i,v in enumerate(c) if v!='X']
        for i in pos: adj[i].update(pos)
    seen={0}; stack=[0]
    while stack:
        for j in adj[stack.pop()]-seen: seen.add(j); stack.append(j)
    return len(seen)==n

def irredundant(ms):
    return all(any((v>>i&1) and all(not (w>>i&1) for j,w in enumerate(ms) if j!=k) for i in range(16)) for k,v in enumerate(ms))

def pair_signature(ms):
    from itertools import permutations
    return min(tuple(ms[i].bit_count() for i in p)+tuple((ms[i]&ms[j]).bit_count() for i,j in combinations(p,2)) for p in permutations(range(len(ms))))

def exhaustive3():
    cs=list(cubes(3,2)); ms=list(map(mask,cs)); groups=defaultdict(set); pairs=defaultdict(dict)
    for select in range(1<<len(cs)):
        selected=[i for i in range(len(cs)) if select>>i&1]; u=0
        for i in selected: u|=ms[i]
        a=255^u; groups[boundary(a,3,1)].add(a)
        if 2<=len(selected)<=4:
            sig=pair_signature([ms[i] for i in selected]); pairs[sig].setdefault(a.bit_count(),tuple(cs[i] for i in selected))
    print('3v: formulas',1<<len(cs),'distinct allowed sets',len(set.union(*groups.values())), 'boundary signatures',len(groups),'signatures with distinct sets',sum(len(v)>1 for v in groups.values()),'largest class',max(map(len,groups.values())))
    print('pair signatures (2-4 clauses)',len(pairs),'ambiguous',sum(len(v)>1 for v in pairs.values()))
    print('example pair collision',next((v for v in pairs.values() if len(v)>1),None))

def exhaustive4():
    cs=list(cubes(4,2)); ms=list(map(mask,cs)); groups=defaultdict(set); qualified=defaultdict(dict); totals=Counter(); counts=Counter()
    for k in range(1,6):
        for inds in combinations(range(len(cs)),k):
            u=0
            for i in inds: u|=ms[i]
            a=65535^u; sig=boundary(a,4,2); groups[sig].add(a); totals[k]+=1
            if min(sig)>0 and sig[0]*sig[3]==sig[1]*sig[2] and connected([cs[i] for i in inds],4) and irredundant([ms[i] for i in inds]):
                counts[k]+=1
                qualified[sig].setdefault(a,tuple(cs[i] for i in inds))
    print('4v width2: formulas by clause count',dict(totals),'total',sum(totals.values()),'distinct allowed sets',len(set.union(*groups.values())),'boundary signatures',len(groups),'ambiguous signatures',sum(len(v)>1 for v in groups.values()))
    print('positive rank-one, connected, irredundant by clause count',dict(counts),'signatures',len(qualified))
    for sig,examples in sorted(qualified.items()):
        if len(examples)>1 and len(set(sig))>1:
            items=list(examples.items()); hit=next(((a,c,b,d) for a,c in items for b,d in items if len(c)!=len(d)),None)
            if hit and sig[0]!=sig[1] and sig[0]!=sig[2]:
                print('rank-one example signature',sig,'examples',hit); break
    else:
        for sig,examples in sorted(qualified.items()):
            if len(examples)>1 and len(set(sig))>1:
                print('rank-one example signature',sig,'examples',list(examples.items())[:2]); break
    aa=['00XX','0X0X','X00X']; bb=['00XX','0X0X','0XX0']
    ma=list(map(mask,aa)); mb=list(map(mask,bb))
    assert pair_signature(ma)==pair_signature(mb)
    ua=ma[0]|ma[1]|ma[2]; ub=mb[0]|mb[1]|mb[2]
    assert ua.bit_count()!=ub.bit_count()
    print('4v pair collision',aa,bb,'union sizes',ua.bit_count(),ub.bit_count())
    return qualified

def chain(sig,k):
    a,b=1,1
    for _ in range(k): a,b=a*sig[0]+b*sig[2],a*sig[1]+b*sig[3]
    return a+b

def verify_chain(cs,sig):
    for k in range(1,5):
        n=3*k+1
        full=[]
        for j in range(k):
            pos=[j,j+1,k+1+2*j,k+2+2*j]
            for c in cs:
                s=['X']*n
                for i,v in zip(pos,c): s[i]=v
                full.append(mask(''.join(s)))
        u=0
        for m in full:u|=m
        ref=(1<<n)-u.bit_count()
        assert ref==chain(sig,k),(cs,k,ref,chain(sig,k))
        print('chain brute',k,'variables',n,'solutions',ref)

def contexts(a,b):
    ext=[c[:2]+"XX"+c[2:] for k in (1,2,3) for c in cubes(3,k)]
    am=0; bm=0
    for c in a: am|=mask(c+"X")
    for c in b: bm|=mask(c+"X")
    em=list(map(mask,ext)); rng=Random(20261130); different=0
    for _ in range(2000):
        u=0
        for m in rng.choices(em,k=rng.randrange(0,15)): u|=m
        left=32-(am|u).bit_count(); right=32-(bm|u).bit_count()
        assert left==right
        different+=((am|u)!=(bm|u))
    print('external contexts verified',2000,'different actual solution sets',different)

if __name__=='__main__':
    exhaustive3(); q=exhaustive4()
    for sig,ex in sorted(q.items()):
        if len(ex)>1 and sig==(1,1,2,2):
            cs=next(iter(ex.values())); print('chosen',sig,cs)
            replacement=('XXX0','0X0X')
            r=0
            for c in replacement:r|=mask(c)
            assert boundary(65535^r,4,2)==sig
            print('replacement',replacement,'allowed set differs',(65535^r)!=next(iter(ex)))
            contexts(cs,replacement)
            verify_chain(cs,sig)
            trace=sig[0]+sig[3]; total=sum(sig)
            for k in [1,10,100,1000,3333]:
                t=perf_counter(); count=chain(sig,k); assert count==total*trace**(k-1)
                n=3*k+1; S=k*len(cs)*(1<<(n-2)); D=S-(1<<n)+count
                print('chain',k,'variables',n,'clauses',k*len(cs),'solution digits',len(str(count)),'duplicate digits',len(str(D)),'seconds',round(perf_counter()-t,6))
            break
