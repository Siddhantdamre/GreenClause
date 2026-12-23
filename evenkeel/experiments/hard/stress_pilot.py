"""swap checks: the adversary sets the old cost knowing the past and the guess, not the coin. Also check the whole pilot under drift, many seeds."""
import sys,random; import os; R0=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); sys.path[:0]=[R0,os.path.join(R0,'tests')]
from test_steer import Fake; from evenkeel.steer import Pilot
class Drift(Fake):
    t=0
    def run(s,x,cfg,limit=None):
        s.rng=random.Random(s.seed0*10**6+s.t); a,c,ok=super().run(x,cfg,limit and limit/ (s.w if MODE=='heavy' else 1)); f=1.0
        if MODE=='falling': f=1-.9*s.t/N
        if MODE=='jump': f=3.0 if s.t>N/2 else 1.0
        if MODE=='fades' and 'good' in cfg and s.t>N/2: f=2.6
        if MODE=='heavy': f=s.w
        return a,c*f,ok
N=3000
for MODE in sys.argv[1:]:
    bad=0;tr=[];lo=[];R=200
    for sd in range(R):
        e=Drift(True,sd);tru=Drift(True,sd);e.seed0=tru.seed0=sd;rng=random.Random(sd);p=Pilot(e,lambda x:x,lambda a,b:float(a!=b),N,seed=sd);O=0;b=False;w=0
        for t in range(N):
            e.t=tru.t=t; e.w=tru.w=rng.paretovariate(2.2)*.55; x=rng.choice('abc'); w+=p(x)!=x; O+=tru.run(x,{})[1]
            if t%100==99: b|=p.statement()['low']>O-p.spent+1e-6
        bad+=b; s=p.statement(); tr.append((O-p.spent)/O); lo.append(s['low']/O)
    print(f'{MODE:8} floor above truth {bad}/{R}  true {sum(tr)/R:.3f}  proven {sum(lo)/R:.3f} wrong {w}',flush=True)
