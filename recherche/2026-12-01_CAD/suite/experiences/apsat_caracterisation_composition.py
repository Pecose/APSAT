"""APSAT: exact rank of the composition kernel. Tests are diagnostic, not #SAT solvers.
Python 3 + NumPy. The exponential bitsets and matrices are verification oracles.
"""
from pathlib import Path
from random import Random
import json
from math import comb
import numpy as np

SEED = 2026120105
PRIME = 65521
rng = Random(SEED)


def cube_mask(c):
    n = len(c)
    return sum(1 << x for x in range(1 << n)
               if all(b == 'X' or int(b) == ((x >> (n-1-i)) & 1)
                      for i,b in enumerate(c)))


def stats(cubes, n):
    union = 0
    s = 0
    for c in cubes:
        assert len(c) == n
        a = cube_mask(c)
        s += 1 << c.count('X')
        assert a.bit_count() == 1 << c.count('X')
        union |= a
    return s, union, s-union.bit_count()


def random_cubes(n):
    out = []
    for _ in range(rng.randrange(0, 16)):
        if out and rng.random() < 0.15:
            out.append(rng.choice(out))
        else:
            w = rng.randrange(n+1)
            c = ['X']*n
            for i in rng.sample(range(n), w):
                c[i] = rng.choice('01')
            out.append(''.join(c))
    return out


def unit_complement(n, x):
    b = f'{x:0{n}b}'
    return ['X'*i + str(1-int(v)) + 'X'*(n-i-1) for i,v in enumerate(b)]


def partition_complement(n, x):
    b = f'{x:0{n}b}'
    return [b[:i] + str(1-int(v)) + 'X'*(n-i-1) for i,v in enumerate(b)]


def rank_mod(a, p):
    # Elementary row elimination over the finite field F_p.
    a = np.array(a, dtype=np.int64, copy=True) % p
    r = 0
    for j in range(a.shape[1]):
        nz = np.flatnonzero(a[r:,j])
        if not len(nz): continue
        i = r + int(nz[0])
        if i != r: a[[r,i]] = a[[i,r]]
        a[r,j:] = a[r,j:] * pow(int(a[r,j]),-1,p) % p
        indices = np.flatnonzero(a[r+1:,j]) + r+1
        if len(indices):
            a[indices,j:] = (a[indices,j:] - a[indices,j,None]*a[r,j:]) % p
        r += 1
        if r == a.shape[0]: break
    return r


def min_degree(r, n):
    d=0
    while comb(r+d,d) < 1<<n: d+=1
    return d


def main():
    rows=[]
    for n in (4,5,6,8,10):
        N = 1<<n
        all_bits = (1<<N)-1
        unions=[]
        for x in range(N):
            s,u,d=stats(partition_complement(n,x),n)
            assert s==N-1 and d==0 and u==all_bits^(1<<x)
            su,uu,du=stats(unit_complement(n,x),n)
            assert uu==u and du==n*N//2-N+1
            unions.append(u)
        # Compute entries independently from sets. Then verify closed formula.
        K=np.fromiter(((u&v).bit_count() for u in unions for v in unions),dtype=np.int64,count=N*N).reshape(N,N)
        assert np.array_equal(K, (N-2)+np.eye(N,dtype=np.int64))
        rank=rank_mod(K,PRIME)
        assert rank==N
        assert (N-1)**2 % PRIME != 0
        # All pair mergers also have easy formula: N-2 + equality.
        for _ in range(400):
            A,B=random_cubes(n),random_cubes(n)
            s,u,d=stats(A,n); t,v,e=stats(B,n)
            S,U,D=stats(A+B,n)
            assert S==s+t and U==u|v
            assert D-d-e==(u&v).bit_count()
            x,y=rng.randrange(N),rng.randrange(N)
            a,b=f'{x:0{n}b}',f'{y:0{n}b}'
            delta=1
            for z,w in zip(a,b):
                z,w=int(z),int(w)
                delta*=1-z-w+2*z*w
            assert delta==(x==y)
            _,_,merge=stats(partition_complement(n,x)+partition_complement(n,y),n)
            assert merge==N-2+delta
        rows.append(dict(n=n,benchmarks_each_family=N,kernel_entries=N*N,rank_mod_prime=rank,random_general_pairs=400,partition_merger_checks=400,minimum_degree_for_n_features=min_degree(n,n),minimum_degree_for_n_squared_features=min_degree(n*n,n)))
        print(rows[-1],flush=True)
    result=dict(seed=SEED,prime=PRIME,rows=rows,totals={k:sum(r[k] for r in rows) for k in ('benchmarks_each_family','kernel_entries','random_general_pairs','partition_merger_checks')},errors=0)
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
