"""Export the fitted study models to site/data/model.json for the web app.

Reads the analysis outputs (report_analysis.json, mgmt_model.json, decision_calibration.json,
snake_sar.json) so the app uses exactly the coefficients published in the paper.
Run after any refit:  python3 -I pipeline/build_model.py
"""
import json, os, statistics as st
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(R, 'analysis')
ra = json.load(open(os.path.join(A, 'report_analysis.json')))
mm = json.load(open(os.path.join(A, 'mgmt_model.json')))
dc = json.load(open(os.path.join(A, 'decision_calibration.json')))
sn = json.load(open(os.path.join(A, 'snake_sar.json')))

KEY = {'Winter PDO (Dec-Mar)': 'pdo_winter', 'Spring river temperature (Lower Granite)': 'lwg_temp',
       'June juvenile Chinook catch': 'jsoes', 'Southern (warm-water) copepods': 'copepods_south'}
COLKEY = {'LWG water temp Apr15-Jun15 (C)': 'lwg_temp', 'LWG spill % Apr15-Jun15': 'lwg_spill', 'PITPH': 'pitph',
          'LWG flow Apr15-Jun15 (kcfs)': 'lwg_flow', 'June yearling Chinook catch (JSOES)': 'jsoes'}
USE = {'Chinook': ['Tier 4 (winter)', 'Tier 3 (July)', 'Tier 1 (April)'],  # Chinook skips Tier 2 (adds no out-of-sample skill)
       'Steelhead': ['Tier 4 (winter)', 'Tier 2 (mid-June)', 'Tier 1 (April)']}
out = {'version': 'study v2.0 draft (CSS 2026 record, powerhouse passages; December 2026)', 'fit_years': '1994-2023', 'species': {}}
for sp in ('Chinook', 'Steelhead'):
    tiers = []
    for t in USE[sp]:
        m = ra['tiers'][sp][t]
        tiers.append({'name': t, 'inputs': [KEY[i] for i in m['inputs']], 'intercept': m['intercept'],
                      'coef': [m['coef'][i] for i in m['inputs']], 'resid_sd': m['resid_sd'], 'fit_r2': m['r2'],
                      'loo_r2': m['loo_r2'], 'n': m['n'], 'years': m['years']})
    M = mm[sp]
    stages = {k: {'b': v['b'], 'cols': [COLKEY[c] for c in v['cols']], 'r2': v['r2'], 'loo': v['loo'], 'n': v['n'], 'years': v['years']}
              for k, v in M['models'].items()}
    dec = {int(k): x for k, x in json.load(open(os.path.join(A, 'css_decomp.json')))[sp].items() if int(k) <= 2023}
    import csv as _csv
    _Y = {int(r['smolt year']): r for r in _csv.DictReader(open(os.path.join(A, 'ocean_years.csv')))}
    avg_pT = sum(x['pT'] for x in dec.values()) / len(dec)   # unrounded, as in mgmt_model.py
    _sp = [float(_Y[y]['LWG spill % Apr15-Jun15']) for y in dec if _Y[y].get('LWG spill % Apr15-Jun15')]
    avg_spill = sum(_sp) / len(_sp); spill_hi = max(_sp)
    assert abs(avg_pT - M['avg_pT']) < 0.006 and abs(avg_spill - M['avg_spill']) < 0.06
    assert all(c in COLKEY for v in M['models'].values() for c in v['cols'])
    ser = sn['Spring/summer Chinook' if sp == 'Chinook' else 'Steelhead']['series']
    out['species'][sp] = {'tiers': tiers, 'stages': stages, 'avg_pT': avg_pT, 'avg_spill': avg_spill,
                          'spill_max_fit': spill_hi, 'avg_pitph': M['avg_pitph'], 'pitph_min_fit': M['pitph_min_fit'], 'median_sar': round(st.median(v for y, v in ser.items() if int(y) <= 2023), 3),
                          'history': {y: v for y, v in ser.items() if int(y) <= 2023}}
