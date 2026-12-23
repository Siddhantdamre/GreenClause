import sys,json,random; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from engines import *
e,s,rep=sys.argv[1],sys.argv[2],int(sys.argv[3]); x=ENG[e](s); O=x.options(); Q=json.load(open('/tmp/ep/hard/q.json'))[s]; rng=random.Random(5); tot=0;best=0;half=0; G={o:0 for o in O}
for i,q in enumerate(Q,1):
    v=[vary(q,rng) for _ in range(rep)]; base=[]; 
    for z in v: x.run(z,{}); base.append(min(x.run(z,{})[1] for _ in range(3)))
    B=sum(base); r=[]
    for o in O:
        c=sum(min(x.run(z,dict([o]),b*3+.01)[1] for _ in range(2)) for z,b in zip(v,base)); r.append((c/B,o)); G[o]+=min(c,3*B)
    r.sort(key=lambda t:t[0]); tot+=B; best+=min(1,r[0][0])*B
    print(i,round(B/rep*1000,1),' '.join(f'{a:.2f} {o[0]}={o[1]}' for a,o in r[:4]),flush=True)
print('TOTAL per-kind best',1-best/tot); print('global',[(round(v/tot,3),k) for k,v in sorted(G.items(),key=lambda t:t[1])[:6]])
