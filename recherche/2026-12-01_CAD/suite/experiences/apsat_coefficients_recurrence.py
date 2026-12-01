"""APSAT: signed intersection coefficients. Diagnostic, not polynomial #SAT."""
from itertools import combinations
from random import Random
import json
from pathlib import Path
from time import perf_counter
SEED=20261201

def union_coefficients(cubes):
    coef={}
    for mask,value in cubes:
        new=coef.copy()
        key=mask,value
        new[key]=new.get(key,0)+1
        for (m,v),a in coef.items():
            if (v^value)&m&mask: continue
            key=m|mask,v|value
            new[key]=new.get(key,0)-a
        coef={k:a for k,a in new.items() if a}
    return coef

def coefficient_via_subsets(cubes,target):
    mask,value=target
    supports=[m for m,v in cubes if m&mask==m and (v^value)&m==0]
    total=0; s=mask
    while True:
        if any(m&s==m for m in supports): total+=(-1)**((mask^s).bit_count())
        if not s: break
        s=(s-1)&mask
    return total

def count_independent(n,edges):
    masks=[(1<<u)|(1<<v) for u,v in edges]
    return sum(not any(s&e==e for e in masks) for s in range(1<<n))

def triangle_extension(n,edges):
    h=list(edges)
    for v in range(n):
        a,b=n+2*v,n+2*v+1
        h.extend([(v,a),(v,b),(a,b)])
    return h

def graph_cubes(edges):
    return [(e,e) for u,v in edges for e in [(1<<u)|(1<<v)]]

def graph_test(n,edges):
    H=triangle_extension(n,edges)
    full=(1<<(3*n))-1
    c=union_coefficients(graph_cubes(H)).get((full,full),0)
    expected=count_independent(n,edges)
    assert c==-expected,(n,edges,c,expected)
    return c

def main():
    rng=Random(SEED);t0=perf_counter();rows=[]
    for n,count in [(4,1000),(5,1000),(6,1000),(8,1000),(10,1000)]:
        checks=0
        for _ in range(count):
            cubes=[]
            for i in range(rng.randint(1,14)):
                mask=sum(1<<j for j in rng.sample(range(n),rng.randint(0,n)))
                cubes.append((mask,rng.getrandbits(n)&mask))
            coefficients=union_coefficients(cubes)
            targets=set(coefficients)
            for i in range(3):
                mask=rng.randrange(1<<n)
                targets.add((mask,rng.randrange(1<<n)&mask))
            for target in targets:
                assert coefficients.get(target,0)==coefficient_via_subsets(cubes,target)
                checks+=1
            S=sum(1<<(n-m.bit_count()) for m,v in cubes)
            U=sum(any(x&m==v for m,v in cubes) for x in range(1<<n))
            assert S-U==S-sum(c*(1<<(n-m.bit_count())) for (m,v),c in coefficients.items())
        rows.append(dict(n=n,benchmarks=count,coefficients_checked=checks))
        print(rows[-1],flush=True)
    graphs=[]
    for n,count in [(4,64),(5,100),(6,20)]:
        edges=list(combinations(range(n),2));values=[]
        for k in range(count):
            chosen=[e for i,e in enumerate(edges) if (k>>i)&1] if n==4 else [e for e in edges if rng.random()<rng.choice([0.2,0.5,0.8])]
            values.append(-graph_test(n,chosen))
        graphs.append(dict(original_n=n,extended_n=3*n,benchmarks=count,min_coefficient=-max(values),max_coefficient=-min(values)))
        print(graphs[-1],flush=True)
    examples=[]
    for name,n,edges in [('two isolated',2,[]),('one edge',2,[(0,1)]),('path4',4,[(0,1),(1,2),(2,3)]),('complete4',4,list(combinations(range(4),2))),('empty4',4,[])]:
        H=triangle_extension(n,edges)
        examples.append(dict(name=name,original_n=n,extended_n=3*n,clauses=len(H),coefficient=graph_test(n,edges)))
    results=dict(seed=SEED,random_cnf=rows,graph_reduction=graphs,examples=examples,seconds=perf_counter()-t0)
    print(json.dumps(results,indent=2))
    Path(__file__).with_suffix('.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':main()
