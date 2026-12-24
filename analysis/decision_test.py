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

# ---- v2.0: test the early read against Model B's own Chinook call (not a fixed 105 kcfs / 12 C rule) ----
# Model B (mgmt_model.json) picks barge vs in-river from flow, temperature and powerhouse passages. Here the
# same comparison is run with the projected flow and temperature. Powerhouse passages for each mode's spill use
# that year's dam flows (pitph.pitph_at); their flow sensitivity is small next to spill's.
import math, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitph as PIT
M = mm['Chinook']['models']; inv = lambda x: 1 / (1 + math.exp(-x))
def call(y, flow, temp):
    D = math.exp(M['d']['b'][0] + M['d']['b'][1] * flow)
    def SR(spill): return inv(M['sr']['b'][0] + M['sr']['b'][1] * temp + M['sr']['b'][2] * PIT.pitph_at('Chinook', y, spill))
    barge = 0.95 * 0.98 * D + 0.05 * SR(15.0); river = 0.10 * 0.98 * D + 0.90 * SR(40.0)
    return 'barge' if barge >= river else 'river'
v2 = {}
for md, tb in (('04-15', '04-22'), ('05-01', '04-30'), ('05-15', '05-15')):
    c = out[md]; ag = n = 0; miss = []
    for wy in range(2005, 2027):
        ft = Y[wy]['LWG water temp Apr15-Jun15 (C)']; f = fc(wy, md); t = tw(wy, tb)
        if not ft or f is None or t is None: continue
        full = call(wy, float(Y[wy]['LWG flow Apr15-Jun15 (kcfs)']), float(ft))
        early = call(wy, c['flow_slope'] * f + c['flow_int'], t + c['temp_offset'])
        n += 1; ag += full == early
        if full != early: miss.append((wy, full, early))
    v2[md] = {'agree': ag, 'n': n, 'miss': miss}
    print('v2 model call', md, 'agree', ag, '/', n, miss)
# observed season flow with the May 15 temperature projection, all years
c = out['05-15']; ag = n = 0; miss = []
for y in range(1994, 2027):
    ft = Y[y]['LWG water temp Apr15-Jun15 (C)']; t = tw(y, '05-15')
    if not ft or t is None: continue
    fl = float(Y[y]['LWG flow Apr15-Jun15 (kcfs)'])
    full = call(y, fl, float(ft)); early = call(y, fl, t + c['temp_offset'])
    n += 1; ag += full == early
    if full != early: miss.append(y)
v2['observed_flow_0515'] = {'agree': ag, 'n': n, 'miss': miss}
print('v2 observed flow + May 15 temp', ag, '/', n, miss)
full_calls = {y: call(y, float(Y[y]['LWG flow Apr15-Jun15 (kcfs)']), float(Y[y]['LWG water temp Apr15-Jun15 (C)']))
              for y in range(1994, 2027) if Y[y]['LWG water temp Apr15-Jun15 (C)']}
v2['full_season_calls_river'] = [y for y, c_ in full_calls.items() if c_ == 'river']
print('v2 full-season in-river years', v2['full_season_calls_river'])
json.dump(v2, open('decision_test_v2.json', 'w'), indent=1)
