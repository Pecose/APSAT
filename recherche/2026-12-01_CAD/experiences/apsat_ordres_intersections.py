from itertools import combinations
from math import comb

def make(k, parity):
    m=k+1
    cols=[s for s in range(1<<m) if s.bit_count()%2==parity]
    return len(cols), [sum(1<<j for j,s in enumerate(cols) if s>>i&1) for i in range(m)]

def weights(n, rows):
    unions=[0]*(1<<len(rows))
    for s in range(1,len(unions)):
        bit=s&-s
        unions[s]=unions[s^bit]|rows[bit.bit_length()-1]
    return [1<<(n-u.bit_count()) for u in unions]

def duplicate_weight(w):
    raw=sum(w[1<<i] for i in range((len(w)-1).bit_length()))
    covered=sum((-1)**(s.bit_count()+1)*w[s] for s in range(1,len(w)))
    return raw-covered

def brute(n, rows):
    return sum(max(0,sum((x&r)==0 for r in rows)-1) for x in range(1<<n))

if __name__=='__main__':
    for k in range(2,11):
        n,a=make(k,0); _,b=make(k,1)
        wa,wb=weights(n,a),weights(n,b)
        assert wa[:-1]==wb[:-1] and wa[-1]==2 and wb[-1]==1
        da,db=duplicate_weight(wa),duplicate_weight(wb)
        assert da-db==(-1)**(k+1)
        assert len(set(a))==len(a) and len(set(b))==len(b)
        assert all(r.bit_count()==1<<(k-1) for r in a+b)
        if n<=16:
            assert (da,db)==(brute(n,a),brute(n,b))
        print(f'k={k:2} m={k+1:2} n={n:4} matching={len(wa)-2:4} last={wa[-1]}/{wb[-1]} D_delta={da-db:+d} brute={n<=16}')
        if k<=4: print('   D:',da,db)

# A cube is (mask of fixed variables, mask of variables fixed to 1).
def direct(n, cubes, ids):
    mask=ones=0
    for i in ids:
        a,b=cubes[i]
        if (ones^b)&mask&a: return 0
        mask|=a; ones|=b
    return 1<<(n-mask.bit_count())

def table3(n, cubes):
    return {s:direct(n,cubes,s) for k in (1,2,3) for s in combinations(range(len(cubes)),k)}

def from_table3(n, w, ids):
    if not ids: return 1<<n
    if any(w[p]==0 for p in combinations(ids,2)): return 0
    def size(*indices): return n-(w[tuple(sorted(indices))].bit_length()-1)
    widths={i:size(i) for i in ids}
    def shared(i,j): return widths[i]+widths[j]-size(i,j)
    def shared3(i,j,k):
        return widths[i]+widths[j]+widths[k]-size(i,j)-size(i,k)-size(j,k)+size(i,j,k)
    count=0
    for pos,i in enumerate(ids):
        # S_i has at most three elements. Sets S_i intersect S_j have known sizes and pair overlaps.
        prev=[j for j in ids[:pos] if shared(i,j)]
        if not prev: count+=widths[i]; continue
        if any(shared(i,j)==widths[i] for j in prev): continue
        pairs=[j for j in prev if shared(i,j)==2]
        if pairs:
            p=pairs[0]
            # Different 2-subsets cover all 3; a singleton outside p also covers all 3.
            union=3 if any(shared3(i,p,j)<shared(i,j) for j in prev if j!=p) else 2
        else:
            reps=[]
            for j in prev:
                if not any(shared3(i,j,k)==1 for k in reps): reps.append(j)
            union=len(reps)
        assert 0<=union<=widths[i]
        count+=widths[i]-union
    return 1<<(n-count)

def verify3():
    import random
    rng=random.Random(20261201)
    all_cubes=[(sum(1<<i for i in ids),sum(v<<i for i,v in zip(ids,vals))) for ids in combinations(range(3),2) for vals in __import__('itertools').product((0,1),repeat=2)]
    sets=[(3,all_cubes)]
    for _ in range(200):
        n=8; cubes=[]
        for j in range(10):
            ids=rng.sample(range(n),rng.randint(1,3)); mask=sum(1<<i for i in ids)
            # half monotone, half signed, for substantial compatible cases
            ones=0 if _%2==0 else rng.getrandbits(n)&mask
            cubes.append((mask,ones))
        sets.append((n,cubes))
    total=compatible=high=0
    for n,cubes in sets:
        w=table3(n,cubes)
        for k in range(len(cubes)+1):
            for ids in combinations(range(len(cubes)),k):
                got=from_table3(n,w,ids); want=direct(n,cubes,ids)
                assert got==want,(n,cubes,ids,got,want)
                total+=1; compatible+=bool(want); high+=bool(want) and k>=4
    print('width<=3:',len(sets),'tables;',total,'subsets;',compatible,'nonempty intersections;',high,'nonempty order>=4')

if __name__=='__main__': verify3()
