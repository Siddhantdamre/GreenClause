"""Building outlines and heights for the three cities, from Overture Maps. Run inside WORKDIR (needs pyarrow, shapely)."""
import pyarrow.fs as fs, pyarrow.parquet as pq, pyarrow.compute as pc, math, json, pickle, os
from concurrent.futures import ThreadPoolExecutor
from shapely import wkb
from shapely.geometry import Polygon
s=fs.S3FileSystem(anonymous=True,region='us-west-2')
fl=[f.path for f in s.get_file_info(fs.FileSelector('overturemaps-us-west-2/release/2026-12-16.0/theme=buildings/type=building'))]
P=dict(tokyo=(35.652,139.765,9),paris=(48.8915,2.2385,8),miami=(25.775,-80.185,9))
B={k:(lo-km/2/(111.32*math.cos(math.radians(la))),la-km/2/110.95,lo+km/2/(111.32*math.cos(math.radians(la))),la+km/2/110.95) for k,(la,lo,km) in P.items()}
def foot(p):
    m=pq.ParquetFile(s.open_input_file(p)).metadata; ix={m.schema.column(i).path:i for i in range(m.num_columns)}; o=[]
    for r in range(m.num_row_groups):
        g=m.row_group(r); st=lambda n:g.column(ix['bbox.'+n]).statistics
        o.append((st('xmin').min,st('ymin').min,st('xmax').max,st('ymax').max))
    return p,o
if not os.path.exists('foot.pkl'):
    with ThreadPoolExecutor(32) as ex: F=list(ex.map(foot,fl))
    pickle.dump(F,open('foot.pkl','wb'))
F=pickle.load(open('foot.pkl','rb'))
for k,b in B.items():
    J=[(p,r) for p,o in F for r,q in enumerate(o) if q[0]<b[2] and q[2]>b[0] and q[1]<b[3] and q[3]>b[1]]
    print(k,len(J),flush=True)
    def rd(j):
        t=pq.ParquetFile(s.open_input_file(j[0])).read_row_group(j[1],columns=['height','num_floors','geometry','bbox','is_underground'])
        bx=t['bbox'].combine_chunks(); m=pc.and_(pc.and_(pc.less(bx.field('xmin'),b[2]),pc.greater(bx.field('xmax'),b[0])),pc.and_(pc.less(bx.field('ymin'),b[3]),pc.greater(bx.field('ymax'),b[1])))
        return t.filter(m).select(['height','num_floors','geometry','is_underground']).to_pylist()
    with ThreadPoolExecutor(8) as ex: R=[x for l in ex.map(rd,J) for x in l]
    pickle.dump((b,R),open(f'b_{k}.pkl','wb')); print(k,len(R),sum(1 for x in R if x['height']),max((x['height'] or 0) for x in R),flush=True)