out['modes'] = {'average': None, 'barge': {'pT': 0.95, 'spill': 15.0}, 'inriver': {'pT': 0.10, 'spill': None}, 'poor': {'pT': 0.05, 'spill': 10.0}, 'flex60': {'pT': 0.10, 'spill': 60.0}}
out['barge_survival'] = 0.98
out['thresholds'] = {'flow_kcfs': 105, 'temp_c': 12.0, 'borderline_temp': 0.3, 'borderline_flow': 10}
out['decision'] = {k: {kk: v[kk] for kk in ('flow_slope', 'flow_int', 'flow_sd', 'temp_window_end', 'temp_offset', 'temp_offset_sd', 'agree', 'n')} for k, v in dc.items()}
json.dump(out, open(os.path.join(R, 'site', 'data', 'model.json'), 'w'), indent=1)
print('wrote site/data/model.json')

# ---- calibration tables for in-season projections (DART daily + NWRFC archived forecasts)
import csv, datetime as dt
import numpy as np
Y = {int(r['smolt year']): r for r in csv.DictReader(open(os.path.join(A, 'ocean_years.csv')))}
def daily(y):
    out = {}
    p = os.path.join(A, 'dart_env', f'LWG-{y}.csv')
    if not os.path.exists(p): return out
    for r in csv.DictReader(open(p)):
        d = r.get('Date') or ''
        if len(d) != 10: continue
        try: out[d[5:]] = float(r['Temperature (C)'])
        except (ValueError, TypeError, KeyError): pass
    return out
D = {y: daily(y) for y in range(1994, 2027)}
offs = {}
day = dt.date(2001, 4, 21)
while day <= dt.date(2001, 6, 14):
    md = day.strftime('%m-%d'); o = []
    for y in range(1994, 2027):
        full = Y[y]['LWG water temp Apr15-Jun15 (C)']
        part = [v for k, v in D[y].items() if '04-15' <= k <= md]
        if full and len(part) >= 5: o.append(float(full) - sum(part) / len(part))
    if len(o) >= 10: offs[md] = [round(float(np.mean(o)), 3), round(float(np.std(o, ddof=1)), 3), len(o)]
    day += dt.timedelta(days=1)
