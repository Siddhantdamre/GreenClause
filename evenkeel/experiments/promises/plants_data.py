"""plants_data.py OUT_DIR   US power plants measured two ways, by year: fuel burned (EIA-923) and stack monitors (EPA CEMS), from the PUDL v2026.9.0 release"""
import io, sys, time
from concurrent.futures import ProcessPoolExecutor
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq, requests
B, O, YEARS = 'https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/v2026.9.0/', sys.argv[1], range(2013, 2025)
class Remote(io.RawIOBase):                                                  # reads byte ranges, so only the needed columns are downloaded
    def __init__(self, url): self.s, self.u, self.p = requests.Session(), url, 0; self.n = int(self.s.head(url).headers['Content-Length'])
    def seek(self, o, w=0): self.p = [0, self.p, self.n][w] + o; return self.p
    def tell(self): return self.p
    def readable(self): return True
    def seekable(self): return True
    def read(self, k=-1):
        k = self.n - self.p if k < 0 else min(k, self.n - self.p)
        if k <= 0: return b''
        for t in range(5):
            try: r = self.s.get(self.u, headers={'Range': f'bytes={self.p}-{self.p + k - 1}'}, timeout=120); r.raise_for_status(); assert len(r.content) == k; break
            except Exception:
                if t == 4: raise
                time.sleep(2 ** t)
        self.p += k; return r.content
CEMS = B + 'core_epacems__hourly_emissions.parquet'; COL = ['plant_id_eia', 'year', 'co2_mass_measurement_code', 'co2_mass_tons', 'heat_content_mmbtu']
def part(groups):
    f = pq.ParquetFile(Remote(CEMS)); out = []
    for g in groups:
        d = f.read_row_group(g, columns=COL).to_pandas(); d['hours'] = 1
        out.append(d.groupby(['plant_id_eia', 'year', 'co2_mass_measurement_code'], dropna=False, observed=True)[['co2_mass_tons', 'heat_content_mmbtu', 'hours']].sum().reset_index())
    return pd.concat(out) if out else None
if __name__ == '__main__':
    f = pq.ParquetFile(Remote(B + 'core_eia923__monthly_generation_fuel.parquet')); d = f.read(columns=['plant_id_eia', 'report_date', 'energy_source_code', 'fuel_consumed_mmbtu']).to_pandas()
    d['year'] = pd.to_datetime(d.report_date).dt.year; d[d.year.isin(YEARS)].groupby(['plant_id_eia', 'year', 'energy_source_code'], observed=True).fuel_consumed_mmbtu.sum().reset_index().to_csv(O + '/fuel.csv', index=False)
    f = pq.ParquetFile(Remote(CEMS)); i = f.schema_arrow.names.index('year'); keep = []
    for g in range(f.metadata.num_row_groups):
        s = f.metadata.row_group(g).column(i).statistics
        if s is None or (s.max >= YEARS[0] and s.min < YEARS[-1] + 1): keep.append(g)
    print(len(keep), 'of', f.metadata.num_row_groups, 'row groups', flush=True); t = time.time()
    with ProcessPoolExecutor(8) as e: r = pd.concat([x for x in e.map(part, [keep[k:k + 2] for k in range(0, len(keep), 2)]) if x is not None])
    r[r.year.isin(YEARS)].groupby(['plant_id_eia', 'year', 'co2_mass_measurement_code'], dropna=False, observed=True).sum().reset_index().to_csv(O + '/stack.csv', index=False); print(round(time.time() - t), 's')
