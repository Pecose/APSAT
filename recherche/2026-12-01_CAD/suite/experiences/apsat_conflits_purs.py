"""Pure conflict construction: exact D is #P-hard with unique intersections.
Experiments are exponential validation oracles, NOT a polynomial solver.
"""
from itertools import combinations
from collections import Counter
from random import Random
import json
from pathlib import Path

def cubes(m, edges, k):
    z=[0]*m; o=[0]*m; n=0
    for u,v in edges:
        z[u]|=1<<n; o[v]|=1<<n; n+=1
    for i in range(m):
        d=(z[i]|o[i]).bit_count()
        assert k>d # at least one private literal
        for _ in range(k-d):
            o[i]|=1<<n; n+=1
    return n,list(zip(z,o))

def ie(n,cs,k):
    m=len(cs); seen=set(); R=1<<n; a=[0]*(m+1); a[0]=1
    for s in range(1,1<<m):
        z=o=0; j=s.bit_count()
        for i,(p,q) in enumerate(cs):
            if s>>i&1: z|=p; o|=q
        if z&o: continue
        assert (z,o) not in seen; seen.add((z,o))
        assert (z|o).bit_count()==k*j
        a[j]+=1; R+=(-1)**j*(1<<(n-k*j))
    return R, a

def graph_oracle(m,edges):
    adj=[0]*m
    for u,v in edges: adj[u]|=1<<v; adj[v]|=1<<u
    def rec(s):
        if not s: return [1]
        v=(s&-s).bit_length()-1
        a=rec(s^(1<<v)); b=rec(s&~((1<<v)|adj[v])); out=[0]*max(len(a),len(b)+1)
        for i,x in enumerate(a): out[i]+=x
        for i,x in enumerate(b): out[i+1]+=x
        return out
    a=rec((1<<m)-1); return a+[0]*(m+1-len(a))

def decode(R,m,k,e):
    q=R<<e; B=1<<k; a=[0]*(m+1)
    for j in range(m,-1,-1):
        d=q%B
        if d>=B//2: d-=B
        q=(q-d)//B; a[j]=(-1)**j*d
    assert q==0 and min(a)>=0
    return a

def direct(n,cs):
    # Assignment enumeration independent of inclusion-exclusion.
    D=R=0
    for x in range(1<<n):
        t=sum((x&z)==0 and (x&o)==o for z,o in cs)
        R+=t==0; D+=max(t-1,0)
    return R,D

def main():
    rng=Random(20261201); summary={}; sample=None; oracle=0
    for m in [3,4,5,6,8,10,12]:
        pairs=list(combinations(range(m),2)); cases=[]
        if m<=5:
            cases=[[e for i,e in enumerate(pairs) if s>>i&1] for s in range(1<<len(pairs))]
        else:
            for i in range(60):
                p=[.05,.2,.4,.6,.8,.95][i%6]; cases.append([e for e in pairs if rng.random()<p])
        count=0; intersections=0; ns=[]
        for index,edges in enumerate(cases):
            k=m+2; n,cs=cubes(m,edges,k); R,a=ie(n,cs,k); expected=graph_oracle(m,edges)
            assert a==expected==decode(R,m,k,len(edges)); D=R-(1<<n)+m*(1<<(n-k))
            assert D>=0; count+=1; intersections+=sum(a)-1; ns.append(n)
            # Smaller k for assignment-level verification on selected graphs.
            if m<=5 and index%17==0:
                k0=max(Counter(v for e in edges for v in e).values(),default=0)+1
                n0,c0=cubes(m,edges,k0)
                if n0<=17:
                    r0,a0=ie(n0,c0,k0); d0=r0-(1<<n0)+m*(1<<(n0-k0)); assert direct(n0,c0)==(r0,d0); oracle+=1
            if m==3 and len(edges)==1:
                sample={'edges':edges,'n':n,'k':k,'R':R,'D':D,'a':a,'cubes':[''.join('0' if z>>i&1 else '1' if o>>i&1 else 'X' for i in range(n)) for z,o in cs]}
        summary[m]={'graphs':count,'nonempty_subset_intersections':intersections,'n_min':min(ns),'n_max':max(ns)}
    result={'by_vertices':summary,'graphs':sum(x['graphs'] for x in summary.values()),'intersections':sum(x['nonempty_subset_intersections'] for x in summary.values()),'direct_assignment_oracles':oracle,'example':sample,'errors':0}
    print(json.dumps(result,indent=2)); Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__': main()
