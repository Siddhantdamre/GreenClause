# Analysis for EXP-2026-12-09-HELDOUT-STAGE2 and EXP-2026-12-09-NEWFRAME-POOL, as preregistered.
import json, math, glob
from math import comb
def wilson(k,n,z=1.959964):
    if n==0: return (None,None)
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return (round(100*(c-h),1),round(100*(c+h),1))
def mcnemar(b,c):
    n=b+c
    if n==0: return 1.0
    k=min(b,c); return min(1.0, 2*sum(comb(n,i) for i in range(k+1))/2**n)
def load(paths):
    out={}
    for p in paths:
        for r in json.load(open(p)):
            v=str(r.get('verdict','')).upper()
            v='BREACH' if 'BREACH' in v else 'COMPLIANT' if 'COMPLIANT' in v else 'UNDETERMINABLE'
            out[r['id']]=dict(v=v,uos=bool(r.get('used_outcome_statement')))
    return out
H='heldout_stage2_work/'; N='newframe_work/'
gold={}
for r in json.load(open('exp_2026_12_09_heldout_stage2_GOLD.json'))['rows']:
    if r['id']!='HO09': gold[r['id']]=dict(g=r['gold'],tier=r['tier'],stratum='heldout')
for f in ('newframe_GOLD.json','newframe_GOLD_addendum.json'):
    for r in json.load(open(N+f))['rows']: gold[r['id']]=dict(g=r['gold'],tier=r['tier'],stratum='newframe')
arms={a:load(glob.glob(H+f'score_{a}_g*.json')+glob.glob(N+f'score_{a}_g*.json')) for a in 'ABH'}
rows=[]
for i,g in sorted(gold.items()):
    row=dict(id=i,**g)
    for a in 'ABH':
        s=arms[a].get(i,dict(v='MISSING',uos=False)); row[a]=s['v']; row[a+'_ok']=s['v']==g['g']; row[a+'_uos']=s['uos']
    rows.append(row)
def summ(sel,label):
    n=len(sel); res=dict(label=label,n=n,breach_n=sum(r['g']=='BREACH' for r in sel))
    for a in 'ABH':
        k=sum(r[a+'_ok'] for r in sel); res[a]=dict(correct=k,acc=round(100*k/n,1) if n else None,wilson=wilson(k,n),
            breach_recall=f"{sum(r[a+'_ok'] for r in sel if r['g']=='BREACH')}/{res['breach_n']}",
            undeterminable=sum(r[a]=='UNDETERMINABLE' for r in sel))
    for x,y in (('A','B'),('H','B')):
        b=sum(r[x+'_ok'] and not r[y+'_ok'] for r in sel); c=sum(r[y+'_ok'] and not r[x+'_ok'] for r in sel)
        res[f'mcnemar_{x}_vs_{y}']=dict(discordant=(b,c),p=round(mcnemar(b,c),4))
    dif=[r for r in sel if r['H'] in('BREACH','COMPLIANT') and r['H']!=r['g']]
    det=[r for r in sel if r['H'] in('BREACH','COMPLIANT')]
    res['headline_differ']=dict(k=len(dif),n=len(det),wilson=wilson(len(dif),len(det)),ids=[r['id'] for r in dif])
    return res
S=[]
S.append(summ([r for r in rows if r['stratum']=='heldout' and r['tier']==1],'HELDOUT primary (Tier 1, HO09 excluded)'))
S.append(summ([r for r in rows if r['stratum']=='heldout'],'HELDOUT sensitivity (Tier 1+2)'))
S.append(summ([r for r in rows if r['stratum']=='newframe'],'NEWFRAME (all eligible, Tier 1+2)'))
S.append(summ([r for r in rows if r['stratum']=='newframe' and r['tier']==1],'NEWFRAME Tier 1'))
S.append(summ(rows,'POOLED secondary (held-out + new frame, all tiers)'))
nouos=[r for r in rows if not (r['A_uos'] or r['B_uos'])]
S.append(summ(nouos,'EXPLORATORY: rows where neither A nor B used an outcome statement'))
# cluster sensitivity: NF33 and NF40 share one SPT -> drop NF33
S.append(summ([r for r in rows if r['id']!='NF33'],'POOLED, Orico cluster collapsed (NF33 dropped)'))
out=dict(rows=rows,summaries=S)
json.dump(out,open('exp_2026_12_09_heldout_newframe_RESULTS.json','w'),indent=1)
for r in rows: print(r['id'],r['stratum'][:4],'T'+str(r['tier']),'gold',r['g'][:4],'| A',r['A'][:4],'B',r['B'][:4],'H',r['H'][:4],'| uos A/B',int(r['A_uos']),int(r['B_uos']))
for s in S: print(json.dumps(s))
