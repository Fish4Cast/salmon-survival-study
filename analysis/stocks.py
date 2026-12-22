"""SAR vs ocean and river indicators for every DART ESU/DPS stock, smolt years 1998/2002-2024.

For each stock: wild series if it has 12+ usable years, else wild + hatchery ("all").
River temperature uses the dam the stock passes as smolts: Lower Granite for Snake stocks,
McNary for Upper/Middle Columbia, Bonneville for Lower Columbia.
"""
import csv, json, math, os
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(H, 'sar')
yrs = {int(r['smolt year']): r for r in csv.DictReader(open(os.path.join(H, 'ocean_years.csv')))}


def ind(name):
    return {y: float(r[name]) for y, r in yrs.items() if r.get(name)}


I = {k: ind(k) for k in ('June yearling Chinook catch (JSOES)', 'Southern copepods May-Sep', 'Northern copepods May-Sep',
                         'PDO prior Dec-Mar', 'PDO May-Sep', 'Habitat compression OR/WA May-Sep',
                         'LWG water temp Apr15-Jun15 (C)', 'BON water temp Apr15-Jun15 (C)', 'MCN water temp Apr15-Jun15 (C)',
                         'LWG flow Apr15-Jun15 (kcfs)', 'BON flow Apr15-Jun15 (kcfs)')}
snake = json.load(open(os.path.join(H, 'snake_sar.json')))  # CSS 1994-2018 + DART scaled 2019-2023

STOCKS = [  # label, esu, proj, river temp, river flow
    ('Snake spring/summer Chinook', 'SR_Ch1', 'LWG', 'LWG', 'LWG'),
    ('Snake steelhead', 'SR_Sthd', 'LWG', 'LWG', 'LWG'),
    ('Snake fall Chinook', 'SR_Ch3', 'LWG', 'LWG', 'LWG'),
    ('Snake sockeye', 'SR_Sock', 'LWG', 'LWG', 'LWG'),
    ('Upper Columbia spring Chinook', 'UC_Ch1', 'BON', 'MCN', 'BON'),
    ('Upper Columbia summer/fall Chinook', 'UC_Ch23', 'BON', 'MCN', 'BON'),
    ('Upper Columbia steelhead', 'UC_Sthd', 'BON', 'MCN', 'BON'),
    ('Middle Columbia steelhead', 'MC_Sthd', 'BON', 'MCN', 'BON'),
    ('Lower Columbia steelhead (above BON)', 'LC_Sthd', 'BON', 'BON', 'BON'),
    ('Mid-Columbia coho', 'MC_Coho', 'BON', 'MCN', 'BON'),
]


def load(esu, proj, rt):
    f = os.path.join(S, f'{esu}_{proj}_{rt}.csv')
    d = {}
    if not os.path.exists(f): return d
    for r in csv.DictReader(open(f)):
        try:
            y, s, n, a = int(r['year']), float(r['meanSAR']), int(r['juvCount']), int(r['adultCount'])
        except (ValueError, KeyError, TypeError):
            continue
        if n >= 300 and a >= 3 and s > 0 and y <= 2023: d[y] = s  # 2024+ smolts still returning
    return d


def corr(a, b):
    ys = sorted(set(a) & set(b))
    if len(ys) < 8: return None, len(ys)
    return float(np.corrcoef([a[y] for y in ys], [b[y] for y in ys])[0, 1]), len(ys)


def fit(resp, names, new=(2024, 2025, 2026)):
    ys = sorted(set(resp).intersection(*[set(I[n]) for n in names]))
    if len(ys) < 10: return None
    X = np.array([[1] + [I[n][y] for n in names] for y in ys]); Y = np.log([resp[y] for y in ys])
    b, *_ = np.linalg.lstsq(X, Y, rcond=None); sd = float(np.std(Y - X @ b, ddof=len(names) + 1))
    pe = []
    for i in range(len(ys)):
        m = np.ones(len(ys), bool); m[i] = False
        bi, *_ = np.linalg.lstsq(X[m], Y[m], rcond=None); pe.append(Y[i] - X[i] @ bi)
    out = {'n': len(ys), 'years': f'{ys[0]}-{ys[-1]}', 'r2': round(1 - float(np.var(Y - X @ b) / np.var(Y)), 2),
           'loo': round(1 - float(np.var(pe) / np.var(Y)), 2), 'median': round(math.exp(float(np.median(Y))), 2), 'pred': {}}
    for y in new:
        if all(y in I[n] for n in names):
            m = float(np.array([1] + [I[n][y] for n in names]) @ b)
            out['pred'][y] = [round(math.exp(m), 2), round(math.exp(m - sd), 2), round(math.exp(m + sd), 2), resp.get(y)]
    return out


res = {}
for label, esu, proj, tdam, fdam in STOCKS:
    w = load(esu, proj, 'W'); src = 'wild'
    if label == 'Snake spring/summer Chinook':
        w = {int(y): v for y, v in snake['Spring/summer Chinook']['series'].items()}; src = 'wild (CSS + DART)'
    if label == 'Snake steelhead':
        w = {int(y): v for y, v in snake['Steelhead']['series'].items()}; src = 'wild (CSS + DART)'
    if 'Snake' in label: w = {y: v for y, v in w.items() if y <= 2023}
    if len(w) < 12 and 'CSS' not in src:
        a = load(esu, proj, 'A')
        if len(a) > len(w): w, src = a, 'wild + hatchery'
    if len(w) < 8:
        res[label] = {'src': src, 'n': len(w), 'note': 'too few years'}; continue
    lr = {y: math.log(v) for y, v in w.items()}
    T = f'{tdam} water temp Apr15-Jun15 (C)'; F = f'{fdam} flow Apr15-Jun15 (kcfs)'
    c = {}
    for k in ('June yearling Chinook catch (JSOES)', 'Southern copepods May-Sep', 'PDO prior Dec-Mar', 'Habitat compression OR/WA May-Sep', T, F):
        r, n = corr(lr, I[k])
        if r is not None: c[k.replace(f'{tdam} ', 'river ').replace(f'{fdam} ', 'river ')] = round(r, 2)
    res[label] = {'src': src, 'reach': 'Lower Granite' if proj == 'LWG' else 'Bonneville', 'years': f'{min(w)}-{max(w)}', 'n': len(w),
                  'corr': c, 'model': fit(w, ['June yearling Chinook catch (JSOES)', T]),
                  'median_sar': round(float(np.median(list(w.values()))), 2), 'series': {y: round(v, 3) for y, v in sorted(w.items())}}
json.dump(res, open(os.path.join(H, 'stocks.json'), 'w'), indent=1)
for k, v in res.items():
    print('\n##', k, '|', v.get('src'), v.get('years'), 'n=', v.get('n'), '| median', v.get('median_sar'))
    if 'corr' in v:
        print('  ', ' · '.join(f'{a.split(" (")[0].split(" May")[0]} {b:+.2f}' for a, b in v['corr'].items()))
        m = v['model']
        if m: print('   model R2', m['r2'], 'LOO', m['loo'], 'pred', m['pred'])
