"""Validation: run the app over every historical year and compare with what actually happened.

Model A (natural conditions): the app's survival forecast for each smolt year vs. the measured SAR.
Model B (management): the app's system survival under the operations actually used each year vs.
CSS's measured system survival, and the app's predicted barged/in-river ratio vs. the measured
transport ratio (TIR = SAR of barged fish / SAR of in-river fish, CSS) -- the direct, year-by-year
record of how "managed" (barged) and "unmanaged" (left in the river) fish actually fared.

Two views of each error:
  * app (full fit): the published app, run by pipeline/validate_app.js. Each year was in the fit.
  * held out: each year's coefficients refit without that year (leave-one-year-out), so the
    prediction never saw the outcome. This is the honest measure of forecast error.

Run:  node pipeline/validate_app.js && python3 -I analysis/validate_history.py
Writes analysis/validation_results.json and prints a summary.
"""
import csv, json, math, os, statistics as st
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(H)
app = json.load(open(os.path.join(H, 'app_history_outputs.json')))
M = json.load(open(os.path.join(R, 'site', 'data', 'model.json')))
css = json.load(open(os.path.join(H, 'css_decomp.json')))
tir = json.load(open(os.path.join(H, 'mgmt.json')))['tir']
sn = json.load(open(os.path.join(H, 'snake_sar.json')))
SER = {'Chinook': sn['Spring/summer Chinook']['series'], 'Steelhead': sn['Steelhead']['series']}
HI = {int(y): v for y, v in M['history_inputs'].items()}
logit = lambda p: math.log(p / (1 - p)); inv = lambda x: 1 / (1 + math.exp(-x))
out = {}


def loo_pred(X, y):
    """leave-one-out predictions for OLS with intercept (hat-matrix shortcut, exact for OLS)."""
    X = np.column_stack([np.ones(len(y)), X]) if X.size else np.ones((len(y), 1))
    b, *_ = np.linalg.lstsq(X, y, rcond=None); res = y - X @ b
    h = np.diag(X @ np.linalg.inv(X.T @ X) @ X.T)
    return y - res / (1 - h)


def summarize_log(actual, pred, sd=None):
    a, p = np.array(actual), np.array(pred); e = np.log(a / p)
    d = {'n': len(a), 'mean_log_error': round(float(e.mean()), 3),
         'typical_factor': round(float(math.exp(np.mean(np.abs(e)))), 2),        # actual/pred, either direction
         'median_abs_pct': round(float(np.median(np.abs(a / p - 1)) * 100), 0),
         'r_log': round(float(np.corrcoef(np.log(a), np.log(p))[0, 1]), 2)}
    if sd is not None:
        d['within_1sd'] = round(float(np.mean(np.abs(e) <= sd)), 2)
        d['within_2sd'] = round(float(np.mean(np.abs(e) <= 2 * sd)), 2)
    return d, e


