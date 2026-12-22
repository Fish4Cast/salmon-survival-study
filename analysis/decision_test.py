import csv,json,statistics as st,numpy as np
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
mm=json.load(open('mgmt_model.json'))
Y={int(r['smolt year']):r for r in csv.DictReader(open('ocean_years.csv'))}
def tw(y,b):
    L=[]
    for r in csv.DictReader(open(f'dart_env/LWG-{y}.csv')):
        d=r.get('Date') or ''
        if len(d)==10 and '04-15'<=d[5:]<=b:
            try:L.append(float(r['Temperature (C)']))
            except: pass
    return st.mean(L) if len(L)>=5 else None
def fc(wy,md):
    L=[l.strip().split(',') for l in open(f'nwrfc/ESP10-{wy}.txt')]
    L=[l for l in L if l[1][:4]==str(wy) and l[1][5:]<=md]
    if not L: return None
    v=[float(x) for x in max(L,key=lambda l:l[1])[5:]]; return v[len(v)//2]
out={}
for md,tb in (('04-15','04-22'),('05-01','04-30'),('05-15','05-15')):
    # calibration (flow) and temp offset
    xs,ys=[],[]
    for wy in range(2005,2027):
        f=fc(wy,md); 
        if f: xs.append(f); ys.append(float(Y[wy]['LWG flow Apr15-Jun15 (kcfs)']))
    b=np.polyfit(xs,ys,1); fsd=float(np.std(np.array(ys)-np.polyval(b,xs),ddof=2))
    off=[float(Y[y]['LWG water temp Apr15-Jun15 (C)'])-tw(y,tb) for y in range(1994,2027) if Y[y]['LWG water temp Apr15-Jun15 (C)'] and tw(y,tb)]
    o=st.mean(off); osd=st.stdev(off)
    ag=n=0; miss=[]
    for wy in range(2005,2027):
        ft=Y[wy]['LWG water temp Apr15-Jun15 (C)']; f=fc(wy,md); t=tw(wy,tb)
        if not ft or f is None or t is None: continue
        full='river' if float(Y[wy]['LWG flow Apr15-Jun15 (kcfs)'])>105 and float(ft)<12 else 'barge'
        pf=np.polyval(b,f); pt=t+o; early='river' if pf>105 and pt<12 else 'barge'
        n+=1; ag+=full==early
        if full!=early: miss.append((wy,round(pf),round(pt,2),round(float(Y[wy]['LWG flow Apr15-Jun15 (kcfs)'])),float(ft)))
    out[md]={'flow_slope':b[0],'flow_int':b[1],'flow_sd':fsd,'temp_window_end':tb,'temp_offset':o,'temp_offset_sd':osd,'agree':ag,'n':n,'miss':miss}
    print(md,'flow sd',round(fsd,1),'temp offset',round(o,2),'±',round(osd,2),'agree',ag,'/',n,miss)
json.dump(out,open('decision_calibration.json','w'),indent=1)
