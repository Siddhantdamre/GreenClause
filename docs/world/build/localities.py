"""Named places in India from Overture Maps. Run inside WORKDIR/gz; writes localities.json."""
import pyarrow.fs as fs, pyarrow.parquet as pq, pyarrow.dataset as ds, pyarrow.compute as pc, json
s=fs.S3FileSystem(anonymous=True,region='us-west-2')
d=ds.dataset('overturemaps-us-west-2/release/2026-12-16.0/theme=divisions/type=division',filesystem=s)
t=d.to_table(columns=['names','region','subtype','bbox'],filter=(pc.field('country')=='IN')).to_pylist()
o=[[r['names']['primary'],(r['names'].get('common') or [])and next((v for k,v in r['names']['common'] if k=='en'),None) or None,r['region'],r['subtype'],round(r['bbox']['ymin'],4),round(r['bbox']['xmin'],4)] for r in t if r['names']]
json.dump(o,open('localities.json','w'),ensure_ascii=False); print(len(o)); from collections import Counter; print(Counter(x[3] for x in o), o[:4], Counter(x[2] for x in o).most_common(5))
