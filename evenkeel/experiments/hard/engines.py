"""Adapters: each says how to run a request under settings, and lists its own settings. No option is written by hand."""
import re, time, random, datetime, threading, duckdb
from decimal import Decimal
BASE='/tmp/ep/hard/db/'
def queries(s):
    c=duckdb.connect(BASE+s+'.db',read_only=True); c.execute('load '+s)
    q=[r[0].strip().rstrip(';') for r in c.execute(f'select query from {s}_queries() order by query_nr').fetchall()]; c.close()
    return [re.sub(r'\blimit\s+\d+\s*$','',x,flags=re.I).strip() for x in q]
def vary(q,rng):
    """same mechanical rule for every query: move all its dates and years together"""
    d,y=rng.randint(-60,60),rng.choice([-1,0,1])
    q=re.sub(r"'(\d{4})-(\d\d)-(\d\d)'",lambda m:"'"+str(datetime.date(int(m[1])+y,int(m[2]),min(int(m[3]),28))+datetime.timedelta(d))+"'",q)
    return re.sub(r"(?<![\w'.-])(199[89]|200[0-2])(?![\w'.-])",lambda m:str(int(m[1])+y),q)
def kind(q): return re.sub(r"\b\d+(\.\d+)?\b",'?',re.sub(r"'[^']*'",'?',q))
def cell(v):
    if isinstance(v,(float,Decimal,int)) and not isinstance(v,bool): return f'{float(v):.5g}'
    return str(v).strip()
def same(a,b): return 0.0 if len(a)==len(b) and sorted(tuple(map(cell,r)) for r in a)==sorted(tuple(map(cell,r)) for r in b) else 1.0
def num(v):
    try: return float(v)
    except Exception: return None

class PG:
    def __init__(s,db):
        import psycopg; s.err=psycopg.Error
        s.c=psycopg.connect(f'host=/tmp/epg user=postgres dbname={db}',autocommit=True,prepare_threshold=None)
        s.f=f'/proc/{s.c.info.backend_pid}/schedstat'; s.now={}; s.wait=0
        s.base={r[0]:r[1] for r in s.c.execute("select name,setting from pg_settings").fetchall()}
    def cpu(s): return int(open(s.f).read().split()[0])/1e9
    def options(s):
        o=[]
        for n,t,v,lo,hi,en in s.c.execute("select name,vartype,setting,min_val,max_val,enumvals from pg_settings where context='user' and (category like 'Query Tuning%' or category='Resource Usage / Memory') order by name").fetchall():
            if t=='bool': o.append((n,'off' if v=='on' else 'on'))
            elif t=='enum': o+=[(n,e) for e in en if e!=v]
            else:
                x=num(v); cand={x/4,x*4} if x else set()
                for z in sorted(cand):
                    if t=='integer': z=int(z)
                    if num(lo)<=z<=num(hi) and z!=x: o.append((n,str(z)))
        return o
    def run(s,q,cfg,limit=None):
        want=dict(cfg); 
        if limit: want['statement_timeout']=str(max(5,int(limit*1000)))
        sets=[f"set {k}='{v}'" for k,v in want.items() if s.now.get(k,s.base[k])!=v]+[f"set {k}='{s.base[k]}'" for k in s.now if k not in want and s.now[k]!=s.base[k]]
        t=s.cpu()
        try:
            if sets: s.c.execute(';'.join(sets))
            s.now=want; r=s.c.execute(q,prepare=False).fetchall(); ok=True
        except s.err as e: r,ok=str(e),False
        return r,s.cpu()-t,ok

    def probe(s,q,cfg):
        r,c,ok=s.run('explain (costs off) '+q,cfg); return (hash(str(r)) if ok else None),c

class Duck:
    def __init__(s,db):
        s.c=duckdb.connect(BASE+db+'.db',read_only=True,config={'threads':1}); s.now={}
        s.base=dict(s.c.execute("select name,value from duckdb_settings()").fetchall()); s.off=s.base.get('disabled_optimizers') or ''
    def options(s):
        o=[('disabled_optimizers',r[0]) for r in s.c.execute("select name from duckdb_optimizers()").fetchall()]
        skip=re.compile(r'thread|path|dir|secret|key|allow|enable_ext|autoinstall|autoload|autocheck|progress|profil|log|http|proxy|user|pass|lock|storage|encrypt|schema|search|temp|time|calendar|error|debug|order|collation|null|ca_|wal|checkpoint|memory|block|version|arrow|lambda|identifier|ieee|integer_division|cast|extension|streaming|explain|python|home|file|access|catalog|custom|variant|geometry|dialect',re.I)
        for n,v,t in s.c.execute("select name,value,input_type from duckdb_settings() where scope is not null order by name").fetchall():
            if skip.search(n): continue
            if t=='BOOLEAN': c=['false' if v=='true' else 'true']
            elif num(v) is not None and num(v)>0: c=[str(int(num(v)//4)) if 'INT' in t else str(num(v)/4), str(int(num(v)*4)) if 'INT' in t else str(num(v)*4)]
            else: continue
            for z in c:
                try: s.c.execute(f"set {n}='{z}'"); o.append((n,z))
                except Exception: pass
                try: s.c.execute(f"reset {n}")
                except Exception: pass
        return o
    def run(s,q,cfg,limit=None):
        want=dict(cfg); t=time.process_time(); tm=None
        try:
            for k in set(want)|set(s.now):
                if want.get(k)!=s.now.get(k): s.c.execute(f"set {k}='{want[k]}'" if k in want else f"reset {k}")
            s.now=want
            if limit: tm=threading.Timer(max(limit,.005),s.c.interrupt); tm.start()
            r=s.c.execute(q).fetchall(); ok=True
        except Exception as e: r,ok=str(e),False
        finally:
            if tm: tm.cancel(); tm.join()
        return r,time.process_time()-t,ok
def probe(s,q,cfg):
        r,c,ok=s.run('explain '+q,cfg); return (hash(re.sub(r'~?[\d,]+ rows?','',str(r))) if ok else None),c
Duck.probe=probe
ENG={'pg':PG,'duck':Duck}