def fc(wy, md):
    p = os.path.join(A, 'nwrfc', f'ESP10-{wy}.txt')
    if not os.path.exists(p): return None
    L = [l.strip().split(',') for l in open(p)]
    L = [l for l in L if len(l) > 6 and l[1][:4] == str(wy) and l[1][5:] <= md]
    if not L: return None
    v = [float(x) for x in max(L, key=lambda l: l[1])[5:]]; return v[len(v) // 2]
cal = {}
for md in ('01-01', '02-01', '03-01', '03-15', '04-01', '04-15', '05-01', '05-15', '06-01'):
    xs, ys = [], []
    for wy in range(2005, 2027):
        f = fc(wy, md)
        if f: xs.append(f); ys.append(float(Y[wy]['LWG flow Apr15-Jun15 (kcfs)']))
    if len(xs) >= 10:
        b = np.polyfit(xs, ys, 1); sd = float(np.std(np.array(ys) - np.polyval(b, xs), ddof=2))
        cal[md] = {'slope': round(float(b[0]), 6), 'int': round(float(b[1]), 2), 'sd': round(sd, 2), 'n': len(xs), 'r': round(float(np.corrcoef(xs, ys)[0, 1]), 3)}
out['temp_offsets'] = offs
out['flow_calibration'] = cal
out['flow_climatology'] = {'median': round(float(np.median([float(Y[y]['LWG flow Apr15-Jun15 (kcfs)']) for y in range(1994, 2027)])), 1),
                           'sd': round(float(np.std([float(Y[y]['LWG flow Apr15-Jun15 (kcfs)']) for y in range(1994, 2027)], ddof=1)), 1)}
tt = [float(Y[y]['LWG water temp Apr15-Jun15 (C)']) for y in range(1994, 2027) if Y[y]['LWG water temp Apr15-Jun15 (C)']]
out['temp_climatology'] = {'median': round(float(np.median(tt)), 2), 'sd': round(float(np.std(tt, ddof=1)), 2)}
hist = {}
for y in range(1994, 2027):
    r = Y[y]; g = lambda c: float(r[c]) if r.get(c) else None
    hist[y] = {'pdo_winter': g('PDO prior Dec-Mar'), 'lwg_temp': g('LWG water temp Apr15-Jun15 (C)'), 'lwg_flow': g('LWG flow Apr15-Jun15 (kcfs)'),
               'lwg_spill': g('LWG spill % Apr15-Jun15'), 'jsoes': g('June yearling Chinook catch (JSOES)'), 'copepods_south': g('Southern copepods May-Sep')}
out['history_inputs'] = hist
json.dump(out, open(os.path.join(R, 'site', 'data', 'model.json'), 'w'), indent=1)
print('calibration days', len(offs), 'flow calibrations', {k: (v['sd'], v['n']) for k, v in cal.items()})


# ---- v2.0: powerhouse passages (PITPH), collection limits, ranges, timing curve -------------------
import sys
sys.path.insert(0, A)
import pitph as PIT
pj = json.load(open(os.path.join(A, 'pitph.json')))
FIT = range(1994, 2024)
# each dam's Apr 15 - May 31 flow from the app's input (Lower Granite Apr 15 - Jun 15 flow), 1994-2023
dams = {}
for d in PIT.FILE:
    xs, ys = [], []
    for y in FIT:
        r = PIT.season(d, y); f = Y[y]['LWG flow Apr15-Jun15 (kcfs)']
        if r and f: xs.append(float(f)); ys.append(r[0])
    b = np.polyfit(xs, ys, 1); res = np.array(ys) - np.polyval(b, xs)
    dams[d] = {'flow_slope': round(float(b[0]), 4), 'flow_int': round(float(b[1]), 2), 'flow_sd': round(float(np.std(res, ddof=2)), 2),
               'snake': d in PIT.SNAKE}
out['pitph'] = {'source': 'CSS 2023 Annual Report, Chapter 8, Tables 8.2-8.3 (McCann et al. 2023); all surface weirs in service (2009 on)',
                'coef': PIT.COEF, 'dams': dams, 'low_spill_rule': 15, 'bon_ph1_share': 0.4, 'order': list(PIT.FILE),
                'weir_from': PIT.WEIR_FROM, 'cc_from': PIT.CC_FROM}
for y in out['history_inputs']:
    fl = {}
    for d in PIT.FILE:
        r = PIT.season(d, int(y))
        if r: fl[d] = round(r[0], 4)
    out['history_inputs'][y]['dam_flows'] = fl if len(fl) == len(PIT.FILE) else None
for sp in ('Chinook', 'Steelhead'):
    out['species'][sp]['pitph_max_fit'] = max(pj[sp][str(y)]['pitph'] for y in FIT if str(y) in pj[sp])
    for y in out['history_inputs']:
        v = pj[sp].get(str(y))
        out['history_inputs'][y]['pitph_' + sp.lower()] = v['pitph'] if v else None
# observed range of conditions, 1994-2023 (the app flags inputs outside it)
rng = {}
for k in ('lwg_flow', 'lwg_temp', 'pdo_winter', 'jsoes', 'copepods_south'):
    vals = [out['history_inputs'][y][k] for y in FIT if out['history_inputs'][y][k] is not None]
    rng[k] = [round(min(vals), 3), round(max(vals), 3)]
out['observed_range'] = rng
# within-season timing curve (smolt years 2019-2023 only)
tc = {}
_rows = list(csv.reader(open(os.path.join(A, 'timing', 'season_ratio_weekly.csv'))))
_h = _rows[0]
for r in _rows[1:]:   # columns: species, row, passage, T/C1, lo95, hi95, P(T>C1)
    d = dict(zip(_h[2:], r[2:]))
    tc.setdefault(r[0], []).append({'date': d['passage'], 'ratio': float(d['T/C1']), 'lo': float(d['lo95']), 'hi': float(d['hi95']), 'p_barge': float(d['P(T>C1)'])})
out['timing'] = {'years': '2019-2023', 'note': 'Data-limited: smolt years 2019-2023 only (PTAGIS); to be updated as 2024-2026 adults return (2027-2029).',
                 'comparison': 'barged vs collected-and-returned (C1) wild fish, adult return without jacks for Chinook; ratio at median spill and flow',
                 'curves': tc}
json.dump(out, open(os.path.join(R, 'site', 'data', 'model.json'), 'w'), indent=1)
print('v2.0 additions: dams', {d: (v['flow_slope'], v['flow_int']) for d, v in dams.items()}, 'ranges', rng)

# Stand-alone wild fall Chinook record (descriptive, not fitted): analysis/fall_chinook.py output
import shutil
fc = os.path.join(R, 'analysis', 'fall_chinook.json')
if os.path.exists(fc):
    shutil.copy(fc, os.path.join(R, 'site', 'data', 'fall_chinook.json'))
    print('wrote site/data/fall_chinook.json')
