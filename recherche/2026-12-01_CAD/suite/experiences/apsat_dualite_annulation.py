"""APSAT: signed covers and bipartite independence polynomial. Exact test oracle, not polynomial solver."""
from random import Random
from functools import lru_cache
from collections import defaultdict
from itertools import product
import json
from pathlib import Path

SEED=20261201

def graph(n, cubes):
    # Left: 0,1,* for each variable. Right: three pair constraints per variable, then clauses.
    L=3*n; q=L+3*n+len(cubes); adj=[0]*q
    def edge(a,b):
        adj[a]|=1<<b; adj[b]|=1<<a
    for i in range(n):
        a,b,c=3*i,3*i+1,3*i+2
        for j, pair in enumerate(((a,b),(a,c),(b,c))):
            for x in pair: edge(x,L+3*i+j)
    for j,cube in enumerate(cubes):
        for i,v in enumerate(cube):
            if v!='X': edge(3*i+1-int(v),2*L+j)
    return adj,L

def signed_graph(adj):
    # Generic vertex deletion recurrence; not based on SAT assignments.
    @lru_cache(None)
    def f(mask):
        if not mask: return 1
        v=-1; degree=-1; tmp=mask
        while tmp:
            bit=tmp&-tmp; tmp^=bit; i=bit.bit_length()-1
            d=(adj[i]&mask).bit_count()
            if d==0: return 0
            if d>degree: v,degree=i,d
        rest=mask^(1<<v)
        return f(rest)-f(rest&~adj[v])
    value=f((1<<len(adj))-1)
    return value,f.cache_info().currsize

def oracle(n,cubes):
    masks=[(sum(1<<i for i,v in enumerate(c) if v!='X'),sum(1<<i for i,v in enumerate(c) if v=='1')) for c in cubes]
    t=[sum(x&a==b for a,b in masks) for x in range(1<<n)]
    return t.count(0),sum(max(0,k-1) for k in t)

def signed_cover(adj,L):
    # Independently enumerate covers of the right side, tracking even and odd separately.
    # Restrict to local covers (four allowed token sets per variable), not an algorithm for large n.
    req=((1<<len(adj))-1)^((1<<L)-1)
    even=odd=0
    for states in product((3,5,6,7),repeat=L//3):
        cover=0; parity=0
        for i,s in enumerate(states):
            parity^=(s.bit_count()&1)
            for j in range(3):
                if s>>j&1: cover|=adj[3*i+j]
        if cover==req:
            if parity: odd+=1
            else: even+=1
    return even,odd

def main():
    rng=Random(SEED); rows=[]
    for n in (4,5,6,8,10):
        total=unsat=0; largest=0; signed_tests=0; covers=0; max_states=0
        for t in range(300):
            m=rng.randrange(0,2*n+5); cubes=[]
            mode=t%5
            for j in range(m):
                if mode==1 and cubes and rng.random()<.30: cubes.append(rng.choice(cubes));continue
                if mode==2: k=rng.randrange(1,min(3,n)+1)
                elif mode==3: k=rng.randrange(max(1,n//2),n+1)
                else: k=rng.randrange(0 if mode==4 else 1,n+1)
                c=['X']*n
                for i in rng.sample(range(n),k): c[i]=rng.choice('01')
                cubes.append(''.join(c))
            R,D=oracle(n,cubes); adj,L=graph(n,cubes)
            z,states=signed_graph(adj); assert z==R,(n,cubes,z,R)
            S=sum(1<<c.count('X') for c in cubes); assert D==S-(1<<n)+z
            if n<=6 and t<30:
                e,o=signed_cover(adj,L);assert e-o==R; covers+=1
            total+=1;unsat+=R==0;largest=max(largest,len(adj));max_states=max(max_states,states);signed_tests+=1
        rows.append(dict(n=n,benchmarks=total,unsat=unsat,max_vertices=largest,max_recursion_states=max_states,cover_checks=covers,errors=0));print(rows[-1],flush=True)
    examples=[]
    for n,cubes in [(5,['00XXX','0X0XX','X00XX']),(5,['0XXXX','1XXXX']),(5,['00XXX','00XXX']),(5,[]),(5,['XXXXX']),(0,[]),(0,[''])]:
        adj,L=graph(n,cubes); R,D=oracle(n,cubes); e,o=signed_cover(adj,L); z,_=signed_graph(adj);assert e-o==R==z
        examples.append(dict(n=n,cubes=cubes,even=e,odd=o,R=R,D=D,S=sum(1<<c.count('X') for c in cubes)))
    out=dict(seed=SEED,rows=rows,examples=examples)
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n');print(examples)
if __name__=='__main__':main()
