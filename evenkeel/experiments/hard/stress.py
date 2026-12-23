import sys,random,math; import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
from evenkeel.proof import Floor,plan,limit
from evenkeel.meter import Floor as Old
def go(case,T,rng):
    # returns ever-above?, new price, old price
    r,_,aim=plan(T,1,1 if case!='heavy' else 3,.04 if case in('noisy','heavy') else .0004); F=Floor(1/r,aim=aim); O=Old(1.0); C=0;bad=0;extra=0;oe=0
    # adversary knows the running floor and the past, not the next coin
    for t in range(T):
        m=1.0
        if case=='perfect': c=1.0
        elif case=='noisy': c=max(0,rng.gauss(1,.2))
        elif case=='rarezero': c=0.0 if rng.random()<3/(r*T) else 1.0
        elif case=='drift': c=max(0,1-t/T)
        elif case=='wall': c=0.0 if F.sq==0 else 1.0        # cheat until the first surprise is seen
        elif case=='chase': c=.5 if F.est-C<.5/r else 2.0   # push towards the edge whenever close
        elif case=='heavy': m=min(1/r*.99*min(1,1),rng.paretovariate(1.8)*.5); c=max(0,m*rng.gauss(1,.2))
        p=min(1,r*m); hit=rng.random()<p; F.add(m,p,c if hit else None); C+=c; extra+=c*hit
        if t%25==0 or t==T-1: bad=bad or F.low()>C+1e-9
        if case!='heavy':
            h2=rng.random()<.05; O.add(m,.05,c if h2 else None); oe+=c*h2
    return bad,(extra+C-F.low())/C,(oe+C-O.low())/C if case!='heavy' else float('nan'),extra/C
rng=random.Random(4); T=5000
for case in('perfect','noisy','heavy','rarezero','drift','wall','chase'):
    R=[go(case,T,rng) for _ in range(300)]; n=len(R)
    print(f'{case:9} broken {sum(r[0] for r in R)}/{n}  price new {sum(r[1] for r in R)/n:.3f} old {sum(r[2] for r in R)/n:.3f} checks {sum(r[3] for r in R)/n:.3f}',flush=True)
print('limits perfect',limit(T),'noise .2',limit(T,.2))
