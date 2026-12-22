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
COLKEY = {'LWG water temp Apr15-Jun15 (C)': 'lwg_temp', 'LWG spill % Apr15-Jun15': 'lwg_spill',
          'LWG flow Apr15-Jun15 (kcfs)': 'lwg_flow', 'June yearling Chinook catch (JSOES)': 'jsoes'}
USE = {'Chinook': ['Tier 4 (winter)', 'Tier 3 (July)', 'Tier 1 (April)'],  # Chinook skips Tier 2 (adds no out-of-sample skill)
       'Steelhead': ['Tier 4 (winter)', 'Tier 2 (mid-June)', 'Tier 1 (April)']}
out = {'version': 'study v1.0 (December 2026)', 'species': {}}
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
    dec = {int(k): x for k, x in json.load(open(os.path.join(A, 'css_decomp.json')))[sp].items() if int(k) <= 2018}
    import csv as _csv
    _Y = {int(r['smolt year']): r for r in _csv.DictReader(open(os.path.join(A, 'ocean_years.csv')))}
    avg_pT = sum(x['pT'] for x in dec.values()) / len(dec)   # unrounded, as in mgmt_model.py
    _sp = [float(_Y[y]['LWG spill % Apr15-Jun15']) for y in dec if _Y[y].get('LWG spill % Apr15-Jun15')]
    avg_spill = sum(_sp) / len(_sp); spill_hi = max(_sp)
    assert abs(avg_pT - M['avg_pT']) < 0.006 and abs(avg_spill - M['avg_spill']) < 0.06
    ser = sn['Spring/summer Chinook' if sp == 'Chinook' else 'Steelhead']['series']
    out['species'][sp] = {'tiers': tiers, 'stages': stages, 'avg_pT': avg_pT, 'avg_spill': avg_spill,
                          'spill_max_fit': spill_hi, 'median_sar': round(st.median(v for y, v in ser.items() if int(y) <= 2023), 3),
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
