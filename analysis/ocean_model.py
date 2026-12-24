"""Snake River wild SAR (Lower Granite smolt -> Lower Granite adult) vs ocean and river conditions, by smolt year.

Ocean entry is spring/summer of the smolt year. All indices are aligned to that year.
Run: python3 -I ocean_model.py  (writes ocean_years.csv and ocean_results.json)
"""
import csv, json, math, glob, os
from collections import defaultdict
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
O = os.path.join(H, 'ocean')


def rows(f):
    r = list(csv.DictReader(open(os.path.join(O, f))))
    return r[1:]  # ERDDAP units row


def ym(t):
    return int(t[:4]), int(t[5:7])


def mon_mean(vals, months):
    """vals: {(y,m): v} -> {y: mean over months}"""
    by = defaultdict(list)
    for (y, m), v in vals.items():
        if m in months and v is not None and not math.isnan(v):
            by[y].append(v)
    return {y: sum(v) / len(v) for y, v in by.items() if len(v) >= max(1, len(months) - 1)}


V = {}  # name -> {year: value}

# PDO (NCEI ERSST v5): year then 12 months
pdo = {}
for ln in open(os.path.join(O, 'pdo.dat')):
    p = ln.split()
    if p and p[0].isdigit() and len(p) >= 13:
        for m in range(12):
            v = float(p[m + 1])
            if abs(v) < 90: pdo[(int(p[0]), m + 1)] = v
V['PDO May-Sep'] = mon_mean(pdo, range(5, 10))
V['PDO prior Dec-Mar'] = {y: v for y, v in ((y + 1, v) for y, v in mon_mean({(y + (1 if m == 12 else 0), m): v for (y, m), v in pdo.items()}, [12, 1, 2, 3]).items())}
V['PDO prior Dec-Mar'] = mon_mean({(y + (1 if m == 12 else 0), m): v for (y, m), v in pdo.items()}, [12, 1, 2, 3])

# ONI (PSL): year then 12 values
oni = {}
for ln in open(os.path.join(O, 'oni.dat')):
    p = ln.split()
    if len(p) == 13 and p[0].isdigit():
        for m in range(12):
            v = float(p[m + 1])
            if v > -90: oni[(int(p[0]), m + 1)] = v
V['ONI Jan-Jun'] = mon_mean(oni, range(1, 7))

# NPGO
npgo = {}
for ln in open(os.path.join(O, 'npgo.txt')):
    p = ln.split()
    if len(p) == 3 and p[0].isdigit():
        npgo[(int(p[0]), int(p[1]))] = float(p[2])
V['NPGO May-Sep'] = mon_mean(npgo, range(5, 10))

# Bakun upwelling 45N monthly (erdUI45mo)
ui = {}
for r in list(csv.DictReader(open(os.path.join(O, 'ui45.csv'))))[1:]:
    ui[ym(r['time'])] = float(r['upwelling_index'])
V['Upwelling 45N Apr-Jun'] = mon_mean(ui, range(4, 7))

# CUTI / BEUTI 45N
for f, k, nm in [('cciea_OC_CUTI.csv', 'cuti', 'CUTI 45N Apr-Jul'), ('cciea_OC_BEUTI.csv', 'beuti', 'BEUTI 45N Apr-Jul')]:
    d = {ym(r['time']): float(r[k]) for r in rows(f) if r['lat'] == '45N' and r[k] not in ('', 'NaN')}
    V[nm] = mon_mean(d, range(4, 8))

# Spring transition, upwelling season length, total upwelling at 45N (annual)
for f, k, nm in [('cciea_OC_STI.csv', 'sti', 'Spring transition 45N (day)'), ('cciea_OC_LUSI.csv', 'lusi', 'Upwelling season 45N (days)'), ('cciea_OC_TUMI.csv', 'tumi', 'Total upwelling 45N')]:
    V[nm] = {int(r['time'][:4]): float(r[k]) for r in rows(f) if '45N' in r['lat'] and r[k] not in ('', 'NaN')}

# Habitat compression 43.5-48N
d = {ym(r['time']): float(r['hci']) for r in rows('cciea_OC_HCI.csv') if '43.5-48N' in r['region'] and r['hci'] not in ('', 'NaN')}
V['Habitat compression OR/WA May-Sep'] = mon_mean(d, range(5, 10))

# Copepods off Newport (NH05), monthly biomass anomalies
for coh, nm in [('NH05 NorthernBiomassAnomaly', 'Northern copepods May-Sep'), ('NH05 SouthernBiomassAnomaly', 'Southern copepods May-Sep')]:
    d = defaultdict(list)
    for r in rows('cciea_EI_COP.csv'):
        if r['cohort'] == coh and r['biomass_anomaly'] not in ('', 'NaN'):
            d[ym(r['time'])].append(float(r['biomass_anomaly']))
    V[nm] = mon_mean({k: sum(v) / len(v) for k, v in d.items()}, range(5, 10))

