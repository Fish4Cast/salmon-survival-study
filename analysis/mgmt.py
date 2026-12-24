"""Management levers: transport (CSS TIR), spill and hatchery, vs river conditions."""
import re, csv, json, math, numpy as np
# v2.0: CSS transport ratio (TIR) from the CSS 2026 draft report, Tables A.46 (wild Chinook) and
# A.57 (wild steelhead), extracted by css2026_extract.py; years CSS flags incomplete are excluded.
# (v1 parsed the 2021 report text, css/css2021.txt.)
T = {sp: {int(y): v for y, v in d.items()} for sp, d in json.load(open('css_tir.json')).items()}
yrs = {int(r['smolt year']): r for r in csv.DictReader(open('ocean_years.csv'))}
def v(y, c):
    x = yrs.get(y, {}).get(c, ''); return float(x) if x else None
cols = ['LWG flow Apr15-Jun15 (kcfs)', 'LWG water temp Apr15-Jun15 (C)', 'LWG spill % Apr15-Jun15', 'BON spill % Apr15-Jun15', 'Southern copepods May-Sep', 'PDO May-Sep']
out = {'tir': T, 'corr': {}}
for sp, d in T.items():
    out['corr'][sp] = {}
    for c in cols:
        ys = [y for y in d if y != 2001 and v(y, c) is not None]
        r = np.corrcoef(np.log([d[y] for y in ys]), [v(y, c) for y in ys])[0, 1]
        out['corr'][sp][c] = round(float(r), 2)
    # TIR by flow tercile and temp
    ys = sorted(y for y in d if v(y, cols[0]) is not None)
    for c, cuts in ((cols[0], (75, 100)), (cols[1], (11.0, 12.0))):
        g = {}
        for y in ys:
            x = v(y, c)
            if x is None: continue  # e.g. 2021 Lower Granite temperature missing in DART
            k = 'low' if x < cuts[0] else ('high' if x >= cuts[1] else 'mid')
            g.setdefault(k, []).append((y, d[y]))
        out.setdefault('groups', {}).setdefault(sp, {})[c] = {k: {'geomean_TIR': round(math.exp(np.mean([math.log(b) for a, b in vv])), 2), 'years': [a for a, b in vv]} for k, vv in g.items()}
# in-river SAR (DART LWG-I) vs spill after removing ocean (copepods)
def load(f):
    d = {}
    for r in csv.DictReader(open(f)):
        try:
            y, s, n, a = int(r['year']), float(r['meanSAR']), int(r['juvCount']), int(r['adultCount'])
            if n >= 300 and a >= 3 and s > 0 and y <= 2023: d[y] = s
        except (ValueError, KeyError, TypeError): pass
    return d
for sp, f in (('Chinook', 'sar/SR_Ch1_LWG-I_W.csv'), ('Steelhead', 'sar/SR_Sthd_LWG-I_W.csv')):
    d = load(f)
    ys = [y for y in d if v(y, 'Southern copepods May-Sep') is not None and v(y, 'BON spill % Apr15-Jun15') is not None and v(y, cols[1]) is not None]
    Y = np.log([d[y] for y in ys]); X = np.array([[1, v(y, 'Southern copepods May-Sep'), v(y, cols[1]), v(y, 'BON spill % Apr15-Jun15')] for y in ys])
    b, *_ = np.linalg.lstsq(X, Y, rcond=None)
    sd = np.std([v(y, 'BON spill % Apr15-Jun15') for y in ys])
    out.setdefault('spill_model', {})[sp] = {'years': f'{min(ys)}-{max(ys)}', 'n': len(ys), 'coef_per_10pct_spill': round(float(b[3]) * 10, 3), 'pct_change_per_10pct_spill': round(100 * (math.exp(float(b[3]) * 10) - 1), 1)}
# hatchery vs wild SAR at Bonneville (DART)
for sp, e in (('Snake spring/summer Chinook', 'SR_Ch1'), ('Snake steelhead', 'SR_Sthd'), ('Upper Columbia spring Chinook', 'UC_Ch1')):
    w = load(f'sar/{e}_BON_W.csv'); h = load(f'sar/{e}_BON_H.csv'); ys = sorted(set(w) & set(h))
    if ys:
        out.setdefault('hatchery', {})[sp] = {'years': f'{ys[0]}-{ys[-1]}', 'wild_median': round(float(np.median([w[y] for y in ys])), 2), 'hatchery_median': round(float(np.median([h[y] for y in ys])), 2),
                                             'r_log': round(float(np.corrcoef(np.log([w[y] for y in ys]), np.log([h[y] for y in ys]))[0, 1]), 2)}
json.dump(out, open('mgmt.json', 'w'), indent=1)
print(json.dumps({k: out[k] for k in ('corr', 'groups', 'spill_model', 'hatchery')}, indent=1))