# ------------------------------------------------------------ Model A
out['model_A'] = {}
for sp in ('Chinook', 'Steelhead'):
    rows = []
    for y, r in app[sp].items():
        y = int(y)
        if r['modelA'] is None or str(y) not in SER[sp]: continue
        rows.append((y, SER[sp][str(y)], r['modelA']))
    # held-out prediction for the same tier each year
    tiers = {t['name']: t for t in M['species'][sp]['tiers']}
    loo = {}
    for name, t in tiers.items():
        ys = [y for y, _, a in rows if a['tier'] == name]
        allys = [y for y in (int(k) for k in SER[sp]) if y <= 2023 and all(HI.get(y, {}).get(k) is not None for k in t['inputs'])]
        X = np.array([[HI[y][k] for k in t['inputs']] for y in allys]); Y = np.log([SER[sp][str(y)] for y in allys])
        lp = loo_pred(X, Y)
        for y, p in zip(allys, lp):
            if y in ys: loo[y] = math.exp(p)
    actual = [a for _, a, _ in rows]; fit = [m['median'] for _, _, m in rows]; held = [loo[y] for y, _, _ in rows]
    sd = {name: t['resid_sd'] for name, t in tiers.items()}
    sdv = np.array([sd[m['tier']] for _, _, m in rows])
    s_fit, e_fit = summarize_log(actual, fit); s_loo, e_loo = summarize_log(actual, held)
    s_fit['within_1sd'] = round(float(np.mean(np.abs(e_fit) <= sdv)), 2); s_fit['within_2sd'] = round(float(np.mean(np.abs(e_fit) <= 2 * sdv)), 2)
    s_loo['within_1sd'] = round(float(np.mean(np.abs(e_loo) <= sdv)), 2); s_loo['within_2sd'] = round(float(np.mean(np.abs(e_loo) <= 2 * sdv)), 2)
    med = M['species'][sp]['median_sar']
    s_fit['side_of_median_hit'] = round(float(np.mean([(a > med) == (p > med) for a, p in zip(actual, fit)])), 2)
    s_loo['side_of_median_hit'] = round(float(np.mean([(a > med) == (p > med) for a, p in zip(actual, held)])), 2)
    big = [{'year': y, 'actual': a, 'app': round(m['median'], 3), 'held_out': round(loo[y], 3), 'tier': m['tier'],
            'factor': round(a / loo[y], 2)} for (y, a, m), e in zip(rows, e_loo) if abs(e) > 2 * sd[m['tier']]]
    out['model_A'][sp] = {'app_full_fit': s_fit, 'held_out': s_loo, 'outside_2sd_held_out': big,
                          'years': [{'year': y, 'actual': a, 'app': round(m['median'], 3), 'held_out': round(loo[y], 3), 'tier': m['tier']} for y, a, m in rows]}

