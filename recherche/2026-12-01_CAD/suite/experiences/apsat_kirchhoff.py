from itertools import combinations, product
from fractions import Fraction as F
from random import Random
from math import isqrt
from collections import Counter
import json
from pathlib import Path

def intersection(cs):
    n=len(cs[0]); out=[]
    for i in range(n):
        a={c[i] for c in cs}-{'X'}
        if len(a)>1:return F(0)
        out.append(next(iter(a),'X'))
    return F(1,2**sum(x!='X' for x in out))

def check(cs):
    m=len(cs); p=[intersection([c]) for c in cs]
    blocks=list(range(m)); bad=False
    def root(i):
        while blocks[i]!=i:i=blocks[i]
        return i
    for i,j in combinations(range(m),2):
        v=intersection([cs[i],cs[j]])
        if v>p[i]*p[j]:bad=True
        if not v:blocks[root(i)]=root(j)
    if bad:return 'positive'
    for i,j in combinations(range(m),2):
        if root(i)==root(j) and intersection([cs[i],cs[j]]):return 'nontransitive'
    # all principal minors of block Gram candidate, expressed exactly by block structure
    for k in range(1,m+1):
        for s in combinations(range(m),k):
            v=F(1)
            if len({root(i) for i in s})<k:v=F(0)
            else:
                for i in s:v*=p[i]
            assert intersection([cs[i] for i in s])==v
    return 'gram'

def det(a):
    a=[list(map(F,r)) for r in a]; d=F(1)
    for i in range(len(a)):
        k=next((k for k in range(i,len(a)) if a[k][i]),None)
        if k is None:return F(0)
        if k!=i:a[k],a[i]=a[i],a[k];d=-d
        q=a[i][i];d*=q
        for k in range(i+1,len(a)):
            r=a[k][i]/q
            for j in range(i+1,len(a)):a[k][j]-=r*a[i][j]
    return d

def real_candidates(cs):
    # Normalize row i by p_i. All 2x2 off-diagonal products must be nonzero.
    p=[intersection([c]) for c in cs]; m=len(cs); assert m==4
    from math import prod
    q={s:intersection([cs[i] for i in s])/prod(p[i] for i in s) for k in range(2,5) for s in combinations(range(m),k)}
    s={ij:1-q[ij] for ij in combinations(range(m),2)}
    if not all(s.values()):return None
    # diagonal similarity normalizes K[0,i]=1, K[i,0]=s[0,i].
    choices=[]
    for i,j in combinations(range(1,m),2):
        # z=K[0,i] K[i,j] K[j,0], w=K[0,j] K[j,i] K[i,0]
        v=q[0,i,j]-1+s[0,i]+s[0,j]+s[i,j]
        w=s[0,i]*s[0,j]*s[i,j]; disc=v*v-4*w
        if disc<0:return {'reason':'negative discriminant','q':q,'s':s,'disc':disc}
        a,b=isqrt(disc.numerator),isqrt(disc.denominator)
        if a*a!=disc.numerator or b*b!=disc.denominator:return None
        roots=sorted({(v+F(a,b))/2,(v-F(a,b))/2})
        choices.append([(i,j,z/s[0,j],s[i,j]*s[0,j]/z) for z in roots])
    candidates=[]
    for opt in product(*choices):
        a=[[F(int(i==j)) for j in range(m)] for i in range(m)]
        for i in range(1,m):a[0][i]=1;a[i][0]=s[0,i]
        for i,j,v,w in opt:a[i][j]=v;a[j][i]=w
        t=det([[a[i][j] for j in (1,2,3)] for i in (1,2,3)])
        d=det(a)
        candidates.append((t,d))
    if (q[1,2,3],q[0,1,2,3]) not in candidates:
        return {'reason':'all real candidates exhausted','q':q,'s':s,'candidates':candidates}
    return False

def main():
    rng=Random(20261201); rows=[]
    for n in (4,5,6,8,10):
        stats=Counter()
        for t in range(1000):
            m=rng.randint(2,8); cs=[]
            for i in range(m):
                k=rng.randrange(1,n+1)
                c=['X']*n
                for j in rng.sample(range(n),k):c[j]=rng.choice('01')
                cs.append(''.join(c))
            stats[check(cs)]+=1
        rows.append(dict(n=n,**stats))
    witness=None
    # monotone cubes: no incompatible clauses at all; common variable ensures s_ij nonzero.
    for n in (4,5,6):
        cs=['1'+''.join(s) for s in product('1X',repeat=n-1)]
        for family in combinations(cs,4):
            result=real_candidates(family)
            if result:
                witness=(family,result);break
        if witness:break
    antichain=None
    for n in (5,6,7):
        for k in range(2,n):
            cs=['1'+''.join('1' if i in a else 'X' for i in range(n-1)) for a in combinations(range(n-1),k-1)]
            for family in combinations(cs,4):
                result=real_candidates(family)
                if result:
                    antichain=(family,result);break
            if antichain:break
        if antichain:break
    assert antichain
    family=antichain[0]
    multiplicities=Counter(sum(all(a=='X' or a==b for a,b in zip(c,x)) for c in family) for x in product('01',repeat=len(family[0])))
    duplicates=sum(max(t-1,0)*v for t,v in multiplicities.items())
    print(rows);print(witness);print(antichain, multiplicities, duplicates)
    def conv(x):
        if isinstance(x,dict):return {str(k):conv(v) for k,v in x.items()}
        if isinstance(x,(list,tuple)):return [conv(v) for v in x]
        if isinstance(x,F):return str(x)
        return x
    report={'seed':20261201,'rows':rows,'real_witness':conv(witness),'antichain_witness':conv(antichain),'antichain_multiplicities':dict(multiplicities),'antichain_duplicates':duplicates}
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
