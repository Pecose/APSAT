import itertools as it, random, collections, math
# cube: (mask, value); every routine uses symbolic intersections

def inter(a,b):
    m,v=a; n,w=b
    return None if (v^w)&m&n else (m|n,v|w)
def wt(a,n): return 0 if a is None else 1<<(n-a[0].bit_count())
def sub(a,b):
    c=inter(a,b)
    if c is None: return [a]
    m,v=a; k=c[0]&~m; out=[]
    while k:
        bit=k&-k;k^=bit
        out.append((m|bit,v|((c[1]^bit)&bit)))
        m|=bit;v|=c[1]&bit
    return out

def normalize(cs):
    cs=set(cs)
    while True:
        keep=[]
        for a in sorted(cs,key=lambda c:(c[0].bit_count(),c)):
            if not any((a[0]&b[0])==b[0] and (a[1]&b[0])==b[1] for b in keep):keep.append(a)
        cs=set(keep); done=False
        for m,v in sorted(cs):
            k=m
            while k:
                b=k&-k;k^=b
                if (m,v^b) in cs:
                    cs.remove((m,v));cs.remove((m,v^b));cs.add((m^b,v&~b));done=True;break
            if done:break
        if not done:return sorted(cs)

def components(cs):
    groups=[]
    for c in cs:
        mask=c[0]; g=[c]; rest=[]
        for m,gg in groups:
            if m&mask:mask|=m;g+=gg
            else:rest.append((m,gg))
        groups=rest+[(mask,g)]
    return groups

def signed(cs,n,cap):
    d={}
    for b in cs:
        update=collections.Counter({b:1})
        for a,v in d.items():
            c=inter(a,b)
            if c is not None:update[c]-=v
        for a,v in update.items():
            d[a]=d.get(a,0)+v
            if not d[a]:del d[a]
        if len(d)>cap:return None
    return sum(v*wt(a,n) for a,v in d.items())

def tree(cs,n):
    m=len(cs)
    if m<2:return (sum(wt(c,n) for c in cs),[],0)
    W=[[wt(inter(a,b),n) for b in cs] for a in cs]
    # Prim maximum weight spanning tree
    parent=[-1]*m; key=[-1]*m; key[0]=0; used=set(); adj=[[] for _ in cs]; total=0
    for _ in cs:
        i=max((j for j in range(m) if j not in used),key=lambda j:(key[j],-j));used.add(i)
        if parent[i]>=0:
            p=parent[i];total+=W[i][p];adj[i].append(p);adj[p].append(i)
        for j in range(m):
            if j not in used and W[i][j]>key[j]:key[j]=W[i][j];parent[j]=i
    deficit=0
    for i in range(m):
        stack=[(i,-1,cs[i])]
        while stack:
            j,p,c=stack.pop()
            if j>i:deficit+=W[i][j]-wt(c,n)
            for k in adj[j]:
                if k!=p:stack.append((k,j,inter(c,cs[k]) if c is not None else None))
    S=sum(wt(c,n) for c in cs)
    # lower bound D>=max(tree weight,S-universe); upper D<=tree weight+sum deficits
    lo=max(total,S-(1<<n));hi=total+deficit
    return (S-lo if lo==hi else None,parent,total)

def solve(cs,n,mode,cap=16,passes=4,childcap=64,stats=None):
    # returns union weight or None if bounded process cannot certify.
    if stats is None:stats=collections.Counter()
    if not cs:return 0
    if mode in ('old','combined'):
        old=len(cs);cs=normalize(cs);stats['removed']+=old-len(cs)
        if (0,0) in cs:return 1<<n
        gs=components(cs)
        if len(gs)>1:
            R=1<<n
            for mask,g in gs:
                # calculate using full n for component then divide out free variables
                u=solve(g,n,mode,cap,passes,childcap,stats)
                if u is None:return None
                size=1<<mask.bit_count();R=R//size*(size-(u>>(n-mask.bit_count())))
            stats['factor']+=1
            return (1<<n)-R
    if mode!='old':
        u,p,d=tree(cs,n)
        if u is not None:stats['tree_cert']+=1;return u
    if mode in ('old','combined'):
        u=signed(cs,n,cap)
        if u is not None:stats['signed_cert']+=1;return u
    if mode in ('new','combined') and passes:
        # preserve union by replacing each nonroot by cube minus ORIGINAL parent
        # disjoint fragments of each individual difference; original union unchanged
        children=[c for i,a in enumerate(cs) for c in ([a] if p[i]<0 else sub(a,cs[p[i]]))]
        if d and len(children)<=childcap:
            stats['residual']+=1;stats['peak_children']=max(stats['peak_children'],len(children))
            return solve(children,n,mode,cap,passes-1,childcap,stats)
    return None

def brute(cs,n):return sum(any(x&m==v for m,v in cs) for x in range(1<<n))
def cubes(n,k):return [(sum(1<<i for i in ids),sum(b<<i for i,b in zip(ids,bs))) for ids in it.combinations(range(n),k) for bs in it.product(range(2),repeat=k)]
def run(label,instances,n):
    counts=collections.Counter(); examples={}; hist=collections.Counter()
    for cs in instances:
        oracle=brute(cs,n);results={}; stats={}
        for mode in ('tree','new','old','combined'):
            s=collections.Counter();r=solve(cs,n,mode,stats=s);results[mode]=r is not None;stats[mode]=dict(s)
            assert r is None or r==oracle,(cs,n,mode,r,oracle)
            counts[mode]+=r is not None
        key=tuple(results.values());hist[key]+=1
        if not results['tree'] and results['combined']:
            if stats['combined'].get('residual'):tag='residual'
            elif stats['combined'].get('tree_cert') and not stats['combined'].get('signed_cert'):tag='old_then_tree'
            else:tag='other'
            counts[tag]+=1
            if not results['old'] and not results['new']:examples.setdefault('exclusive_'+tag,(cs,oracle,stats))
        if not results['combined']:examples.setdefault('failure',(cs,oracle,stats))
    print(label,dict(counts),dict(hist));print('examples',examples)
if __name__=='__main__':
    pool=cubes(3,2);run('exhaustive3',([c for i,c in enumerate(pool) if bits>>i&1] for bits in range(1<<len(pool))),3)
    rng=random.Random(20261130);pool=cubes(8,3)
    for m in (8,16,24):run('random8/'+str(m),(rng.sample(pool,m) for _ in range(200)),8)
    # clear illustration: two independent overlapping groups
    for k in (3,8,20):
        cs=[(3<<(2*i),3<<(2*i)) for i in range(k)]
        print('independent pairs',k,[(mode,solve(cs,2*k,mode)) for mode in ('tree','new','old','combined')])