# ------------------------------------------------------------ Model B
out['model_B'] = {}
for sp in ('Chinook', 'Steelhead'):
    st_ = M['species'][sp]['stages']
    yrs = sorted(int(y) for y, r in app[sp].items() if r.get('modelB') and str(y) in css[sp] and int(y) <= 2023)
    # held-out stage refits
    def design(stage, ys):
        cols = st_[stage]['cols']
        get = lambda y, c: HI[y]['pitph_' + sp.lower()] if c == 'pitph' else HI[y][c]   # v2.0: species-specific powerhouse passages
        return np.array([[get(y, c) for c in cols] for y in ys]) if cols else np.empty((len(ys), 0))
    ySR = np.array([logit(css[sp][str(y)]['SR']) for y in yrs])
    lSR = loo_pred(design('sr', yrs), ySR)
    # v2.0 (verification fix, Dec 24): the D stage is refit on every year it can use, as in mgmt_model.py
    # (Chinook D needs only flow, so 2021 stays in its fit), not only the years with a full Model B row.
    ysD = sorted(int(y) for y in css[sp] if int(y) <= 2023 and all(HI.get(int(y), {}).get(c) is not None for c in st_['d']['cols']))
    lDall = dict(zip(ysD, loo_pred(design('d', ysD), np.array([math.log(css[sp][str(y)]['D']) for y in ysD]))))
    lD = [lDall[y] for y in yrs]
    rows = []
    for i, y in enumerate(yrs):
        c = css[sp][str(y)]; b = app[sp][str(y)]['modelB']
        SRh, Dh = inv(lSR[i]), math.exp(lD[i])
        Sh = c['pT'] * M['barge_survival'] * Dh + (1 - c['pT']) * SRh
        rows.append({'year': y, 'pT': c['pT'], 'spill': HI[y]['lwg_spill'], 'flow': HI[y]['lwg_flow'], 'temp': HI[y]['lwg_temp'],
                     'S_actual': c['sys'], 'S_app': round(b['S'], 3), 'S_held': round(Sh, 3),
                     'SR_actual': c['SR'], 'SR_app': round(b['SR'], 3), 'D_actual': c['D'], 'D_app': round(b['D'], 3),
                     'TIR_actual': tir[sp].get(str(y)), 'TIR_app': round(b['TIR'], 2), 'TIR_held': round(M['barge_survival'] * Dh / SRh, 4),
                     'app_best_mode': b['best']})
    res = {}
    for key, lab in (('S', 'system survival under actual operations'), ('SR', 'in-river survival'), ('D', 'barging after-effect D')):
        a = [r[f'{key}_actual'] for r in rows]
        res[key] = {'label': lab, 'app_full_fit': summarize_log(a, [r[f'{key}_app'] for r in rows])[0]}
        if key == 'S': res[key]['held_out'] = summarize_log(a, [r['S_held'] for r in rows])[0]
    tr = [r for r in rows if r['TIR_actual']]
    a = [r['TIR_actual'] for r in tr]
    res['TIR'] = {'label': 'barged vs in-river survival ratio', 'app_full_fit': summarize_log(a, [r['TIR_app'] for r in tr])[0],
                  'held_out': summarize_log(a, [r['TIR_held'] for r in tr])[0]}
    # which mode actually did better each year vs. what the app says
    agree = [(r['TIR_actual'] > 1) == (r['TIR_held'] > 1) for r in tr]
    res['mode_call'] = {'years': len(tr), 'held_out_agree': sum(agree),
                        'barged_better_actual': sum(r['TIR_actual'] > 1 for r in tr),
                        'misses': [{'year': r['year'], 'TIR_actual': r['TIR_actual'], 'TIR_held': r['TIR_held'], 'flow': round(r['flow']), 'temp': r['temp']} for r, g in zip(tr, agree) if not g]}
    grp = {}
    for r in tr:
        g = 'app says barge' if r['app_best_mode'] == 'barge' else 'app says in-river'
        grp.setdefault(g, []).append(r['TIR_actual'])
    res['observed_TIR_by_app_call'] = {g: {'years': len(v), 'geomean_TIR_actual': round(math.exp(st.mean(map(math.log, v))), 2),
                                           'share_barged_better': round(sum(x > 1 for x in v) / len(v), 2)} for g, v in grp.items()}
    lowhot = [r['TIR_actual'] for r in tr if r['flow'] < 75 or r['temp'] > 12.5]
    coolhigh = [r['TIR_actual'] for r in tr if r['flow'] > 105 and r['temp'] < 12]
    res['observed_TIR_by_conditions'] = {
        'low flow (<75 kcfs) or hot (>12.5C)': {'years': len(lowhot), 'geomean': round(math.exp(st.mean(map(math.log, lowhot))), 2) if lowhot else None},
        'high flow (>105) and cool (<12C)': {'years': len(coolhigh), 'geomean': round(math.exp(st.mean(map(math.log, coolhigh))), 2) if coolhigh else None}}
    big = [r for r in rows if r['TIR_actual'] and abs(math.log(r['TIR_actual'] / r['TIR_held'])) > math.log(2)]
    res['TIR_misses_over_2x_held_out'] = [{'year': r['year'], 'TIR_actual': r['TIR_actual'], 'TIR_held': r['TIR_held'], 'D_actual': r['D_actual'], 'D_app': r['D_app']} for r in big]
    res['years'] = rows
    out['model_B'][sp] = res

json.dump(out, open(os.path.join(H, 'validation_results.json'), 'w'), indent=1)
for sp in ('Chinook', 'Steelhead'):
    A = out['model_A'][sp]; B = out['model_B'][sp]
    print(f'== {sp}\n Model A full fit {A["app_full_fit"]}\n Model A held out {A["held_out"]}\n  outside 2SD: {[(b["year"], b["actual"], b["held_out"]) for b in A["outside_2sd_held_out"]]}')
    for k in ('S', 'SR', 'D', 'TIR'): print(' B', k, B[k])
    print(' mode call', B['mode_call']); print(' TIR by app call', B['observed_TIR_by_app_call']); print(' TIR by conditions', B['observed_TIR_by_conditions'])
    print(' TIR misses >2x', [(m['year'], m['TIR_actual'], m['TIR_held']) for m in B['TIR_misses_over_2x_held_out']])
