"""run.py ENGINE SUITE SEED N OUT   the pilot serves; a sealed copy of the old way runs every request for the truth"""
import sys,json,random,time,multiprocessing as mp
import os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'..','..')]
from engines import *
from evenkeel.steer import Pilot
def sealed(e,s,c):
    x=ENG[e](s)
    while (q:=c.recv()) is not None: r,t,ok=x.run(q,{}); c.send((r,t,ok))
if __name__=='__main__':
    e,s,seed,N,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
    Q=json.load(open('/tmp/ep/hard/q.json'))[s]; rng=random.Random(1000+seed); x=ENG[e](s)
    keep=[q for q in Q if all(x.run(vary(q,rng),{},1.0)[2] for _ in range(3))]
    a,b=mp.Pipe(); mp.get_context('fork' if e=='pg' else 'spawn').Process(target=sealed,args=(e,s,b),daemon=True).start()
    p=Pilot(x,kind,same,N,seed=seed); old=[];sp=[];harm=0;worst=0;tr=[];bag=[];t0=time.time();K={}
    for i in range(N):
        if not bag: bag=keep[:]; rng.shuffle(bag)
        q=vary(bag.pop(),rng); s0=p.spent; r=p(q); a.send(q); r0,c0,ok=a.recv(); old.append(c0); sp.append(p.spent-s0); h=same(r0,r); harm+=h
        z=K.setdefault(kind(q),[0,0,0]); z[0]+=1;z[1]+=c0;z[2]+=sp[-1]
        if i%100==99:
            f=p.statement(); tr.append((i+1,sum(old),sum(sp),f['low'],f['estimate'])); worst=max(worst,f['low']-(sum(old)-sum(sp)))
    f=p.statement(); O=sum(old); half=N//2
    R=dict(engine=e,suite=s,seed=seed,n=N,templates=len(keep),old=O,true=(O-sum(sp))/O,low=f['low']/O,est=f['estimate']/O,late=1-sum(sp[half:])/sum(old[half:]),worst_over=worst/O,harm_served=harm,wall=time.time()-t0,**{'s_'+k:v for k,v in f.items()})
    R['trace']=tr; R['kinds']=[(v[0],v[1],v[2],sorted(p.kinds[k].base) if k in p.kinds else None) for k,v in K.items()]
    json.dump(R,open(out,'w')); a.send(None)
    print({k:(round(v,4) if isinstance(v,float) else v) for k,v in R.items() if k not in('trace','kinds')})
