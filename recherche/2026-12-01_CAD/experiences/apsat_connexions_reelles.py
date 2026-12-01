from itertools import combinations
from collections import Counter
from random import Random
from math import comb
import json
from pathlib import Path

SEED=20261201
rng=Random(SEED)

def cube_mask(c):
    n=len(c); s=0
    for x in range(1<<n):
        if all(v=='X' or int(v)==((x>>(n-1-i))&1) for i,v in enumerate(c)):
            s |= 1<<x
    return s

def cube(n,k):
    c=['X']*n
    for i in rng.sample(range(n),k): c[i]=rng.choice('01')
    return ''.join(c)

def analyze(n,cs):
    a=[cube_mask(c) for c in cs]; m=len(a)
    t=[sum((v>>x)&1 for v in a) for x in range(1<<n)]
    D=sum(max(v-1,0) for v in t)
    S=sum(t); B2=sum(comb(v,2) for v in t); B3=sum(comb(v,3) for v in t)
    real=0; excess=0; types=Counter(); potential=0; mixed_weight=0
    for i in range(m):
        between=0
        for j in range(i+1,m):
            p=a[i]&a[j]
            w=p.bit_count(); kept=(p&~between).bit_count()
            real+=kept; excess+=w-kept
            if w:
                potential+=1
                kind='full' if kept==w else 'zero' if kept==0 else 'mixed'
                types[kind]+=1
                if kind=='mixed': mixed_weight+=w
            between |= a[j]
    assert real==D and excess==B2-D
    assert excess==sum(comb(v-1,2) for v in t if v>=3)
    assert B3>=excess
    return {'S':S,'B2':B2,'B3':B3,'D':D,'excess':excess,'types':dict(types),'max_t':max(t),'potential':potential,'mixed_weight':mixed_weight}

rows=[]; collisions={}; examples={}
for n in (4,5,6,8,10):
  for family in ('mixed','narrow','wide','common','repeat'):
    totals=Counter(); seen={}
    for _ in range(200):
        m=rng.randint(4, min(22,3*n))
        if family=='mixed': cs=[cube(n,rng.randint(1,n)) for _ in range(m)]
        elif family=='narrow': cs=[cube(n,rng.randint(1,min(3,n))) for _ in range(m)]
        elif family=='wide': cs=[cube(n,rng.randint(max(3,n//2),n)) for _ in range(m)]
        elif family=='common': cs=[rng.choice('0')+cube(n-1,rng.randint(1,n-1)) for _ in range(m)]
        else:
            base=[cube(n,rng.randint(1,n)) for _ in range(max(2,m//3))]
            cs=[rng.choice(base) for _ in range(m)]
        r=analyze(n,cs)
        totals.update({'benchmarks':1,'with_mixed':int(r['types'].get('mixed',0)>0),'with_excess':int(r['excess']>0),'B2':r['B2'],'excess':r['excess'],'pair_count':r['potential']})
        totals.update(r['types'])
        key=(m,r['S'],r['B2'],r['B3'])
        if key in seen and seen[key][1]['D']!=r['D'] and n not in examples:
            examples[n]=[seen[key],(cs,r)]
        seen[key]=(cs,r)
    rows.append({'n':n,'family':family,**totals})

# All 2^12 subsets of the 12 distinct width-1/2? use 4 variables, 4 unit + 8 selected binary cubes.
# Full labelled intersection-weight collision using parity of column incidence.
cs2=[]
for parity in (0,1):
    cols=[p for p in range(16) if p.bit_count()%2==parity]
    cs=[''.join('0' if (p>>i)&1 else 'X' for p in cols) for i in range(4)]
    a=[cube_mask(c) for c in cs]
    def weights(k):
        out=[]
        for ids in combinations(range(4),k):
            p=(1<<256)-1
            for i in ids:p &= a[i]
            out.append(p.bit_count())
        return out
    cs2.append({'clauses':cs,'weights':[weights(k) for k in range(1,5)],'stats':analyze(8,cs)})
assert cs2[0]['weights'][:3]==cs2[1]['weights'][:3] and cs2[0]['stats']['D']!=cs2[1]['stats']['D']
# A mixed edge inside a 5-variable cube system, pair A,C; B in between.
example=['0XXXX','X0XXX','XX0XX']
assert analyze(5,example)['types']['mixed']==1
result={'seed':SEED,'rows':rows,'examples_aggregate_collision':examples,'labelled_collision':cs2,'mixed_example':example}
Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2))
for n in (4,5,6,8,10):
    a=Counter()
    for r in rows:
        if r['n']==n:a.update({k:v for k,v in r.items() if isinstance(v,int) and k!='n'})
    print(n,dict(a))
print('labelled',cs2)
print('aggregate example n4:',examples.get(4))
