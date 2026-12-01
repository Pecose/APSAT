import itertools as it, random, math, collections, time

def normalize(cubes):
    cs=set(frozenset(c) for c in cubes)
    while True:
        ordered=sorted(cs,key=lambda c:(len(c),sorted(c)))
        kept=[]
        for c in ordered:
            if not any(d<=c for d in kept): kept.append(c)
        cs=set(kept); merged=False
        for c in kept:
            for i,b in sorted(c):
                d=(c-{(i,b)})|{(i,1-b)}
                if d in cs:
                    cs.remove(c);cs.remove(d);cs.add(c-{(i,b)});merged=True;break
            if merged:break
        if not merged:return sorted(cs,key=lambda c:(len(c),sorted(c)))

def idx(bits):return sum(b<<i for i,b in enumerate(bits))
def table(c):
    s=tuple(sorted(i for i,b in c)); j=idx([dict(c)[i] for i in s]);return s,tuple(int(k!=j) for k in range(1<<len(s)))
def trim(s,t):
    # remove variables on which factor is constant; extract common integer weight
    for p in reversed(range(len(s))):
        if all(t[j]==t[j^(1<<p)] for j in range(len(t))):
            t=tuple(t[j] for j in range(len(t)) if not j&(1<<p));s=s[:p]+s[p+1:]
    g=math.gcd(*t)
    if not g:return 0,[]
    t=tuple(v//g for v in t)
    if not s:return g,[]
    # exact rank-one splits, small scopes only. Integer primitive rows.
    for mask in range(1,1<<len(s)):
        if not mask&1 or mask==(1<<len(s))-1:continue
        a=[i for i in range(len(s)) if mask>>i&1];b=[i for i in range(len(s)) if not mask>>i&1]
        ai=[sum((j>>k&1)<<i for k,i in enumerate(a)) for j in range(1<<len(a))]
        bi=[sum((j>>k&1)<<i for k,i in enumerate(b)) for j in range(1<<len(b))]
        mat=[[t[x|y] for y in bi] for x in ai]
        row=next(r for r in mat if any(r)); h=math.gcd(*row); v=[x//h for x in row]; q=next(i for i,x in enumerate(v) if x)
        u=[r[q]//v[q] for r in mat]
        if all(mat[i][j]==u[i]*v[j] for i in range(len(u)) for j in range(len(v))):
            g1,f1=trim(tuple(s[i] for i in a),tuple(u));g2,f2=trim(tuple(s[i] for i in b),tuple(v));return g*g1*g2,f1+f2
    return g,[(s,t)]

def solve(n,cubes,cap):
    cs=normalize(cubes); f=[table(c) for c in cs]; active=set(range(n)); weight=1; maxscope=0; steps=0
    while active:
        if any(not any(t) for s,t in f): return 0,len(active),maxscope,steps
        used=set(i for s,t in f for i in s);free=active-used;weight <<= len(free);active-=free
        if not active:break
        adj={i:set() for i in active}
        for s,t in f:
            for i in s:adj[i].update(s)
        v=min(active,key=lambda i:(len(adj[i]),i)); scope=tuple(sorted(adj[v]));k=len(scope)
        if k>cap:return None,len(active),maxscope,steps
        steps+=1;maxscope=max(maxscope,k); affected=[(s,t) for s,t in f if v in s];f=[(s,t) for s,t in f if v not in s]; rest=tuple(i for i in scope if i!=v)
        pos={x:i for i,x in enumerate(scope)}; maps=[([pos[x] for x in s],t) for s,t in affected]
        accum=[0]*(1<<len(rest)); p=pos[v]
        for j in range(1<<k):
            val=1
            for indices,t in maps:
                val*=t[sum((j>>i&1)<<z for z,i in enumerate(indices))]
                if not val:break
            r=(j&((1<<p)-1))|((j>>(p+1))<<p);accum[r]+=val
        g,new=trim(rest,tuple(accum));weight*=g;f.extend(new);active.remove(v)
        if weight==0:return 0,len(active),maxscope,steps
    return weight,0,maxscope,steps

def brute(n,cs):
    masks=[(sum(1<<i for i,b in c),sum(b<<i for i,b in c)) for c in cs];return sum(not any(x&m==b for m,b in masks) for x in range(1<<n))
def graph(edges):return [((a,1),(b,1)) for a,b in edges]
def grid(k):return [(i*k+j,i*k+j+1) for i in range(k) for j in range(k-1)]+[(i*k+j,(i+1)*k+j) for i in range(k-1) for j in range(k)]
if __name__=='__main__':
    t0=time.perf_counter(); pool=[tuple(zip(ij,bs)) for ij in it.combinations(range(3),2) for bs in it.product(range(2),repeat=2)]
    for mask in range(1<<len(pool)):
        cs=[c for i,c in enumerate(pool) if mask>>i&1]; r=solve(3,cs,4)[0];assert r==brute(3,cs),(cs,r)
    print('exhaustive',4096,round(time.perf_counter()-t0,3),flush=True)
    rng=random.Random(20261130)
    for n,m in [(8,12),(12,24),(16,32),(20,40)]:
        counts=collections.Counter(); remains=[]
        for j in range(60):
            cs=[tuple((i,rng.randrange(2)) for i in sorted(rng.sample(range(n),3))) for _ in range(m)]
            r,left,peak,steps=solve(n,cs,4);counts[r is not None]+=1;remains.append(left)
            if n<=12:
                exact=brute(n,cs)
                if r is not None:assert exact==r
                assert solve(n,cs,n)[0]==exact
        print('random',n,m,dict(counts),'mean residual',sum(remains)/60,flush=True)
    import networkx as nx
    for name,n,edges in [('pairs',200,[(i,i+1) for i in range(0,200,2)]),('path',200,[(i,i+1) for i in range(199)]),('star',200,[(0,i) for i in range(1,200)]),('cycle',200,[(i,(i+1)%200) for i in range(200)]),('grid5',25,grid(5)),('grid8',64,grid(8)),('cubic40',40,list(nx.random_regular_graph(3,40,seed=20261130).edges())),('cubic100',100,list(nx.random_regular_graph(3,100,seed=20261130).edges()))]:
        out=solve(n,graph(edges),4);print(name,n,len(edges),out,flush=True)
        if name=='pairs':assert out[0]==3**100
        if name=='star':assert out[0]==2**199+1
    print('elapsed',time.perf_counter()-t0)
