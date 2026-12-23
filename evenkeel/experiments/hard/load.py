import duckdb,psycopg,os,time,sys
base='/tmp/ep/hard/db'; os.makedirs(base,exist_ok=True)
H={'region':'r_regionkey','nation':'n_nationkey','supplier':'s_suppkey','customer':'c_custkey','part':'p_partkey','partsupp':'ps_partkey,ps_suppkey','orders':'o_orderkey','lineitem':'l_orderkey,l_linenumber'}
for s,gen in(('tpch','dbgen'),('tpcds','dsdgen')):
    f=f'{base}/{s}.db'
    if not os.path.exists(f):
        c=duckdb.connect(f); c.execute(f'load {s}'); c.execute(f'call {gen}(sf=0.1)'); c.execute('checkpoint'); c.close()
    c=duckdb.connect(f,read_only=True); c.execute(f'load {s}')
    a=psycopg.connect('host=/tmp/epg user=postgres dbname=postgres',autocommit=True); a.execute(f'drop database if exists {s}'); a.execute(f'create database {s}')
    p=psycopg.connect(f'host=/tmp/epg user=postgres dbname={s}',autocommit=True); t0=time.time()
    for (t,) in c.execute("select table_name from duckdb_tables() where not internal").fetchall():
        cols=c.execute("select column_name,data_type from duckdb_columns() where table_name=? order by column_index",[t]).fetchall()
        p.execute(f'create table {t}('+','.join(f'"{n}" {d}' for n,d in cols)+')')
        csv=f'{base}/{s}_{t}.csv'; c.execute(f"copy {t} to '{csv}' (header false)")
        with open(csv,'rb') as h, p.cursor().copy(f"copy {t} from stdin (format csv)") as cp:
            while b:=h.read(1<<20): cp.write(b)
        os.remove(csv); names=[n for n,_ in cols]
        # keys: declared primary key for TPC-H; for both, an index on every surrogate / foreign key column
        if s=='tpch': p.execute(f'alter table {t} add primary key ({H[t]})')
        for n in names:
            if (s=='tpch' and n.endswith('key')) or (s=='tpcds' and n.endswith('_sk')): p.execute(f'create index on {t}({n})')
        if s=='tpch':
            for n in names:
                if n.endswith('date'): p.execute(f'create index on {t}({n})')
    p.execute('vacuum analyze'); print(s,time.time()-t0,p.execute('select pg_size_pretty(pg_database_size(current_database()))').fetchone())
