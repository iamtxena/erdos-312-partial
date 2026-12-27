#!/usr/bin/env python3
"""Direct test of the claimed eps(K), NOT using Lemma 2 / Theorem 3 / the enumeration in verify.py.
Upper: for every multiset A on {2..N}, |A|<=k, Sigma(A)>1: gap(A) <= formula(Sigma(A)) (or 1/17 past Kmax).
       (A has Sigma>K for all K<Sigma(A); formula is continuous, so this is what the claim implies.)
       A branch is dropped once gap<1/17: gap is monotone and the bound is always >=1/17.
Lower: for a grid of K, explicit A with |A|>=1000, Sigma(A)>K, gap(A) >= formula(K)-1002/v.
Exact integers/Fractions only. Usage: direct_check.py N k [workers]; --self-test plants a false bound."""
import sys
from fractions import Fraction as F
from math import lcm
from multiprocessing import Pool
KM=F(1007,510)
def formula(K):
    if K>=KM: return F(1,17)
    for hi,c,s in [(F(7,6),F(1,6),0),(F(6,5),F(4,3),1),(F(41,30),F(2,15),0),(F(7,5),F(3,2),1),
                   (F(47,30),F(1,10),0),(F(8,5),F(5,3),1),(F(59,30),F(1,15),0),(KM,F(61,30),1)]:
        if K<=hi: return c-s*K
def run(a0):
    first,N,k,shift=a0
    L=lcm(*range(2,N+1)); cnt=0; bad=[]; tight=0
    def rec(a,sums,tot,A):
        nonlocal cnt,tight
        g=L-max(sums)
        if 17*g<L: return
        if tot>L:
            cnt+=1; b=formula(F(tot,L))-shift
            if F(g,L)>b: bad.append(A)
            elif F(g,L)==b: tight+=1
        left=k-len(A)
        for x in range(a,N+1):
            if not left or tot+left*(L//x)<=L: break
            u=L//x
            rec(x,sums|{s+u for s in sums if s+u<=L},tot+u,A+[x])
    s={0}; t=0
    for x in first: s|={y+L//x for y in s if y+L//x<=L}; t+=L//x
    rec(first[-1],s,t,list(first))
    return cnt,tight,bad[:3]
def upper(N,k,w,shift=F(0)):
    # Split by the three smallest elements (needs k>=3). Nothing is missed above the split:
    # one or two elements >=2 have Sigma<=1, and only Sigma>1 is counted.
    if k < 3 or N < 2 or w < 1:
        raise ValueError("need N >= 2, k >= 3, workers >= 1")
    jobs=[((x,y,z),N,k,shift) for x in range(2,N+1) for y in range(x,N+1) if F(1,x)+F(k-1,y)>1
          for z in range(y,N+1) if F(1,x)+F(1,y)+F(k-2,z)>1]
    with Pool(w) as p: r=p.map(run,jobs,chunksize=1)
    return sum(c for c,_,_ in r),sum(t for _,t,_ in r),[b for q in r for b in q[2]]
W=[[2,3,3],[2,3,3,5],[2,3,3,5,5],[2,3,3,5,5,5,5]]
def lower(v=10**6,n=400):
    for i in range(1,n+1):
        K=1+(KM-1)*F(i,n); best=F(0)
        for B in W:
            S=sum(F(1,x) for x in B); d=max(F(0),K-S)
            u=(d*v).__floor__()+1; u=max(u,1000)     # u copies of v
            if S+F(u,v)<=K or len(B)+u<1000:
                raise ValueError(f"invalid lower witness at K={K}, B={B}")
            sub={F(0)}
            for x in B: sub|={s+F(1,x) for s in sub}
            f=max(s+F(min(u,((1-s)*v).__floor__()),v) for s in sub if s<=1)
            best=max(best,1-f)
        if best<formula(K)-F(1002,v): return False,K
    return True,n
if __name__=='__main__':
    if '--self-test' in sys.argv:
        c,t,b=upper(12,5,4,F(1,1000)); print('planted bound (formula-1/1000) violated by',b[:3])
        ok=[2,3,3] in b and not upper(12,5,4)[2]
        print('SELF-TEST','PASS' if ok else 'FAIL'); sys.exit(not ok)
    N,k=int(sys.argv[1]),int(sys.argv[2]); w=int(sys.argv[3]) if len(sys.argv)>3 else 6
    c,t,b=upper(N,k,w); l=lower()
    print(f'upper N={N} |A|<={k}: {c} multisets (Sigma>1, gap>=1/17), {t} tight, violations {b[:5]}')
    print('lower grid:',l); ok=not b and l[0]
    print('PASS' if ok else 'FAIL'); sys.exit(not ok)
