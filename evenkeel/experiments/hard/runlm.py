"""runlm.py MODEL TEXT SEED N OUT"""
import sys,json,random,time
import os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'..','..')]
from lm import *; from evenkeel.steer import Pilot
if __name__=='__main__':
    big,text,seed,N,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
    rng=random.Random(2000+seed); e=LM(big); st=stream(text,rng,32); p=Pilot(e,kind,same,N,seed=seed); truth=LM(big)
    old=[];exact=[];sp=[];harm=0;worst=0;worstx=-1e9;tr=[]; t0=time.time(); e.run(next(st),{}); truth.run(next(st),{})
    for i in range(N):
        q=next(st); s0=p.spent; r=p(q); r0,c0,ok=truth.run(q,{}); old.append(c0); exact.append(c0 if p.seen_old is None else p.seen_old); sp.append(p.spent-s0); harm+=same(r0,r)
        if i%50==49: f=p.statement(); tr.append((i+1,sum(old),sum(sp),f['low'],f['estimate'])); json.dump(tr,open(out+'.part','w')); worst=max(worst,f['low']-(sum(old)-sum(sp))); worstx=max(worstx,f['low']-(sum(exact)-sum(sp)))
    f=p.statement(); O=sum(old); half=N//2
    R=dict(engine='lm-'+big,suite=text,seed=seed,n=N,old=O,true=(O-sum(sp))/O,low=f['low']/O,est=f['estimate']/O,late=1-sum(sp[half:])/sum(old[half:]),true_exact=(sum(exact)-sum(sp))/O,worst_over=worst/O,worst_over_exact=worstx/O,harm_served=harm,wall=time.time()-t0,**{'s_'+k:v for k,v in f.items()})
    R['trace']=tr; R['kinds']=[(k,sorted(v.base)) for k,v in p.kinds.items()]; json.dump(R,open(out,'w'),default=str)
    print({k:(round(v,4) if isinstance(v,float) else v) for k,v in R.items() if k!='trace'})
