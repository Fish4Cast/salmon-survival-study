"""Analysis for the Word report: effect sizes, tiered forecast models, compound-event table, age split."""
import csv, json, math, os
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
yrs = {int(r['smolt year']): r for r in csv.DictReader(open(os.path.join(H, 'ocean_years.csv')))}
snake = json.load(open(os.path.join(H, 'snake_sar.json')))
SAR = {'Chinook': {int(y): v for y, v in snake['Spring/summer Chinook']['series'].items() if int(y) <= 2023},
       'Steelhead': {int(y): v for y, v in snake['Steelhead']['series'].items() if int(y) <= 2023}}


def col(c):
    return {y: float(r[c]) for y, r in yrs.items() if r.get(c)}


# DART median juvenile arrival day and ocean-age counts
ARR, AGE = {}, {}
for sp, f in (('Chinook', 'SR_Ch1_LWG_W.csv'), ('Steelhead', 'SR_Sthd_LWG_W.csv')):
    ARR[sp] = {}; AGE[sp] = [0, 0, 0, 0]
    for r in csv.DictReader(open(os.path.join(H, 'sar', f))):
        try:
            y = int(r['year'])
            ARR[sp][y] = float(r['medianJuvArrivalDay'])
            if y <= 2021:
                for k in range(4): AGE[sp][k] += int(r[f'ocean{k}Count'])
        except (ValueError, KeyError, TypeError):
            pass

D = {  # label: (column or dict, sign: +1 if higher is good for fish)
    'Southern (warm-water) copepods': ('Southern copepods May-Sep', -1),
    'June juvenile Chinook catch': ('June yearling Chinook catch (JSOES)', +1),
    'Winter PDO (Dec-Mar)': ('PDO prior Dec-Mar', -1),
    'Summer PDO (May-Sep)': ('PDO May-Sep', -1),
    'Cool-water habitat off OR/WA': ('Habitat compression OR/WA May-Sep', +1),
    'Northern (cold-water) copepods': ('Northern copepods May-Sep', +1),
    'Marine heatwave area': ('Marine heatwave area May-Sep (M km2)', -1),
    'Spring river temperature (Lower Granite)': ('LWG water temp Apr15-Jun15 (C)', -1),
    'Spring river flow (Lower Granite)': ('LWG flow Apr15-Jun15 (kcfs)', +1),
    'Spill % (Bonneville)': ('BON spill % Apr15-Jun15', +1),
    'Coastal upwelling, Apr-Jun (45N)': ('Upwelling 45N Apr-Jun', +1),
    'Spring transition date': ('Spring transition 45N (day)', -1),
}
X = {k: col(c) for k, (c, s) in D.items()}
SIGN = {k: s for k, (c, s) in D.items()}


def uni(sp, k, x=None):
    x = x or X[k]; s = SAR[sp]
    ys = sorted(set(s) & set(x))
    if len(ys) < 10: return None
    a = np.array([x[y] for y in ys]); b = np.log([s[y] for y in ys])
    sd = a.std(); slope = np.polyfit(a, b, 1)[0]
    r = float(np.corrcoef(a, b)[0, 1])
    return {'n': len(ys), 'years': f'{ys[0]}-{ys[-1]}', 'r': round(r, 2), 'r2': round(r * r, 2),
            'pct_per_sd': round(100 * (math.exp(abs(slope) * sd) - 1)), 'sd': round(float(sd), 3), 'good_dir_match': (slope * SIGN.get(k, 1)) > 0}


eff = {}
for sp in SAR:
    eff[sp] = {k: uni(sp, k) for k in X}
    eff[sp]['Smolt arrival day (later = worse)'] = uni(sp, 'arr', ARR[sp])


def fit(sp, names, extra=None):
    s = SAR[sp]; src = {n: (extra or {}).get(n, X.get(n)) for n in names}
    ys = sorted(set(s).intersection(*[set(src[n]) for n in names]))
    Xm = np.array([[1] + [src[n][y] for n in names] for y in ys]); Y = np.log([s[y] for y in ys])
    b, *_ = np.linalg.lstsq(Xm, Y, rcond=None)
    res = Y - Xm @ b; sd = float(np.std(res, ddof=len(names) + 1))
    pe = []
    for i in range(len(ys)):
        m = np.ones(len(ys), bool); m[i] = False
        bi, *_ = np.linalg.lstsq(Xm[m], Y[m], rcond=None); pe.append(Y[i] - Xm[i] @ bi)
    pe = np.array(pe)
    # hit rate on above/below median
    med = np.median(Y); hit = float(np.mean(np.sign(Xm @ b - med) == np.sign(Y - med)))
    loohit = float(np.mean(np.sign((Y - pe) - med) == np.sign(Y - med)))
    pred = {}
    for y in range(1994, 2027):
        if all(y in src[n] for n in names):
            m = float(np.array([1] + [src[n][y] for n in names]) @ b)
            pred[y] = [round(math.exp(m), 3), round(math.exp(m - sd), 3), round(math.exp(m + sd), 3)]
    return {'inputs': names, 'n': len(ys), 'years': f'{ys[0]}-{ys[-1]}', 'intercept': round(float(b[0]), 4),
            'coef': {n: round(float(c), 4) for n, c in zip(names, b[1:])}, 'resid_sd': round(sd, 3),
            'r2': round(1 - float(res.var() / Y.var()), 2), 'loo_r2': round(1 - float(pe.var() / Y.var()), 2),
            'loo_hit': round(loohit, 2), 'median_sar': round(math.exp(float(med)), 3), 'pred': pred}


