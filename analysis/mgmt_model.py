"""Two-layer forecast: natural conditions vs. managed (barging + spill), built on the CSS survival decomposition.

CSS (v2.0: CSS 2026 draft Tables B.132/B.133; v1: 2021 report B.126/B.127) splits each smolt year into:
  SR  = in-river survival, Lower Granite -> Bonneville (fish left in the river)
  pT  = proportion of the run barged
  D   = post-Bonneville survival of barged fish relative to in-river fish
  Soa = survival from below Bonneville back to Lower Granite as adults (ocean + adult migration)
  SAR = [pT * 0.98 * D + (1 - pT) * SR] * Soa        (0.98 = barge survival to release)

Sub-models (v2.0 fit: all complete CSS years, Chinook 1994-2023, steelhead 1997-2023):
  Soa : ocean indicators                                        -> natural
  SR  : flow, water temperature, powerhouse passages (PITPH)    -> natural + spill lever
        v2.0 uses the CSS powerhouse-passage index (pitph.py; CSS 2023 Ch. 8 equations, all eight dams)
        in place of v1's Lower Granite spill %, so a spill scenario is 'that spill % at every dam'.
  D   : flow                                                   -> natural
Forecast A (natural conditions, average operations): pT and spill at their averages over the fit years.
Forecast B (best management): choose the better of in-river mode (high spill, few barged) or barge mode.
"""
import csv, json, math, os
import numpy as np
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitph as PIT

H = os.path.dirname(os.path.abspath(__file__))
dec = json.load(open(os.path.join(H, 'css_decomp.json')))
yrs = {int(r['smolt year']): r for r in csv.DictReader(open(os.path.join(H, 'ocean_years.csv')))}


PITPH_J = json.load(open(os.path.join(H, 'pitph.json')))
CUR_SP = {'sp': None}


def v(y, c):
    if c == 'PITPH':
        x = PITPH_J[CUR_SP['sp']].get(str(y)); return x['pitph'] if x else None
    x = yrs.get(y, {}).get(c, ''); return float(x) if x else None


FLOW, TEMP, SPILL = 'LWG flow Apr15-Jun15 (kcfs)', 'LWG water temp Apr15-Jun15 (C)', 'LWG spill % Apr15-Jun15'
J, C, P = 'June yearling Chinook catch (JSOES)', 'Southern copepods May-Sep', 'PDO prior Dec-Mar'
logit = lambda p: math.log(p / (1 - p)); inv = lambda x: 1 / (1 + math.exp(-x))


def ols(ys, X, Y):
    Xm = np.array([[1] + x for x in X]); Yv = np.array(Y)
    b, *_ = np.linalg.lstsq(Xm, Yv, rcond=None); res = Yv - Xm @ b
    pe = []
    for i in range(len(ys)):
        m = np.ones(len(ys), bool); m[i] = False
        bi, *_ = np.linalg.lstsq(Xm[m], Yv[m], rcond=None); pe.append(Yv[i] - Xm[i] @ bi)
    return {'b': [float(x) for x in b], 'sd': float(np.std(res, ddof=Xm.shape[1])), 'r2': round(1 - float(res.var() / Yv.var()), 2),
            'loo': round(1 - float(np.var(pe) / Yv.var()), 2), 'n': len(ys), 'years': f'{min(ys)}-{max(ys)}'}