# June juvenile salmon survey (JSOES), northern California Current
for sp, nm in [('Yearling Chinook', 'June yearling Chinook catch (JSOES)'), ('Juvenile sockeye', 'June juvenile sockeye catch (JSOES)')]:
    V[nm] = {int(r['time'][:4]): float(r['mean_density']) for r in rows('cciea_EI_FBN.csv') if r['species_group'] == sp and r['mean_density'] not in ('', 'NaN')}

# Marine heatwave: largest NE Pacific event area (CCIEA event list) active May-Sep.
# v2.0: no distance-to-coast filter. v1 kept only events within 400 km of the coast, which dropped
# the 2019 "Blob 2.0" (NEP2019c, 8.2 M km2, min. 525 km from the coast; Amaya et al. 2020).
# The v1 measure is kept as 'Marine heatwave area May-Sep, <=400 km (v1)' for comparison.
mhw = defaultdict(float); mhw400 = defaultdict(float)
for r in rows('cciea_OC_MHW_EV.csv'):
    try:
        y, m = ym(r['time']); dur = float(r['duration']); dist = float(r['min_dist_to_coast'])
    except ValueError:
        continue
    endm = m + dur / 30.0
    if m <= 9 and endm >= 5:
        mhw[y] = max(mhw[y], float(r['max_area']) / 1e6)
        if dist <= 400:
            mhw400[y] = max(mhw400[y], float(r['max_area']) / 1e6)
V['Marine heatwave area May-Sep (M km2)'] = {y: mhw.get(y, 0.0) for y in range(1983, 2027)}
V['Marine heatwave area May-Sep, <=400 km (v1)'] = {y: mhw400.get(y, 0.0) for y in range(1983, 2027)}

# River: Lower Granite and Bonneville, Apr 15 - Jun 15 means
E = os.path.join(H, 'dart_env')
for proj in ('LWG', 'BON', 'MCN'):
    acc = defaultdict(lambda: defaultdict(list))
    for f in glob.glob(os.path.join(E, proj + '-*.csv')):
        for r in csv.DictReader(open(f)):
            dt = r.get('Date') or ''
            if len(dt) < 10 or not dt[:4].isdigit(): continue
            m, d = int(dt[5:7]), int(dt[8:10])
            if not ((m == 4 and d >= 15) or m == 5 or (m == 6 and d <= 15)):
                continue
            y = int(dt[:4])
            for col, key in (('Outflow (kcfs)', 'flow'), ('Spill Percent (%)', 'spill'), ('Temperature (C)', 'temp'), ('Temp (Scroll Case) (C)', 'temp2')):
                try:
                    acc[key][y].append(float(r[col]))
                except (ValueError, KeyError, TypeError):
                    pass
    if proj in ('LWG', 'BON'):
        V[f'{proj} flow Apr15-Jun15 (kcfs)'] = {y: sum(v) / len(v) for y, v in acc['flow'].items() if len(v) > 40}
        V[f'{proj} spill % Apr15-Jun15'] = {y: sum(v) / len(v) for y, v in acc['spill'].items() if len(v) > 40}
    t = acc['temp'] if acc['temp'] else acc['temp2']
    tt = {y: sum(v) / len(v) for y, v in t.items() if len(v) > 40}
    if not tt or len(tt) < 15:
        tt = {y: sum(v) / len(v) for y, v in acc['temp2'].items() if len(v) > 40}
    V[f'{proj} water temp Apr15-Jun15 (C)'] = tt

# Responses: wild SAR by species and route
S = os.path.join(H, 'sar')
R = {}
for esu, sp in (('SR_Ch1', 'Spring/summer Chinook'), ('SR_Sthd', 'Steelhead'), ('SR_Ch3', 'Fall Chinook'), ('SR_Sock', 'Sockeye')):
    for route, rn in (('LWG', 'all'), ('LWG-T', 'transported'), ('LWG-I', 'in-river')):
        f = os.path.join(S, f'{esu}_{route}_W.csv')
        if not os.path.exists(f):
            continue
        d = {}
        for r in csv.DictReader(open(f)):
            try:
                y, s, n, a = int(r['year']), float(r['meanSAR']), int(r['juvCount']), int(r['adultCount'])
            except (ValueError, KeyError):
                continue
            if n >= 300 and a >= 3 and s > 0 and y <= 2023:  # 2024+ smolts still returning
                d[y] = s
        if len(d) >= 10:
            R[f'{sp} wild, {rn}'] = d


# The two "all routes" Snake series use the CSS record (FPC; full tagged population incl. fish passing
# undetected), v2.0: CSS 2026 draft report for every complete year (splice.py / css2026_extract.py). A detection-only rebuild
# (sar98.py) badly undercounted 2001 and pre-2006 steelhead, so it is not used.
_x = json.load(open(os.path.join(H, 'snake_sar.json')))
for nm, key in (('Spring/summer Chinook', 'Spring/summer Chinook wild, all'), ('Steelhead', 'Steelhead wild, all')):
    R[key] = {int(y): v for y, v in _x[nm]['series'].items() if int(y) <= 2023}