TIERS = {  # inputs known for smolt year Y by the date in the tier name; final tier = best out-of-sample model
    'Chinook': {
        'Tier 1 (April)': ['Winter PDO (Dec-Mar)'],
        'Tier 2 (mid-June)': ['Winter PDO (Dec-Mar)', 'Spring river temperature (Lower Granite)'],
        'Tier 3 (July)': ['June juvenile Chinook catch'],
        'Tier 4 (winter)': ['June juvenile Chinook catch', 'Southern (warm-water) copepods']},
    'Steelhead': {
        'Tier 1 (April)': ['Winter PDO (Dec-Mar)'],
        'Tier 2 (mid-June)': ['Winter PDO (Dec-Mar)', 'Spring river temperature (Lower Granite)'],
        'Tier 3 (July)': ['June juvenile Chinook catch', 'Spring river temperature (Lower Granite)'],
        'Tier 4 (winter)': ['Southern (warm-water) copepods', 'Spring river temperature (Lower Granite)']},
}
models = {sp: {t: fit(sp, n) for t, n in TIERS[sp].items()} for sp in SAR}
alt = {sp: {'copepods + temp': fit(sp, ['Southern (warm-water) copepods', 'Spring river temperature (Lower Granite)']),
            'catch + copepods': fit(sp, ['June juvenile Chinook catch', 'Southern (warm-water) copepods'])} for sp in SAR}

# compound table: sign-aligned z for ocean and river groups
def z(d):
    v = np.array(list(d.values())); m, s = v.mean(), v.std()
    return {y: (x - m) / s for y, x in d.items()}
Z = {k: {y: SIGN[k] * v for y, v in z(X[k]).items()} for k in X}
OCEAN = ['Southern (warm-water) copepods', 'June juvenile Chinook catch', 'Winter PDO (Dec-Mar)', 'Cool-water habitat off OR/WA']
RIVER = ['Spring river temperature (Lower Granite)', 'Spring river flow (Lower Granite)']
comp = {}
for y in range(1994, 2027):
    o = [Z[k][y] for k in OCEAN if y in Z[k]]; r = [Z[k][y] for k in RIVER if y in Z[k]]
    if not o or not r: continue
    comp[y] = {'ocean': round(float(np.mean(o)), 2), 'river': round(float(np.mean(r)), 2),
               'temp': round(Z[RIVER[0]].get(y, float('nan')), 2), 'flow': round(Z[RIVER[1]].get(y, float('nan')), 2),
               'chinook': SAR['Chinook'].get(y), 'steelhead': SAR['Steelhead'].get(y)}

out = {'effects': eff, 'tiers': models, 'alt': alt, 'compound': comp,
       'age_split': {sp: [round(100 * a / sum(AGE[sp]), 1) for a in AGE[sp]] for sp in AGE}, 'arrival': ARR}
json.dump(out, open(os.path.join(H, 'report_analysis.json'), 'w'), indent=1, default=float)
for sp in SAR:
    print('\n##', sp, 'effects ranked by r2')
    for k, v in sorted(eff[sp].items(), key=lambda kv: -(kv[1] or {'r2': 0})['r2']):
        if v: print(f"  {k:42s} r={v['r']:+.2f} r2={v['r2']:.2f} {v['pct_per_sd']}%/SD n={v['n']} dir_ok={v['good_dir_match']}")
    for t, m in models[sp].items():
        print(f"  {t:32s} {m['years']} n={m['n']} R2={m['r2']} LOO={m['loo_r2']} hit={m['loo_hit']} 2024-26={[m['pred'].get(y, [None])[0] for y in (2024, 2025, 2026)]}")
    for t, m in alt[sp].items():
        print(f"  alt {t:28s} {m['years']} n={m['n']} R2={m['r2']} LOO={m['loo_r2']} hit={m['loo_hit']} 2024-26={[m['pred'].get(y, [None])[0] for y in (2024, 2025, 2026)]}")
print('age', out['age_split'])
for y in (1994, 1997, 2001, 2005, 2008, 2015, 2021, 2025, 2026):
    print(y, comp.get(y))
