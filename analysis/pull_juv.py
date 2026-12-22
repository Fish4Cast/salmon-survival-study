import json, os, subprocess, concurrent.futures as cf
import os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'pit')
jobs=[('GRJ',y) for y in range(1998,2026)]+[('GRA',y) for y in range(1998,2016)]+[(s,y) for s in ('BO1','BO2','BO3','BO4') for y in range(2002,2016)]
def one(a):
    site,yr=a; f=f'{OUT}/{site}-{yr}.json'
    if os.path.exists(f): return
    tmp=f'{OUT}/.{site}-{yr}.raw'
    r=subprocess.run(['curl','-s','--max-time','1500','-o',tmp,'-w','%{http_code}',f'https://api.ptagis.org/data/interrogation/site/{site}/year/{yr}/observations'],capture_output=True,text=True)
    code=r.stdout.strip(); t={}
    try:
        if code=='200':
            for o in json.load(open(tmp)):
                k=o['tagCode']; d=o['timeStamp'][:10]
                if k not in t or d<t[k]: t[k]=d
        json.dump({'code':code,'tags':t},open(f,'w'))
    except Exception as e: print('fail',site,yr,code,e,flush=True)
    finally:
        if os.path.exists(tmp): os.remove(tmp)
    print(site,yr,code,len(t),flush=True)
with cf.ThreadPoolExecutor(2) as ex: list(ex.map(one,jobs))
print('ALL DONE')
