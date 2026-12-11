import random, math
from math import comb
def fisher2(a,b,c,d):
    n1=a+b; n2=c+d; k=a+c; N=n1+n2
    def p(x): return comb(n1,x)*comb(n2,k-x)/comb(N,k)
    p0=p(a); lo=max(0,k-n2); hi=min(k,n1)
    return min(1,sum(p(x) for x in range(lo,hi+1) if p(x)<=p0*(1+1e-9)))
random.seed(1)
for nn,nf in [(6,22),(8,20),(10,18)]:
  for pn,pf in [(0.5,0.1),(0.5,0.15),(0.6,0.15),(0.4,0.1)]:
    hit=0;R=2000
    for _ in range(R):
        a=sum(random.random()<pn for _ in range(nn)); c=sum(random.random()<pf for _ in range(nf))
        hit+= fisher2(a,nn-a,c,nf-c)<0.05
    print(nn,nf,pn,pf,round(hit/R,2))
