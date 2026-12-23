import sys,json; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from engines import *
json.dump({s:queries(s) for s in('tpch','tpcds')},open('/tmp/ep/hard/q.json','w'))
