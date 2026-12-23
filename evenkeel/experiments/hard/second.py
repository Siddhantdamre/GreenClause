"""second.py ENGINE SUITE SEED N OUT FIRST.json   a second period, starting from the settings an earlier run chose.
  the pilot serves; a sealed copy of the old way runs every request for the truth"""
import sys,json,random,time,multiprocessing as mp
import os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'..','..')]
from engines import *
from evenkeel.steer import Pilot
def sealed(e,s,c):
    x=ENG[e](s)
    while (q:=c.recv()) is not None: r,t,ok=x.run(q,{}); c.send((r,t,ok))
def replay(first,Q):
    """the first run saved its choices in order of first appearance: rebuild that order from its seed"""
    rng=random.Random(1000+first['seed']); keep=[]
    x=ENG[first['engine']](first['suite'])
    for q in Q:
        if all(x.run(vary(q,rng),{},1.0)[2] for _ in range(3)): keep.append(q)
    assert len(keep)==first['templates']; bag=keep[:]; rng.shuffle(bag); names=[]
    while bag: names.append(kind(vary(bag.pop(),rng)))
    names=list(dict.fromkeys(names)); assert len(names)==len(first['kinds']); return {n:k[3] or [] for n,k in zip(names,first['kinds'])}
def ask(p,q):
    """a request that fails the old way too (a division by zero in a public query) is answered with that failure"""
    try: return p(q)
    except RuntimeError: return None
if __name__=='__main__':
    e,s,seed,N,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
    Q=json.load(open('/tmp/ep/hard/q.json'))[s]; rng=random.Random(1000+seed); x=ENG[e](s)
    keep=[q for q in Q if all(x.run(vary(q,rng),{},1.0)[2] for _ in range(3))]
    a,b=mp.Pipe(); mp.get_context('fork' if e=='pg' else 'spawn').Process(target=sealed,args=(e,s,b),daemon=True).start()
    first=json.load(open(sys.argv[6])); chosen=replay(first,Q)
    p=Pilot(x,kind,same,N,seed=seed); p.carry(chosen); old=[];exact=[];sp=[];harm=0;bad=0;worst=0;worstx=-1e9;tr=[];bag=[];t0=time.time();K={}
    for i in range(N):
        if not bag: bag=keep[:]; rng.shuffle(bag)
        q=vary(bag.pop(),rng); s0=p.spent; r=ask(p,q); a.send(q); r0,c0,ok=a.recv(); bad+=not ok; r0=r0 if ok else None; old.append(c0); exact.append(c0 if p.seen_old is None else p.seen_old); sp.append(p.spent-s0); h=float((r0 is None)!=(r is None)) if None in (r0,r) else same(r0,r); harm+=h
        z=K.setdefault(kind(q),[0,0,0]); z[0]+=1;z[1]+=c0;z[2]+=sp[-1]
        if i%100==99:
            f=p.statement(); tr.append((i+1,sum(old),sum(sp),f['low'],f['estimate'])); json.dump(tr,open(out+'.part','w')); worst=max(worst,f['low']-(sum(old)-sum(sp))); worstx=max(worstx,f['low']-(sum(exact)-sum(sp)))
    f=p.statement(); O=sum(old); half=N//2
    R=dict(engine=e,suite=s,seed=seed,n=N,templates=len(keep),old=O,true=(O-sum(sp))/O,low=f['low']/O,est=f['estimate']/O,late=1-sum(sp[half:])/sum(old[half:]),true_exact=(sum(exact)-sum(sp))/O,worst_over=worst/O,worst_over_exact=worstx/O,harm_served=harm,old_failed=bad,wall=time.time()-t0,**{'s_'+k:v for k,v in f.items()})
    R['trace']=tr; R['kinds']=[(v[0],v[1],v[2],sorted(p.kinds[k].base) if k in p.kinds else None) for k,v in K.items()]
    json.dump(R,open(out,'w')); a.send(None)
    print({k:(round(v,4) if isinstance(v,float) else v) for k,v in R.items() if k not in('trace','kinds')})
