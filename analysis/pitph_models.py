"""Does the CSS powerhouse-passage index (PITPH) carry the effect that LGR spill % did not?

Pre-specified comparisons (from CSS 2026 Ch. 2 findings; not a model search). Each stage of Model B
is fit with (a) the v2.0 specification using LGR spill %, and (b) the same specification with PITPH
replacing spill (or added, where v2.0 had no spill term). Data: CSS 2026 stage estimates
(css_decomp.json), observed CSS TIR (css_tir.json), CSS SAR (css_sar.json), ocean_years.csv, pitph.json.
Skill is judged by leave-one-year-out (LOO) error, plus coefficient t-values.
  SR  (in-river survival, logit)   CSS Table 2.3: lower with higher PITPH, both species
  D   (barged after-effect, log)   follows from CSS Table 2.8 (TIR higher with higher PITPH)
  TIR (observed, log)              CSS Table 2.8
  Soa (adult return after BON, log) CSS Table 2.7: lower with higher PITPH for Chinook (delayed mortality)
  SAR (Model A Tier 4 + PITPH)     CSS Table 2.6: SAR lower with higher PITPH, both species
"""
import csv, json, math, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
dec = json.load(open(os.path.join(H, 'css_decomp.json')))
tir = json.load(open(os.path.join(H, 'css_tir.json')))
sar = json.load(open(os.path.join(H, 'css_sar.json')))
pit = json.load(open(os.path.join(H, 'pitph.json')))
yrs = {int(r['smolt year']): r for r in csv.DictReader(open(os.path.join(H, 'ocean_years.csv')))}
FLOW, TEMP, SPILL = 'LWG flow Apr15-Jun15 (kcfs)', 'LWG water temp Apr15-Jun15 (C)', 'LWG spill % Apr15-Jun15'
J, C = 'June yearling Chinook catch (JSOES)', 'Southern copepods May-Sep'
logit = lambda p: math.log(p / (1 - p))


def v(y, c, sp):
    if c == 'PITPH':
        x = pit[sp].get(str(y)); return x['pitph'] if x else None
    x = yrs.get(y, {}).get(c, ''); return float(x) if x else None


def fit(sp, ys, cols, f):
    ys = [y for y in ys if all(v(y, c, sp) is not None for c in cols)]
    X = np.array([[1.0] + [v(y, c, sp) for c in cols] for y in ys]); Y = np.array([f(y) for y in ys])
    b, *_ = np.linalg.lstsq(X, Y, rcond=None); r = Y - X @ b
    n, k = X.shape; s2 = r @ r / (n - k); se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    loo = []
    for i in range(n):
        m = np.ones(n, bool); m[i] = False
        bi, *_ = np.linalg.lstsq(X[m], Y[m], rcond=None); loo.append(Y[i] - X[i] @ bi)
    loo = np.array(loo)
    aicc = n * math.log(r @ r / n) + 2 * k + 2 * k * (k + 1) / max(n - k - 1, 1)
    return dict(n=n, years=f'{ys[0]}-{ys[-1]}', cols=cols, coef=[round(x, 4) for x in b],
                t=[round(x, 2) for x in b / se], r2=round(1 - r @ r / ((Y - Y.mean()) @ (Y - Y.mean())), 2),
                loo_rmse=round(float(np.sqrt(np.mean(loo ** 2))), 3),
                loo_r2=round(float(1 - loo @ loo / ((Y - Y.mean()) @ (Y - Y.mean()))), 2), aicc=round(aicc, 1))


SPEC = {'Chinook': {'sr': [TEMP, SPILL], 'd': [FLOW], 'soa': [J], 'A4': [J, C]},
        'Steelhead': {'sr': [FLOW, TEMP, SPILL], 'd': [], 'soa': [J], 'A4': [C, TEMP]}}
out = {}
for sp in ('Chinook', 'Steelhead'):
    D = {int(y): x for y, x in dec[sp].items()}
    T = {int(y): x for y, x in tir[sp].items()}
    S = {int(y): x for y, x in sar['Spring/summer Chinook' if sp == 'Chinook' else 'Steelhead'].items()}
    s = SPEC[sp]; res = {}
    swap = lambda cols: [('PITPH' if c == SPILL else c) for c in cols]
    res['SR'] = {'v2.0 (LGR spill %)': fit(sp, D, s['sr'], lambda y: logit(min(max(D[y]['SR'], .01), .99))),
                 'PITPH in place of spill': fit(sp, D, swap(s['sr']), lambda y: logit(min(max(D[y]['SR'], .01), .99)))}
    res['D'] = {'v2.0': fit(sp, D, s['d'], lambda y: math.log(D[y]['D'])),
                'v2.0 + PITPH': fit(sp, D, s['d'] + ['PITPH'], lambda y: math.log(D[y]['D']))}
    res['TIR (observed)'] = {'flow + temp': fit(sp, T, [FLOW, TEMP], lambda y: math.log(T[y])),
                             'flow + temp + LGR spill %': fit(sp, T, [FLOW, TEMP, SPILL], lambda y: math.log(T[y])),
                             'flow + temp + PITPH': fit(sp, T, [FLOW, TEMP, 'PITPH'], lambda y: math.log(T[y]))}
    res['Soa'] = {'v2.0': fit(sp, D, s['soa'], lambda y: math.log(D[y]['soa'])),
                  'v2.0 + PITPH': fit(sp, D, s['soa'] + ['PITPH'], lambda y: math.log(D[y]['soa']))}
    res['SAR (Model A Tier 4)'] = {'v2.0': fit(sp, S, s['A4'], lambda y: math.log(S[y])),
                                   'v2.0 + PITPH': fit(sp, S, s['A4'] + ['PITPH'], lambda y: math.log(S[y]))}
    out[sp] = res
    print(f'\n==================== {sp}')
    for stage, mods in res.items():
        print(f'-- {stage}')
        for nm, m in mods.items():
            print(f"   {nm:28s} n={m['n']:2d} {m['years']}  R2={m['r2']:.2f}  LOO R2={m['loo_r2']:+.2f}  LOO RMSE={m['loo_rmse']:.3f}  AICc={m['aicc']:6.1f}")
            print(f"      cols {m['cols']}  coef {m['coef']}  t {m['t']}")
json.dump(out, open(os.path.join(H, 'pitph_models.json'), 'w'), indent=1)