SPEC = {
    'Chinook': {'soa': [J], 'sr': [TEMP, 'PITPH'], 'd': [FLOW]},
    'Steelhead': {'soa': [J], 'sr': [FLOW, TEMP, 'PITPH'], 'd': []},
}
OUT = {}
for sp, d in dec.items():
    CUR_SP['sp'] = sp
    d = {int(k): x for k, x in d.items() if int(k) <= 2023}  # every complete CSS year (2024 incomplete, not in css_decomp.json)
    s = SPEC[sp]; M = {}
    for comp, cols, f in (('soa', s['soa'], lambda x: math.log(x['soa'])), ('sr', s['sr'], lambda x: logit(min(max(x['SR'], 0.01), 0.99))), ('d', s['d'], lambda x: math.log(x['D']))):
        ys = [y for y in d if all(v(y, c) is not None for c in cols)]
        M[comp] = dict(ols(ys, [[v(y, c) for c in cols] for y in ys], [f(d[y]) for y in ys]), cols=cols)
    avg_pT = float(np.mean([x['pT'] for x in d.values()])); avg_spill = float(np.mean([v(y, SPILL) for y in d if v(y, SPILL) is not None]))
    spill_hi = float(max(v(y, SPILL) for y in d if v(y, SPILL) is not None))
    pit_fit = [v(y, 'PITPH') for y in d if v(y, 'PITPH') is not None]; pit_min = min(pit_fit)
    avg_pit = float(np.mean(pit_fit))
    OUT[sp] = {'models': M, 'avg_pT': round(avg_pT, 2), 'avg_spill': round(avg_spill, 1), 'spill_max_fit': round(spill_hi, 1),
               'avg_pitph': round(avg_pit, 2), 'pitph_min_fit': round(pit_min, 2), 'years': {}}

    def comp(name, y, override=None):
        m = M[name]; x = [override.get(c, v(y, c)) if override else v(y, c) for c in m['cols']]
        if any(a is None for a in x): return None
        return m['b'][0] + sum(b * a for b, a in zip(m['b'][1:], x))

    def ph(y, spill):
        return avg_pit if spill == 'avg' else (v(y, 'PITPH') if spill == 'actual' else PIT.pitph_at(sp, y, spill))

    def sar(y, pT, spill):
        so = comp('soa', y); sr = comp('sr', y, {'PITPH': ph(y, spill)}); dd = comp('d', y)
        if None in (so, sr, dd): return None
        SR = inv(sr); D = math.exp(dd); SO = math.exp(so)
        return 100 * (pT * 0.98 * D + (1 - pT) * SR) * SO, SR, D, SO

    def system(y, pT, spill):
        """Survival from Lower Granite to below Bonneville (Bonneville-equivalent), river + management."""
        p_ = ph(y, spill)
        if p_ is None: return None
        sr = comp('sr', y, {'PITPH': p_}); dd = comp('d', y)
        if None in (sr, dd): return None
        SR = inv(sr); D = math.exp(dd)
        return pT * 0.98 * D + (1 - pT) * SR, SR, D

    for y in range(1994, 2027):
        if v(y, FLOW) is None or v(y, TEMP) is None: continue
        A = system(y, avg_pT, 'avg')
        if A is None: continue
        modes = {'average operations': A,
                 'poor (little barging, low spill)': system(y, 0.05, 10.0),
                 'in-river mode (spill ~40%)': system(y, 0.10, 40.0),
                 'in-river mode, flex spill 60% (extrapolated)': system(y, 0.10, 60.0),  # renamed below if inside the data
                 'barge mode (~95% barged)': system(y, 0.95, 15.0)}
        cand = {k: m for k, m in modes.items() if k in ('in-river mode (spill ~40%)', 'barge mode (~95% barged)')}
        bk = max(cand, key=lambda k: cand[k][0])
        so = comp('soa', y)
        act = system(y, d[y]['pT'], 'actual') if y in d and v(y, 'PITPH') is not None else None
        OUT[sp]['years'][y] = {'sys': {k: round(m[0], 3) for k, m in modes.items()}, 'SR_avg': round(A[1], 2), 'D': round(A[2], 2),
                               'best_mode': bk, 'mult_best': round(cand[bk][0] / A[0], 3), 'mult_poor': round(modes['poor (little barging, low spill)'][0] / A[0], 3),
                               'mult_flex60': round(modes['in-river mode, flex spill 60% (extrapolated)'][0] / A[0], 3),
                               'Soa': round(math.exp(so), 4) if so is not None else None,
                               'sar_avg_ops': round(100 * A[0] * math.exp(so), 3) if so is not None else None,
                               'model_actual_ops': round(100 * act[0] * math.exp(so), 3) if (act and so is not None) else None,
                               'css_sar': d.get(y, {}).get('sar'), 'css_sys': d.get(y, {}).get('sys'), 'model_sys_actual': round(act[0], 3) if act else None,
                               'flow': v(y, FLOW), 'temp': v(y, TEMP), 'spill': v(y, SPILL), 'pT_actual': d.get(y, {}).get('pT')}
    ysy = [y for y, r in OUT[sp]['years'].items() if r['model_sys_actual'] and r['css_sys']]
    OUT[sp]['system_r'] = round(float(np.corrcoef([OUT[sp]['years'][y]['model_sys_actual'] for y in ysy], [OUT[sp]['years'][y]['css_sys'] for y in ysy])[0, 1]), 2)
    # how well the assembled model reproduces CSS SAR with actual operations
    ys = [y for y, r in OUT[sp]['years'].items() if r['model_actual_ops'] and r['css_sar']]
    a = np.log([OUT[sp]['years'][y]['model_actual_ops'] for y in ys]); b = np.log([OUT[sp]['years'][y]['css_sar'] for y in ys])
    OUT[sp]['assembled_r2'] = round(1 - float(np.var(b - a) / np.var(b)), 2); OUT[sp]['assembled_r'] = round(float(np.corrcoef(a, b)[0, 1]), 2)
json.dump(OUT, open(os.path.join(H, 'mgmt_model.json'), 'w'), indent=1, default=float)
for sp, o in OUT.items():
    print('\n##', sp, 'avg pT', o['avg_pT'], 'avg spill', o['avg_spill'], 'spill max', o['spill_max_fit'], 'assembled SAR R2', o['assembled_r2'], 'system r', o['system_r'])
    for k, m in o['models'].items():
        print(f"  {k}: {m['years']} n={m['n']} R2={m['r2']} LOO={m['loo']} b={[round(x, 4) for x in m['b']]} cols={m['cols']}")
    for y, r in o['years'].items():
        if y in (1994, 1997, 2001, 2005, 2008, 2015, 2018, 2021, 2023, 2024, 2025, 2026):
            print(f"  {y}: best {r['best_mode'][:12]} x{r['mult_best']}  poor x{r['mult_poor']}  flex60 x{r['mult_flex60']}  sys {r['sys']}")