def corr(a, b):
    ys = sorted(set(a) & set(b))
    if len(ys) < 10: return None, len(ys)
    x = np.array([a[y] for y in ys]); z = np.array([b[y] for y in ys])
    return float(np.corrcoef(x, z)[0, 1]), len(ys)


out = {'corr': {}, 'models': {}}
for rn, rd in R.items():
    lr = {y: math.log(v) for y, v in rd.items()}
    out['corr'][rn] = {}
    for vn, vd in V.items():
        c, n = corr(lr, vd)
        if c is not None:
            out['corr'][rn][vn] = [round(c, 2), n]


def fit(rn, names):
    rd = R[rn]; ys = sorted(set(rd).intersection(*[set(V[n]) for n in names]))
    if len(ys) < len(names) + 6: return None
    X = np.array([[1.0] + [V[n][y] for n in names] for y in ys]); Y = np.array([math.log(rd[y]) for y in ys])
    mu = X[:, 1:].mean(0); sd = X[:, 1:].std(0); Xs = X.copy(); Xs[:, 1:] = (X[:, 1:] - mu) / sd
    b, *_ = np.linalg.lstsq(Xs, Y, rcond=None)
    res = Y - Xs @ b; r2 = 1 - res.var() / Y.var()
    # leave-one-year-out skill
    pe = []
    for i in range(len(ys)):
        m = np.ones(len(ys), bool); m[i] = False
        bi, *_ = np.linalg.lstsq(Xs[m], Y[m], rcond=None); pe.append(Y[i] - Xs[i] @ bi)
    q2 = 1 - np.var(pe) / Y.var()
    return {'years': f'{ys[0]}-{ys[-1]}', 'n': len(ys), 'r2': round(float(r2), 2), 'loo_r2': round(float(q2), 2),
            'std_coef': {n: round(float(c), 2) for n, c in zip(names, b[1:])}}


SETS = {
    'ocean only': ['PDO May-Sep', 'Northern copepods May-Sep'],
    'ocean + upwelling': ['PDO May-Sep', 'Northern copepods May-Sep', 'Spring transition 45N (day)'],
    'river only': ['LWG flow Apr15-Jun15 (kcfs)', 'LWG water temp Apr15-Jun15 (C)'],
    'ocean + river': ['PDO May-Sep', 'Northern copepods May-Sep', 'LWG flow Apr15-Jun15 (kcfs)', 'LWG water temp Apr15-Jun15 (C)'],
    'ocean + river + spill': ['PDO May-Sep', 'Northern copepods May-Sep', 'LWG flow Apr15-Jun15 (kcfs)', 'BON spill % Apr15-Jun15'],
}
for rn in R:
    out['models'][rn] = {k: fit(rn, v) for k, v in SETS.items()}

allyears = sorted(set().union(*[set(d) for d in V.values()]) | set().union(*[set(d) for d in R.values()]))
with open(os.path.join(H, 'ocean_years.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); cols = list(V) + list(R)
    w.writerow(['smolt year'] + cols)
    for y in allyears:
        if y < 1985: continue
        w.writerow([y] + [('%.3f' % (V[c] if c in V else R[c])[y]) if y in (V[c] if c in V else R[c]) else '' for c in cols])
json.dump(out, open(os.path.join(H, 'ocean_results.json'), 'w'), indent=1)
for rn in R:
    print('\n##', rn, len(R[rn]), 'yrs')
    for vn, (c, n) in sorted(out['corr'][rn].items(), key=lambda kv: -abs(kv[1][0]))[:9]:
        print(f'  {c:+.2f} (n={n})  {vn}')
    for k, m in out['models'][rn].items():
        if m: print(f'  [{k}] {m["years"]} R2={m["r2"]} LOO={m["loo_r2"]} {m["std_coef"]}')

print('\n==== focused two-factor models (ocean food web + river temperature)')
SETS2 = {'southern copepods': ['Southern copepods May-Sep'],
         'June juvenile Chinook catch': ['June yearling Chinook catch (JSOES)'],
         'LWG spring temp': ['LWG water temp Apr15-Jun15 (C)'],
         'copepods + LWG temp': ['Southern copepods May-Sep', 'LWG water temp Apr15-Jun15 (C)'],
         'copepods + LWG flow': ['Southern copepods May-Sep', 'LWG flow Apr15-Jun15 (kcfs)'],
         'copepods + temp + BON spill': ['Southern copepods May-Sep', 'LWG water temp Apr15-Jun15 (C)', 'BON spill % Apr15-Jun15']}
out['models2'] = {}
for rn in R:
    out['models2'][rn] = {k: fit(rn, v) for k, v in SETS2.items()}
    print('##', rn)
    for k, m in out['models2'][rn].items():
        if m: print(f'  [{k}] {m["years"]} R2={m["r2"]} LOO={m["loo_r2"]} {m["std_coef"]}')
json.dump(out, open(os.path.join(H, 'ocean_results.json'), 'w'), indent=1)
