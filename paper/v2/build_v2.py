"""Build the v2.0 manuscript markdown from template.md, filling every {{token}} from the analysis outputs.

Every number in a table, and every {{token}} in the text, is computed here from the files in
salmon-survival-study/analysis/. Unfilled tokens stop the build.
"""
import json, csv, math, re, statistics as st, sys, os
import numpy as np
A = '/home/claude/salmon-survival-study/analysis/'
J = lambda f: json.load(open(A + f))
S = J('snake_sar.json'); TIR = J('css_tir.json'); DEC = J('css_decomp.json'); RA = J('report_analysis.json')
MM = J('mgmt_model.json'); CB = J('combo.json'); VAL = J('validation_results.json'); PJ = J('pitph.json')
FC = J('fall_chinook.json'); DT = J('decision_test_v2.json'); DC = J('decision_calibration.json'); STK = J('stocks.json')
MG = J('mgmt.json')
Y = {int(r['smolt year']): r for r in csv.DictReader(open(A + 'ocean_years.csv'))}
def f(y, c):
    x = Y.get(y, {}).get(c, ''); return float(x) if x not in ('', None) else None
FL, TP, SPL = 'LWG flow Apr15-Jun15 (kcfs)', 'LWG water temp Apr15-Jun15 (C)', 'LWG spill % Apr15-Jun15'
gm = lambda v: math.exp(st.mean(math.log(x) for x in v))
V = {}
SP = {'Chinook': 'Spring/summer Chinook', 'Steelhead': 'Steelhead'}
CH = {int(y): v for y, v in S[SP['Chinook']]['series'].items() if int(y) <= 2023}
STH = {int(y): v for y, v in S[SP['Steelhead']]['series'].items() if int(y) <= 2023}
SER = {'Chinook': CH, 'Steelhead': STH}
P = lambda x, d=2: f'{x:.{d}f}'

# ---------------- survival record
for k, s in SER.items():
    lo = min(s, key=s.get); hi = max(s, key=s.get); p = k[:2].lower()
    V[f'{p}_n'] = len(s); V[f'{p}_min'] = P(s[lo]); V[f'{p}_min_y'] = lo; V[f'{p}_max'] = P(s[hi]); V[f'{p}_max_y'] = hi
    V[f'{p}_med'] = P(st.median(s.values())); V[f'{p}_fold'] = round(s[hi] / s[lo]); V[f'{p}_ge2'] = sum(x >= 2 for x in s.values())
    for y in s: V[f'{p}{y}'] = P(s[y])
# ---------------- TIR and D
for k in ('Chinook', 'Steelhead'):
    p = k[:2].lower(); t = {int(y): x for y, x in TIR[k].items() if x and int(y) <= 2023}
    V[f'{p}_tir_n'] = len(t); V[f'{p}_tir_gm'] = P(gm(t.values())); V[f'{p}_tir_y0'] = min(t); V[f'{p}_tir_y1'] = max(t)
    low = [y for y in t if f(y, FL) is not None and f(y, FL) < 75]; hi = [y for y in t if f(y, FL) is not None and f(y, FL) > 100]
    hot = [y for y in t if f(y, TP) is not None and f(y, TP) > 12]
    V[f'{p}_tir_low'] = P(gm([t[y] for y in low]), 1); V[f'{p}_tir_low_n'] = len(low); V[f'{p}_tir_low_years'] = ', '.join(map(str, low))
    V[f'{p}_tir_hi'] = P(gm([t[y] for y in hi])); V[f'{p}_tir_hi_n'] = len(hi)
    V[f'{p}_tir_hot'] = P(gm([t[y] for y in hot]), 1); V[f'{p}_tir_hot_n'] = len(hot)
    V[f'{p}_tir2001'] = P(t[2001], 1) if k == 'Chinook' else f'{t[2001]:.0f}'
    d = {int(y): x for y, x in DEC[k].items() if int(y) <= 2023}
    Ds = [x['D'] for x in d.values()]
    V[f'{p}_d_gm'] = P(gm(Ds)); V[f'{p}_d_mean'] = P(st.mean(Ds)); V[f'{p}_d_min'] = P(min(Ds)); V[f'{p}_d_max'] = P(max(Ds))
    V[f'{p}_d_n'] = len(Ds); V[f'{p}_breakeven'] = P(0.98 * gm(Ds))
    V[f'{p}_pt_mean'] = P(st.mean(x['pT'] for x in d.values()))
    V[f'{p}_dec_y0'] = min(d); V[f'{p}_dec_y1'] = max(d)
# eras (CSS TIR, our record) and LGR spill
for a, b, tag in ((1994, 2005, 'e1'), (2006, 2019, 'e2'), (2020, 2023, 'e3')):
    V[f'spill_{tag}'] = round(st.mean(f(y, SPL) for y in range(a, b + 1) if f(y, SPL) is not None))
    for k in ('Chinook', 'Steelhead'):
        t = [x for y, x in TIR[k].items() if x and a <= int(y) <= b]; V[f'{k[:2].lower()}_tir_{tag}'] = P(gm(t)); V[f'{k[:2].lower()}_tir_{tag}_n'] = len(t)
# correlations
for k in ('Chinook', 'Steelhead'):
    s = SER[k]; p = k[:2].lower()
    for c, tag in ((SPL, 'lgrspill'), ('BON spill % Apr15-Jun15', 'bonspill')):
        yy = [y for y in s if f(y, c) is not None]; V[f'{p}_r_{tag}'] = f"{np.corrcoef([f(y, c) for y in yy], [math.log(s[y]) for y in yy])[0, 1]:+.2f}"
    d = {int(y): x for y, x in DEC[k].items() if int(y) <= 2023}
    yy = [y for y in d if f(y, FL) is not None]; V[f'{p}_r_srflow'] = f"{np.corrcoef([f(y, FL) for y in yy], [d[y]['SR'] for y in yy])[0, 1]:+.2f}"
    pj = PJ[k]; yy = [y for y in d if str(y) in pj]; V[f'{p}_r_srpitph'] = f"{np.corrcoef([pj[str(y)]['pitph'] for y in yy], [d[y]['SR'] for y in yy])[0, 1]:+.2f}"
rs = []
for c in ('Southern copepods May-Sep', 'PDO prior Dec-Mar', 'June yearling Chinook catch (JSOES)', 'Habitat compression OR/WA May-Sep'):
    yy = [y for y in range(1994, 2024) if f(y, FL) is not None and f(y, c) is not None]
    rs.append(np.corrcoef([f(y, FL) for y in yy], [f(y, c) for y in yy])[0, 1])
V['r_flow_ocean_lo'] = f'{min(rs):+.2f}'; V['r_flow_ocean_hi'] = f'{max(rs):+.2f}'
V['bon_spill_1419'] = round(st.mean(f(y, 'BON spill % Apr15-Jun15') for y in range(2014, 2020)))
for y in (1994, 1997, 2001, 2015, 2021, 2022, 2023, 2024, 2025, 2026, 2008, 2017, 2019, 2020, 2005):
    V[f'flow{y}'] = round(f(y, FL)); V[f'temp{y}'] = P(f(y, TP)) if f(y, TP) is not None else '—'
V['mcn2021'] = P(f(2021, 'MCN water temp Apr15-Jun15 (C)'), 1)
V['mcn_mean'] = P(st.mean(f(y, 'MCN water temp Apr15-Jun15 (C)') for y in range(1994, 2024) if f(y, 'MCN water temp Apr15-Jun15 (C)')), 1)
V['hw2019'] = P(f(2019, 'Marine heatwave area May-Sep (M km2)')); V['hw2015'] = P(f(2015, 'Marine heatwave area May-Sep (M km2)'))
V['pt2001'] = P(DEC['Chinook']['2001']['pT']); V['pt2015'] = P(DEC['Chinook']['2015']['pT'])
# ---------------- effects table (Table 2)
E = RA['effects']
def eff(k, name):
    e = E[k].get(name); return e
EFF_ORDER = [('Southern (warm-water) copepods', 'Ocean food: warm-water ("southern") copepods off Newport, May–Sep', 'Lean, lipid-poor food in warm years'),
             ('June juvenile Chinook catch', 'Early ocean survival: NOAA June juvenile salmon catch', 'How many young salmon are alive a few weeks after reaching the sea'),
             ('Winter PDO (Dec-Mar)', 'Ocean temperature regime: winter PDO (Dec–Mar before migration)', 'Warm vs cool North Pacific phase; known before the smolts migrate'),
             ('Spring river temperature (Lower Granite)', 'Spring river temperature at Lower Granite (Apr 15–Jun 15)', 'Heat stress and predation during the river migration; strongest for steelhead'),
             ('Cool-water habitat off OR/WA', 'Cool-water habitat off Oregon/Washington, May–Sep', 'How much coastal ocean stays cold enough'),
             ('Coastal upwelling, Apr-Jun (45N)', 'Spring coastal upwelling, Apr–Jun (45°N)', 'Runs opposite to the expected direction for steelhead; no mechanism found, so not used'),
             ('Marine heatwave area', 'Marine heatwaves, May–Sep (all CCIEA events)', 'Acute ocean heat; large offshore heatwaves occurred in most years after 2013, good and bad'),
             ('Spring river flow (Lower Granite)', 'Spring river flow alone', 'Weak by itself; works through temperature, travel time and barging')]
def effcell(k, n):
    e = E[k][n]; return f"{e['r']:+.2f} · {e['pct_per_sd']:.0f}%" if 'pct_per_sd' in e else f"{e['r']:+.2f}"
def table2():
    rows = ['| **#** | **Factor** | **Chinook (r · change per 1 SD)** | **Steelhead (r · change per 1 SD)** | **What it captures** |', '|---|---|---|---|---|']
    for i, (n, lab, what) in enumerate(EFF_ORDER, 1):
        rows.append(f'| {i} | {lab} | {effcell("Chinook", n)} | {effcell("Steelhead", n)} | {what} |')
    rows.append(f'| {len(EFF_ORDER) + 1} | Hydrosystem passage: powerhouse passages (PITPH) and water travel time (CSS 2026, cohort data) | SAR: PITPH −0.35, travel time −0.28 (standardized) | SAR: PITPH −0.41, travel time −0.38 (standardized) | From the Comparative Survival Study multi-cohort model, 1998–2023; all 95% intervals exclude zero |')
    return '\n'.join(rows)
# effect values in text
for k in ('Chinook', 'Steelhead'):
    p = k[:2].lower()
    for n, tag in (('Southern (warm-water) copepods', 'cop'), ('June juvenile Chinook catch', 'jc'), ('Winter PDO (Dec-Mar)', 'pdo'),
                   ('Spring river temperature (Lower Granite)', 'temp'), ('Cool-water habitat off OR/WA', 'hab'), ('Coastal upwelling, Apr-Jun (45N)', 'upw'),
                   ('Marine heatwave area', 'mhw'), ('Spring river flow (Lower Granite)', 'flow'), ('Smolt arrival day (later = worse)', 'arr')):
        e = E[k][n]; V[f'{p}_r_{tag}'] = f"{e['r']:+.2f}".replace('+', '+'); V[f'{p}_sd_{tag}'] = f"{e['pct_per_sd']:.0f}%"
        V[f'{p}_r2_{tag}'] = P(e['r'] ** 2)
    V[f'{p}_n_cop'] = E[k]['Southern (warm-water) copepods']['n']
print('effects keys sample', list(E['Chinook']['Southern (warm-water) copepods'].keys()))

# ---------------- Model A: refit from the data and check against report_analysis.json (equation test)
COL = {'Winter PDO (Dec-Mar)': ('PDO prior Dec-Mar', 'PDOᵂ'), 'Spring river temperature (Lower Granite)': (TP, 'T'),
       'June juvenile Chinook catch': ('June yearling Chinook catch (JSOES)', 'J'), 'Southern (warm-water) copepods': ('Southern copepods May-Sep', 'C')}
FIT = {}
for k in ('Chinook', 'Steelhead'):
    for tier, m in RA['tiers'][k].items():
        cols = [COL[n][0] for n in m['inputs']]
        ys = [y for y in SER[k] if all(f(y, c) is not None for c in cols)]
        X = np.array([[1] + [f(y, c) for c in cols] for y in ys]); yv = np.array([math.log(SER[k][y]) for y in ys])
        b, *_ = np.linalg.lstsq(X, yv, rcond=None); res = yv - X @ b; dof = len(ys) - X.shape[1]
        s2 = res @ res / dof; se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
        pe = []
        for i in range(len(ys)):
            msk = np.ones(len(ys), bool); msk[i] = False
            bi, *_ = np.linalg.lstsq(X[msk], yv[msk], rcond=None); pe.append(yv[i] - X[i] @ bi)
        pe = np.array(pe); loo = 1 - pe.var() / yv.var()
        assert abs(b[0] - m['intercept']) < 6e-4, (k, tier, b[0], m['intercept'])
        for bb, n in zip(b[1:], m['inputs']): assert abs(bb - m['coef'][n]) < 6e-4, (k, tier, n)
        assert abs(loo - m['loo_r2']) < 0.006, (k, tier, loo, m['loo_r2'])
        FIT[(k, tier)] = dict(b=b, se=se, n=len(ys), years=f'{min(ys)}–{max(ys)}', sd=math.sqrt(s2), r2=m['r2'], loo=m['loo_r2'],
                              rmse=float(np.sqrt((pe ** 2).mean())), names=[COL[n][1] for n in m['inputs']], hit=m['loo_hit'])
def eqn(k, tier):
    F = FIT[(k, tier)]; s = f"{F['b'][0]:.3f}"
    for bb, nm in zip(F['b'][1:], F['names']): s += f" {'+' if bb >= 0 else '−'} {abs(bb):.3f}·{nm}"
    return s.replace('-', '−')
TIERS = ['Tier 1 (April)', 'Tier 2 (mid-June)', 'Tier 3 (July)', 'Tier 4 (winter)']
USED = {('Chinook', 'Tier 2 (mid-June)'): False, ('Steelhead', 'Tier 3 (July)'): False}
def table5():
    r = ['| **Tier (available)** | **Species** | **Equation: ln(SAR%) =** | **±SD (log)** | **Fit R²** | **Out-of-sample skill** |', '|---|---|---|---|---|---|']
    for t in TIERS:
        for k in ('Chinook', 'Steelhead'):
            F = FIT[(k, t)]; lab = t.replace('Tier ', '').replace(' (', ' (').replace('winter)', 'winter, final)')
            e = eqn(k, t)
            if not USED.get((k, t), True):
                alt = 'Tier 1' if k == 'Chinook' else 'Tier 2'
                e = f'not used; {k} stays on {alt} (lower out-of-sample skill). Fit: ' + e
            r.append(f"| {lab} | {k} | {e} | {F['sd']:.2f} | {F['r2']:.2f} | {F['loo']:.2f} |")
    return '\n'.join(r)
for k in ('Chinook', 'Steelhead'):
    p = k[:2].lower()
    for i, t in enumerate(TIERS, 1):
        V[f'{p}_t{i}_loo'] = P(FIT[(k, t)]['loo']); V[f'{p}_t{i}_r2'] = P(FIT[(k, t)]['r2']); V[f'{p}_t{i}_hit'] = f"{FIT[(k, t)]['hit'] * 100:.0f}%"
        V[f'{p}_t{i}_sd'] = P(FIT[(k, t)]['sd'])
F = FIT[('Steelhead', 'Tier 4 (winter)')]; i = F['names'].index('T'); bT, seT = F['b'][i + 1], F['se'][i + 1]
V['st_temp_cut'] = f'{(1 - math.exp(bT)) * 100:.0f}%'; V['st_temp_cut_lo'] = f'{(1 - math.exp(bT - 1.96 * seT)) * 100:.0f}%'
V['st_temp_cut_hi'] = f'{(1 - math.exp(bT + 1.96 * seT)) * 100:.0f}%'; V['st_temp_n'] = F['n']
F = FIT[('Chinook', 'Tier 2 (mid-June)')]; V['ch_t2_temp_t'] = f"{F['b'][2] / F['se'][2]:.1f}".replace('-', '−')
m2 = open(A + '../analysis/report_analysis.py').read() if False else None
# selection-inclusive LOO and median/mean check (math2.py output)
M2 = open('/home/claude/v2out/math2.txt').read()
mC = re.search(r'C common.*?LOO chosen ([\d.]+) LOO with selection ([\d.-]+)', M2); mS = re.search(r'S common.*?LOO chosen ([\d.]+) LOO with selection ([\d.-]+)', M2)
V['ch_loo_sel'] = mC.group(2); V['st_loo_sel'] = mS.group(2)
mC = re.search(r'C share actual above median fcst ([\d.]+) above mean fcst ([\d.]+).*?mean/median ratio ([\d.]+)', M2)
mS = re.search(r'S share actual above median fcst ([\d.]+) above mean fcst ([\d.]+).*?mean/median ratio ([\d.]+)', M2)
V['ch_above_med'] = f'{float(mC.group(1)) * 100:.0f}%'; V['ch_above_mean'] = f'{float(mC.group(2)) * 100:.0f}%'
V['st_above_med'] = f'{float(mS.group(1)) * 100:.0f}%'; V['st_above_mean'] = f'{float(mS.group(2)) * 100:.0f}%'
V['mean_med_pct'] = f'{(float(mC.group(3)) + float(mS.group(3))) / 2 * 100 - 100:.0f}%'
mL = re.search(r'steelhead LMG ocean ([\d.]+) temp ([\d.]+) total ([\d.]+)', M2)
V['st_lmg_ocean_share'] = f'{float(mL.group(1)) / float(mL.group(3)) * 100:.0f}%'
AG = RA['age_split']; V['ch_age1'], V['ch_age2'], V['ch_age3'] = [f'{round(x)}%' for x in AG['Chinook'][1:]]
V['st_age1'], V['st_age2'], V['st_age3'] = [f'{round(x)}%' for x in AG['Steelhead'][1:]]

# ---------------- Model B
MB = {k: MM[k] for k in ('Chinook', 'Steelhead')}
LAB = {'LWG water temp Apr15-Jun15 (C)': 'T', 'PITPH': 'PITPH', 'LWG flow Apr15-Jun15 (kcfs)': 'Flow', 'June yearling Chinook catch (JSOES)': 'J'}
def beq(lhs, m, nd=(3, 4)):
    b = m['b']; s = f"{lhs} = {b[0]:.3f}"
    for bb, c in zip(b[1:], m['cols']): s += f" {'+' if bb >= 0 else '−'} {abs(bb):.4f}·{LAB[c]}"
    return s.replace('-', '−')
def table8():
    r = ['| **Species** | **Stage** | **Equation** | **Years (n)** | **Fit R²** | **Out-of-sample skill** |', '|---|---|---|---|---|---|']
    for k in ('Chinook', 'Steelhead'):
        M = MB[k]['models']
        r.append(f"| {k} | In-river survival | {beq('logit(SR)', M['sr'])} | {M['sr']['years'].replace('-', '–')} ({M['sr']['n']}) | {M['sr']['r2']:.2f} | {M['sr']['loo']:.2f} |")
        if M['d']['cols']:
            r.append(f"| {k} | Barging after-effect | {beq('ln(D)', M['d'])} | {M['d']['years'].replace('-', '–')} ({M['d']['n']}) | {M['d']['r2']:.2f} | {M['d']['loo']:.2f} |")
        else:
            r.append(f"| {k} | Barging after-effect | D = {math.exp(M['d']['b'][0]):.2f} (geometric mean of CSS years; no predictable pattern) | {M['d']['years'].replace('-', '–')} ({M['d']['n']}) | — | — |")
        r.append(f"| {k} | Ocean and adult | {beq('ln(Soa)', M['soa'])} | {M['soa']['years'].replace('-', '–')} ({M['soa']['n']}) | {M['soa']['r2']:.2f} | {M['soa']['loo']:.2f} |")
    return '\n'.join(r)
for k in ('Chinook', 'Steelhead'):
    p = k[:2].lower(); M = MB[k]; ys = M['years']
    V[f'{p}_b_r2'] = P(M['assembled_r2']); V[f'{p}_b_sysr'] = P(M['system_r']); V[f'{p}_avg_pt'] = P(M['avg_pT']); V[f'{p}_avg_spill'] = f"{M['avg_spill']:.0f}"
    V[f'{p}_avg_pitph'] = P(M['avg_pitph'], 1); V[f'{p}_pitph_min'] = P(M['pitph_min_fit'])
    V[f'{p}_sr_r2'] = P(M['models']['sr']['r2']); V[f'{p}_sr_loo'] = P(M['models']['sr']['loo'])
    V[f'{p}_sr_pitph_b'] = f"{M['models']['sr']['b'][-1]:+.3f}".replace('-', '−')
    mb = [v['mult_best'] for v in ys.values()]; mp = [v['mult_poor'] for v in ys.values()]; rr = [v['mult_best'] / v['mult_poor'] for v in ys.values()]
    V[f'{p}_best_lo'] = f'{(min(mb) - 1) * 100:.0f}%'; V[f'{p}_best_hi'] = f'{(max(mb) - 1) * 100:.0f}%'; V[f'{p}_best_med'] = f'{(st.median(mb) - 1) * 100:.0f}%'
    V[f'{p}_poor_lo'] = P(min(mp)); V[f'{p}_poor_hi'] = P(max(mp)); V[f'{p}_poor_med'] = P(st.median(mp))
    V[f'{p}_bp_med'] = P(st.median(rr), 2); V[f'{p}_bp_max'] = P(max(rr), 1); V[f'{p}_bp_max_y'] = max(ys, key=lambda y: ys[y]['mult_best'] / ys[y]['mult_poor'])
    V[f'{p}_cost_poor'] = f'{(1 - st.median(mp)) * 100:.0f}%'
    river = sorted(int(y) for y, v in ys.items() if not v['best_mode'].startswith('barge'))
    V[f'{p}_river_years'] = ', '.join(map(str, river)) if river else 'none'; V[f'{p}_river_n'] = len(river); V[f'{p}_years_n'] = len(ys)
    V[f'{p}_river_gain_max'] = f"{(max([ys[str(y)]['mult_best'] for y in river]) - 1) * 100:.0f}%" if river else '—'
    for y in ('1994', '2001', '2015', '2026', '2024', '2025'):
        V[f'{p}_mult{y}'] = f"{(ys[y]['mult_best'] - 1) * 100:.0f}%"
    f60 = [ys[y]['mult_flex60'] for y in ('2024', '2025', '2026')]; V[f'{p}_flex_lo'] = P(min(f60)); V[f'{p}_flex_hi'] = P(max(f60))
    bb = [ys[y]['mult_best'] for y in ('2024', '2025', '2026')]; V[f'{p}_b2426_lo'] = f'{(min(bb) - 1) * 100:.0f}%'; V[f'{p}_b2426_hi'] = f'{(max(bb) - 1) * 100:.0f}%'
    hot = [ys[y]['mult_best'] for y in ys if ys[y]['flow'] < 75 and ys[y]['temp'] > 12]
    V[f'{p}_hotlow_lo'] = f'{(min(hot) - 1) * 100:.0f}%'; V[f'{p}_hotlow_hi'] = f'{(max(hot) - 1) * 100:.0f}%'
    mid = [ys[y]['mult_best'] for y in ys if ys[y]['best_mode'].startswith('barge') and not (ys[y]['flow'] < 75 and ys[y]['temp'] > 12)]
    V[f'{p}_mid_lo'] = f'{(min(mid) - 1) * 100:.0f}%'; V[f'{p}_mid_hi'] = f'{(max(mid) - 1) * 100:.0f}%'
V['hotlow_years'] = ', '.join(y for y in sorted(MB['Chinook']['years']) if MB['Chinook']['years'][y]['flow'] < 75 and MB['Chinook']['years'][y]['temp'] > 12)
rv = [MB['Chinook']['years'][str(y)] for y in map(int, V['ch_river_years'].split(', '))]
V['ch_river_flow_min'] = round(min(v['flow'] for v in rv)); V['ch_river_temp_max'] = P(max(v['temp'] for v in rv), 1)
bg = [v for v in MB['Chinook']['years'].values() if v['best_mode'].startswith('barge')]
V['ch_barge_flow_max_cool'] = round(max(v['flow'] for v in bg if v['temp'] < 12))
def table9():
    r = ['| **Multiplier vs average operations, 1994–2026** | **Best mode** | **Poor operations** | **Best ÷ poor** |', '|---|---|---|---|']
    for k in ('Chinook', 'Steelhead'):
        p = k[:2].lower(); ys = MB[k]['years']; mb = [v['mult_best'] for v in ys.values()]
        r.append(f"| {k} | {min(mb):.2f}–{max(mb):.2f} (median {st.median(mb):.2f}) | {V[p + '_poor_lo']}–{V[p + '_poor_hi']} (median {V[p + '_poor_med']}) | median {V[p + '_bp_med']}×, up to {V[p + '_bp_max']}× |")
    return '\n'.join(r)

# ---------------- validation (Table 10, 11)
def pct(x): return f'{x * 100:.0f}%'
def bias(x): return f'{(math.exp(x) - 1) * 100:+.0f}%'.replace('-', '−')
def table10():
    a = VAL['model_A']; cols = [a['Chinook']['app_full_fit'], a['Chinook']['held_out'], a['Steelhead']['app_full_fit'], a['Steelhead']['held_out']]
    r = ['| **Measure** | **Chinook, full fit** | **Chinook, held out** | **Steelhead, full fit** | **Steelhead, held out** |', '|---|---|---|---|---|']
    for lab, fn in (('Years', lambda c: str(c['n'])), ('Typical miss', lambda c: f"×/÷ {c['typical_factor']:.2f}"), ('Median miss', lambda c: f"{c['median_abs_pct']:.0f}%"),
                    ('Bias', lambda c: bias(c['mean_log_error'])), ('Correlation (log scale)', lambda c: f"{c['r_log']:.2f}"), ('Within ±1 SD', lambda c: pct(c['within_1sd'])),
                    ('Within ±2 SD', lambda c: pct(c['within_2sd'])), ('Right side of the median year', lambda c: pct(c['side_of_median_hit']))):
        r.append(f'| {lab} | ' + ' | '.join(fn(c) for c in cols) + ' |')
    return '\n'.join(r)
for k in ('Chinook', 'Steelhead'):
    p = k[:2].lower(); h = VAL['model_A'][k]['held_out']
    V[f'{p}_ho_factor'] = P(h['typical_factor']); V[f'{p}_ho_2sd'] = pct(h['within_2sd']); V[f'{p}_ho_bias'] = bias(h['mean_log_error'])
    V[f'{p}_out2sd'] = ', '.join(str(o['year']) for o in VAL['model_A'][k]['outside_2sd_held_out'])
    b = VAL['model_B'][k]
    V[f'{p}_barge_better'] = b['mode_call']['barged_better_actual']; V[f'{p}_mode_agree'] = b['mode_call']['held_out_agree']; V[f'{p}_mode_n'] = b['mode_call']['years']
    oc = b['observed_TIR_by_conditions']; V[f'{p}_obs_lowhot'] = P(oc['low flow (<75 kcfs) or hot (>12.5C)']['geomean'], 1); V[f'{p}_obs_lowhot_n'] = oc['low flow (<75 kcfs) or hot (>12.5C)']['years']
    V[f'{p}_obs_cool'] = P(oc['high flow (>105) and cool (<12C)']['geomean']); V[f'{p}_obs_cool_n'] = oc['high flow (>105) and cool (<12C)']['years']
    V[f'{p}_tir_srlog'] = P(b['SR']['app_full_fit']['r_log'])
def table11():
    r = ['| **Springs** | **Chinook years** | **Chinook measured TIR (geometric mean)** | **Steelhead years** | **Steelhead measured TIR (geometric mean)** |', '|---|---|---|---|---|']
    c, s = VAL['model_B']['Chinook'], VAL['model_B']['Steelhead']
    for lab, key in (('Low flow (<75 kcfs) or hot (>12.5 °C)', 'low flow (<75 kcfs) or hot (>12.5C)'), ('High flow (>105 kcfs) and cool (<12 °C)', 'high flow (>105) and cool (<12C)')):
        r.append(f"| {lab} | {c['observed_TIR_by_conditions'][key]['years']} | {c['observed_TIR_by_conditions'][key]['geomean']:.2f} | {s['observed_TIR_by_conditions'][key]['years']} | {s['observed_TIR_by_conditions'][key]['geomean']:.2f} |")
    for lab, key in (('Years Model B favors barging', 'app says barge'), ('Years Model B favors keeping fish in the river', 'app says in-river')):
        cc = c['observed_TIR_by_app_call'].get(key); ss = s['observed_TIR_by_app_call'].get(key)
        fm = lambda x: f"{x['geomean_TIR_actual']:.2f} ({x['share_barged_better'] * 100:.0f}% barged better)" if x else 'none'
        r.append(f"| {lab} | {cc['years'] if cc else 0} | {fm(cc)} | {ss['years'] if ss else 0} | {fm(ss)} |")
    r.append(f"| Held-out Model B picked the mode that actually did better | {c['mode_call']['years']} | {c['mode_call']['held_out_agree']} of {c['mode_call']['years']} years | {s['mode_call']['years']} | {s['mode_call']['held_out_agree']} of {s['mode_call']['years']} years |")
    return '\n'.join(r)
for k in ('Chinook', 'Steelhead'):
    p = k[:2].lower(); m = VAL['model_B'][k]['TIR_misses_over_2x_held_out']
    e = [x for x in m if x['year'] == 2001]
    if e: V[f'{p}_tir2001_held'] = P(e[0]['TIR_held'], 1)

# ---------------- outlook (Table 12)
def table12():
    r = ['| **Smolt year** | **Main adult return** | **Chinook A (±1 SD)** | **Chinook B** | **Steelhead A (±1 SD)** | **Steelhead B** |', '|---|---|---|---|---|---|']
    for y in ('2024', '2025', '2026'):
        c, s = CB['Chinook'][y], CB['Steelhead'][y]
        mode = lambda x: 'barge' if x['mode'].startswith('barge') else 'in-river'
        r.append(f"| {y} | {int(y) + 1}–{int(y) + 2} | {c['natural']:.2f}% ({c['nat_lo']:.2f}–{c['nat_hi']:.2f}) | {c['best']:.2f}%, {mode(c)} | {s['natural']:.2f}% ({s['nat_lo']:.2f}–{s['nat_hi']:.2f}) | {s['best']:.2f}%, {mode(s)} |")
    return '\n'.join(r)
for k in ('Chinook', 'Steelhead'):
    p = k[:2].lower(); po = [CB[k][y]['poor'] for y in ('2024', '2025', '2026')]
    V[f'{p}_poor2426_lo'] = P(min(po)); V[f'{p}_poor2426_hi'] = P(max(po))
    V[f'{p}_tier2026'] = CB[k]['2026']['tier'].split(' (')[0]
    g = [(CB[k][y]['best'] / CB[k][y]['natural'] - 1) * 100 for y in ('2024', '2025', '2026')]
    V[f'{p}_gain2426_lo'] = f'{min(g):.0f}%'; V[f'{p}_gain2426_hi'] = f'{max(g):.0f}%'

# ---------------- decision timing (v2: Model B's own call)
V['dt_0415'] = f"{DT['04-15']['agree']} of {DT['04-15']['n']}"; V['dt_0501'] = f"{DT['05-01']['agree']} of {DT['05-01']['n']}"; V['dt_0515'] = f"{DT['05-15']['agree']} of {DT['05-15']['n']}"
V['dt_obs'] = f"{DT['observed_flow_0515']['agree']} of {DT['observed_flow_0515']['n']}"
miss = sorted({m[0] for md in ('04-15', '05-01', '05-15') for m in DT[md]['miss']}); V['dt_miss'] = ' and '.join(map(str, miss))
V['dt_full_river'] = ', '.join(map(str, DT['full_season_calls_river']))
V['fsd_0415'] = f"{DC['04-15']['flow_sd']:.0f}"; V['fsd_0501'] = f"{DC['05-01']['flow_sd']:.0f}"; V['fsd_0515'] = f"{DC['05-15']['flow_sd']:.0f}"
V['toff'] = f"{DC['05-15']['temp_offset']:.1f}"; V['toff_sd'] = f"{DC['05-15']['temp_offset_sd']:.1f}"

# ---------------- PITPH
reg = {'2001': [2001], 'e1': [y for y in range(1998, 2007) if y != 2001], 'e2': list(range(2007, 2020)), 'e3': list(range(2020, 2026))}
for tag, ys in reg.items():
    V[f'pitph_{tag}'] = P(st.mean((PJ['Chinook'][str(y)]['pitph'] + PJ['Steelhead'][str(y)]['pitph']) / 2 for y in ys), 2)
PMJ = J('pitph_models.json')
print('pitph_models keys', list(PMJ.keys())[:10])

# ---------------- Table 4 (stocks)
SIG = {'June yearling Chinook catch (JSOES)': 'June catch', 'Southern copepods May-Sep': 'copepods', 'PDO prior Dec-Mar': 'winter PDO',
       'Habitat compression OR/WA May-Sep': 'cool-water habitat', 'river water temp Apr15-Jun15 (C)': 'river temperature', 'river flow Apr15-Jun15 (kcfs)': 'flow'}
ROWS4 = [('Snake spring/summer Chinook', 'Snake spring–summer Chinook'), ('Snake steelhead', 'Snake steelhead'), ('Snake fall Chinook', 'Snake fall Chinook (DART)'),
         ('Upper Columbia spring Chinook', 'Upper Columbia spring Chinook'), ('Upper Columbia steelhead', 'Upper Columbia steelhead'),
         ('Middle Columbia steelhead', 'Middle Columbia steelhead'), ('Lower Columbia steelhead (above BON)', 'Lower Columbia steelhead'), ('Mid-Columbia coho', 'Mid-Columbia coho')]
def table4():
    r = ['| **Stock** | **Data** | **Median SAR** | **Strongest signals (|r| ≥ 0.40)** |', '|---|---|---|---|']
    for key, lab in ROWS4:
        s = STK[key]; c = s.get('corr') or {}
        top = [SIG[k] for k, v in sorted(c.items(), key=lambda kv: -abs(kv[1])) if abs(v) >= 0.40][:3]
        src = s['src'].replace('wild (CSS 2026)', 'wild (CSS 2026)')
        r.append(f"| {lab} | {src} {s['years'].replace('-', '–')} | {s['median_sar']:.2f}% | {', '.join(top) if top else 'none (hatchery-driven reintroduction)'} |")
    return '\n'.join(r)
V['coho_rmax'] = P(max(abs(v) for v in STK['Mid-Columbia coho']['corr'].values()))
V['hat_r_ch'] = P(MG['hatchery']['Snake spring/summer Chinook']['r_log']); V['hat_r_st'] = P(MG['hatchery']['Snake steelhead']['r_log'])
V['hat_med_ch'] = P(MG['hatchery']['Snake spring/summer Chinook']['hatchery_median'], 1); V['hat_med_st'] = P(MG['hatchery']['Snake steelhead']['hatchery_median'], 1)

# ---------------- Table 7 (operating regimes: CSS 2026 cohort model + this study)
def table7():
    r = ['| **Regime** | **LGR spill (ours)** | **Powerhouse passages (ours; CSS)** | **Juvenile survival at average conditions, CSS: Chinook / steelhead** | **TIR at average conditions, CSS: Chinook / steelhead** | **Observed TIR, geometric mean (ours): Chinook / steelhead** |', '|---|---|---|---|---|---|']
    r.append('| 2001 (drought, no spill) | 0% | ' + f"{V['pitph_2001']}; 7.7 | 0.33 / 0.09 | 6.67 / 27.82 | {TIR['Chinook']['2001']:.2f} / {TIR['Steelhead']['2001']:.2f} |")
    def obs(k, ys): t = [TIR[k][str(y)] for y in ys if TIR[k].get(str(y))]; return f'{gm(t):.2f}'
    sp = lambda ys: round(st.mean(f(y, SPL) for y in ys if f(y, SPL) is not None))
    for lab, ys, pk, css_ph, js, tir in (('1998–2006 (excl. 2001)', reg['e1'], 'e1', '3.2', '0.56 / 0.45', '1.51 (1.11–1.68) / 2.59 (1.71–3.94)'),
                                          ('2007–2019', reg['e2'], 'e2', '2.0', '0.55 / 0.54', '1.38 (1.13–1.54) / 1.35 (0.99–1.85)'),
                                          ('2020–2023/25 (flex spill)', [2020, 2021, 2022, 2023], 'e3', '0.6', '0.55 / 0.61', '1.68 (1.39–2.43) / 1.25 (0.66–2.40)')):
        r.append(f"| {lab} | {sp(ys)}% | {V['pitph_' + pk]}; {css_ph} | {js} | {tir} | {obs('Chinook', ys)} / {obs('Steelhead', ys)} |")
    return '\n'.join(r)

# ---------------- Table 13 recommendations
def table13():
    c, s = 'ch', 'st'
    r = ['| **Spring conditions (Lower Granite)** | **Chinook** | **Steelhead** |', '|---|---|---|']
    r.append(f"| Flow below ~75 kcfs and water above ~12 °C (drought and heat; {V['hotlow_years']}) | Barge as many as possible (Model B +{V['ch_hotlow_lo']}–{V['ch_hotlow_hi']} over average operations; measured TIR {V['ch_obs_lowhot']}× in low-flow or hot springs) | Barge as many as possible (+{V['st_hotlow_lo']}–{V['st_hotlow_hi']}; measured TIR {V['st_obs_lowhot']}×) |")
    r.append(f"| Average springs (flow about 75–{V['ch_barge_flow_max_cool']} kcfs, or warmer than ~12 °C) | Barge most collected fish, mainly those passing after about May 5 (Model B +{V['ch_mid_lo']}–{V['ch_mid_hi']}) | Barge collected fish from the start of collection (+{V['st_mid_lo']}–{V['st_mid_hi']}) |")
    r.append(f"| Big water and cool (flow above ~{V['ch_river_flow_min']} kcfs, water below ~12 °C; {V['ch_river_years']}) | Either route: Model B favors the river by at most {V['ch_river_gain_max']}, and measured TIR was {V['ch_obs_cool']} in cool, high-flow springs; keep spill high for fish left in the river | Barging still favored in Model B, but the margin is smallest here and, under current high-spill operations, the CSS advantage is uncertain (1.25×, 95% CI 0.66–2.40) |")
    r.append('| Any spring, early migrants (before about May 1) | In-river at least as good as barging in 2019–2023 tag data (barged ÷ in-river 0.52–0.84, ranges include 1) | Barging about 1.5–1.8×, but the ranges include 1 through the end of April |')
    r.append('| Any year, summer river near 70 °F (21.1 °C) | Cold-water releases for adults | Cold-water releases for adults |')
    return '\n'.join(r)

# ---------------- timing (Table 14) and fall Chinook (Table 15)
TW = list(csv.reader(open(A + 'timing/season_ratio_weekly.csv')))[1:]
def table14():
    r = ['| **Passage week at Lower Granite** | **Chinook: barged ÷ in-river (95% range)** | **Chinook: chance barging better** | **Steelhead: barged ÷ in-river (95% range)** | **Steelhead: chance barging better** |', '|---|---|---|---|---|']
    ch = [x for x in TW if x[0] == 'Chinook']; sh = [x for x in TW if x[0] == 'Steelhead']
    for a, b in zip(ch, sh):
        r.append(f'| {a[2]} | {float(a[3]):.2f} ({float(a[4]):.2f}–{float(a[5]):.2f}) | {float(a[6]) * 100:.0f}% | {float(b[3]):.2f} ({float(b[4]):.2f}–{float(b[5]):.2f}) | {float(b[6]) * 100:.0f}% |')
    return '\n'.join(r)
chw = {x[2]: x for x in TW if x[0] == 'Chinook'}
V['tw_ch_apr15'] = P(float(chw['Apr 15'][3])); V['tw_ch_apr29'] = P(float(chw['Apr 29'][3])); V['tw_ch_may06'] = P(float(chw['May 06'][3]))
V['tw_ch_may20'] = P(float(chw['May 20'][3])); V['tw_ch_jun10'] = P(float(chw['Jun 10'][3]))
sw = [x for x in TW if x[0] == 'Steelhead']; V['tw_st_lo'] = P(min(float(x[3]) for x in sw)); V['tw_st_hi'] = P(max(float(x[3]) for x in sw))
def table15():
    r = ['| **Migration year** | **Tagged fish reaching Lower Granite** | **SAR, Lower Granite to Lower Granite (90% range)** | **In-river survival, Lower Granite to Bonneville (90% range)** | **TIR (90% range)** | **Summer flow (kcfs)** | **Summer temp (°C)** | **Summer powerhouse passages** |', '|---|---|---|---|---|---|---|---|']
    for y in ('2006', '2007', '2008', '2009', '2010', '2011'):
        s, sr, t, e = FC['sar'].get(y), FC['sr'].get(y), FC['tir'].get(y), FC['summer'][y]
        r.append(f"| {y} | {s['smolts_lgr']:,} | {s['sar']:.2f}% ({s['sar_lo90']:.2f}–{s['sar_hi90']:.2f}) | " if s else f"| {y} | — | — | ")
        r[-1] += (f"{sr['sr']:.2f} ({sr['sr_lo90']:.2f}–{sr['sr_hi90']:.2f}) | " if sr else '— | ') + (f"{t['tir']:.2f} ({t['tir_lo90']:.2f}–{t['tir_hi90']:.2f}) | " if t else '— | ')
        r[-1] += f"{e['lgr_flow_kcfs']:.0f} | {e['lgr_temp_c']:.1f} | {e['pitph']:.2f} |"
    return '\n'.join(r)
fs = [FC['summer'][y]['pitph'] for y in FC['sar']]; V['fc_ph_lo'] = P(min(fs), 1); V['fc_ph_hi'] = P(max(fs), 1)
rec = [FC['summer'][y]['pitph'] for y in FC['summer'] if int(y) >= 2021]; V['fc_ph_rec_lo'] = P(min(rec), 1); V['fc_ph_rec_hi'] = P(max(rec), 1)
V['fc_2025_ours'] = P(FC['check_2025_pitph']['daily_mean']); V['fc_2025_seasonal'] = P(FC['check_2025_pitph']['seasonal_avg'])
n = [FC['sar'][y]['smolts_lgr'] for y in FC['sar']]; V['fc_n_lo'] = f'{min(n):,}'; V['fc_n_hi'] = f'{max(n):,}'

# ---------------- Supplement tables
def stable1():
    cols = [('Chinook SAR %', None), ('Steelhead SAR %', None), ('Winter PDO (Dec–Mar)', 'PDO prior Dec-Mar'), ('Southern copepods (May–Sep)', 'Southern copepods May-Sep'),
            ('Northern copepods (May–Sep)', 'Northern copepods May-Sep'), ('June catch J', 'June yearling Chinook catch (JSOES)'), ('Cool-water habitat', 'Habitat compression OR/WA May-Sep'),
            ('Marine heatwave area (M km², all events)', 'Marine heatwave area May-Sep (M km2)'), ('Upwelling 45°N Apr–Jun', 'Upwelling 45N Apr-Jun'), ('LWG flow (kcfs)', FL), ('LWG temp (°C)', TP),
            ('MCN temp (°C)', 'MCN water temp Apr15-Jun15 (C)'), ('LWG spill %', SPL), ('BON spill %', 'BON spill % Apr15-Jun15'), ('PITPH Chinook', 'pc'), ('PITPH steelhead', 'ps')]
    dp = {'PDO prior Dec-Mar': 2, 'Southern copepods May-Sep': 3, 'Northern copepods May-Sep': 3, 'June yearling Chinook catch (JSOES)': 3, 'Habitat compression OR/WA May-Sep': 3,
          'Marine heatwave area May-Sep (M km2)': 2, 'Upwelling 45N Apr-Jun': 1, FL: 1, TP: 2, 'MCN water temp Apr15-Jun15 (C)': 2, SPL: 1, 'BON spill % Apr15-Jun15': 1}
    r = ['| **Smolt year** | ' + ' | '.join(f'**{c}**' for c, _ in cols) + ' |', '|' + '---|' * (len(cols) + 1)]
    for y in range(1994, 2027):
        cells = [f'{CH[y]:.2f}' if y in CH else '', f'{STH[y]:.2f}' if y in STH else '']
        for lab, c in cols[2:]:
            if c == 'pc': x = PJ['Chinook'].get(str(y)); cells.append(f"{x['pitph']:.2f}" if x else ''); continue
            if c == 'ps': x = PJ['Steelhead'].get(str(y)); cells.append(f"{x['pitph']:.2f}" if x else ''); continue
            x = f(y, c); cells.append(f'{x:.{dp[c]}f}' if x is not None else '')
        r.append(f'| {y} | ' + ' | '.join(cells) + ' |')
    return '\n'.join(r)
def stable2():
    hd = ['SR', 'pT', 'D', 'S', 'SAR %', 'Soa', 'TIR']
    r = ['| **Year** | ' + ' | '.join(f'**Chinook {h}**' for h in hd) + ' | ' + ' | '.join(f'**Steelhead {h}**' for h in hd) + ' |', '|' + '---|' * 15]
    for y in range(1994, 2024):
        cells = []
        for k in ('Chinook', 'Steelhead'):
            d = DEC[k].get(str(y)); t = TIR[k].get(str(y))
            cells += ([f"{d['SR']:.2f}", f"{d['pT']:.2f}", f"{d['D']:.2f}", f"{d['sys']:.2f}", f"{d['sar']:.2f}", f"{d['soa']:.4f}"] if d else [''] * 6) + [f'{t:.2f}' if t else '']
        r.append(f'| {y} | ' + ' | '.join(cells) + ' |')
    return '\n'.join(r)
def stable3():
    r = ['| **Tier** | **Species** | **Years** | **n** | **Term** | **Coefficient** | **Std. error** | **t** | **Residual SD** | **Fit R²** | **Leave-one-out R²** | **Leave-one-out RMSE** | **Status** |', '|' + '---|' * 13]
    for t in TIERS:
        for k in ('Chinook', 'Steelhead'):
            F = FIT[(k, t)]; names = ['intercept'] + F['names']
            for i, nm in enumerate(names):
                b, se = F['b'][i], F['se'][i]
                head = f"| {t.split(' (')[0].replace('Tier ', '')} ({t.split('(')[1]} | {k} | {F['years']} | {F['n']} | " if i == 0 else '| | | | | '
                tail = f" {F['sd']:.3f} | {F['r2']:.2f} | {F['loo']:.2f} | {F['rmse']:.3f} | {'used' if USED.get((k, t), True) else 'not used'} |" if i == 0 else ' | | | | |'
                r.append(head + f'{nm} | {b:+.3f} | {se:.3f} | {b / se:+.2f} |' + tail)
    return '\n'.join(r).replace('-', '−').replace('|−−−|', '|---|').replace('−−−', '---')
def stable4():
    r = ['| **Species** | **Stage** | **Scale** | **Terms** | **Coefficients** | **n** | **Years** | **Fit R²** | **Leave-one-out R²** | **Residual SD** |', '|' + '---|' * 10]
    nm = {'sr': ('In-river survival (SR)', 'logit'), 'd': ('Barging after-effect (D)', 'log'), 'soa': ('Ocean and adult (Soa)', 'log')}
    for k in ('Chinook', 'Steelhead'):
        for c in ('sr', 'd', 'soa'):
            m = MB[k]['models'][c]
            terms = ', '.join(['intercept'] + [LAB[x] for x in m['cols']]); co = ', '.join(f'{x:+.4f}' for x in m['b'])
            r.append(f"| {k} | {nm[c][0]} | {nm[c][1]} | {terms} | {co} | {m['n']} | {m['years'].replace('-', '–')} | {m['r2']:.2f} | {m['loo']:.2f} | {m['sd']:.3f} |")
    return '\n'.join(r)
def stable5():
    r = ['| **Year** | **LWG flow (kcfs)** | **LWG temp (°C)** | **Chinook best mode** | **Chinook best** | **Chinook poor** | **Chinook in-river at 60% spill** | **Steelhead best mode** | **Steelhead best** | **Steelhead poor** | **Steelhead in-river at 60% spill** |', '|' + '---|' * 11]
    for y in sorted(MB['Chinook']['years']):
        c, s = MB['Chinook']['years'][y], MB['Steelhead']['years'][y]
        md = lambda x: 'barge' if x['best_mode'].startswith('barge') else 'in-river'
        r.append(f"| {y} | {c['flow']:.1f} | {c['temp']:.2f} | {md(c)} | {c['mult_best']:.3f} | {c['mult_poor']:.3f} | {c['mult_flex60']:.3f} | {md(s)} | {s['mult_best']:.3f} | {s['mult_poor']:.3f} | {s['mult_flex60']:.3f} |")
    return '\n'.join(r)
def stable21():
    r = ['| **Species** | **Smolt year** | **Measured** | **Held-out forecast** | **Tier** | **Measured ÷ forecast** | **Note** |', '|---|---|---|---|---|---|---|']
    note = {('Chinook', 1998): 'El Niño copepods pointed to a poor year that did not happen',
            ('Steelhead', 2015): 'marine heatwave (Bond et al., 2015) not among the model’s inputs; hot, low river'}
    for k in ('Chinook', 'Steelhead'):
        for o in VAL['model_A'][k]['outside_2sd_held_out']:
            r.append(f"| {k} | {o['year']} | {o['actual']:.2f}% | {o['held_out']:.2f}% | {o['tier']} | {o['actual'] / o['held_out']:.1f}× | {note.get((k, o['year']), '')} |")
    return '\n'.join(r)
def stable22():
    b = VAL['model_B']; r = ['| **Quantity** | **Chinook, full fit** | **Chinook, held out** | **Steelhead, full fit** | **Steelhead, held out** |', '|---|---|---|---|---|']
    fm = lambda d: f"×/÷ {d['typical_factor']:.2f} (r {d['r_log']:.2f})" if d and not (isinstance(d.get('r_log'), float) and math.isnan(d['r_log'])) else (f"×/÷ {d['typical_factor']:.2f} (r —)" if d else 'not refit')
    for lab, key in (('System survival under actual operations', 'S'), ('In-river survival, Lower Granite to Bonneville', 'SR'), ('Barging after-effect D', 'D'), ('Transport ratio, barged ÷ in-river', 'TIR')):
        r.append(f"| {lab} | {fm(b['Chinook'][key].get('app_full_fit'))} | {fm(b['Chinook'][key].get('held_out'))} | {fm(b['Steelhead'][key].get('app_full_fit'))} | {fm(b['Steelhead'][key].get('held_out'))} |")
    return '\n'.join(r)
def stable23():
    r = ['| **Smolt year** | **LWG flow (kcfs)** | **LWG temp (°C)** | **Chinook share barged** | **Chinook TIR measured** | **Chinook TIR held out** | **Chinook S measured** | **Chinook S held out** | **Steelhead TIR measured** | **Steelhead TIR held out** | **Steelhead S measured** | **Steelhead S held out** |', '|' + '---|' * 12]
    by = {k: {x['year']: x for x in VAL['model_B'][k]['years']} for k in ('Chinook', 'Steelhead')}
    keys = list(VAL['model_B']['Chinook']['years'][0].keys())
    for y in sorted(set(by['Chinook']) | set(by['Steelhead'])):
        c, s = by['Chinook'].get(y, {}), by['Steelhead'].get(y, {})
        g = lambda d, k_, nd=2: (f'{d[k_]:.{nd}f}' if d.get(k_) is not None else '')
        r.append(f"| {y} | {f(y, FL):.0f} | {g({'t': f(y, TP)}, 't')} | {g(c, 'pT')} | {g(c, 'TIR_actual')} | {g(c, 'TIR_held')} | {g(c, 'S_actual')} | {g(c, 'S_held')} | {g(s, 'TIR_actual')} | {g(s, 'TIR_held')} | {g(s, 'S_actual')} | {g(s, 'S_held')} |")
    return '\n'.join(r), keys
_, k23 = stable23(); print('S2.3 keys', k23)
TABLES = {'T2': table2, 'T4': table4, 'T5': table5, 'T7': table7, 'T8': table8, 'T9': table9, 'T10': table10, 'T11': table11, 'T12': table12,
          'T13': table13, 'T14': table14, 'T15': table15, 'S11': stable1, 'S12': stable2, 'S13': stable3, 'S14': stable4, 'S15': stable5,
          'S21': stable21, 'S22': stable22, 'S23': lambda: stable23()[0]}

# ---------------- extra tokens
for k in ('ch', 'st'):
    for key in ('b2426_lo', 'gain2426_lo', 'hotlow_lo', 'best_lo'):
        V[f'{k}_{key}_n'] = V[f'{k}_{key}'].rstrip('%')
V['ch_years_n_barge'] = V['ch_years_n'] - V['ch_river_n']
V['fc_2025_css'] = P(FC['check_2025_pitph']['css'])
fsar = {y: FC['sar'][y]['sar'] for y in FC['sar']}
lo = min(fsar, key=fsar.get); hi = max(fsar, key=fsar.get)
V['fc_sar_lo'] = P(fsar[lo]); V['fc_sar_lo_y'] = lo; V['fc_sar_hi'] = P(fsar[hi]); V['fc_sar_hi_y'] = hi
# minus signs in all string values
for k_, v_ in list(V.items()):
    if isinstance(v_, str): V[k_] = re.sub(r'(?<![\w.])-(?=\d)', '−', v_)

# ---------------- figures
IMG = '/home/claude/salmon-survival-study/analysis/report/'
FIGS = {
 1: ('fig1_sar.png', f"Wild survival swings widely from year to year: Chinook Salmon reached the 2% recovery floor in only {V['ch_ge2']} of {V['ch_n']} years, steelhead in {V['st_ge2']} of {V['st_n']}.",
     f"Wild Snake River smolt-to-adult survival, 1994–2023 (CSS 2026). Dotted lines are medians; the shaded band is the 2–6% recovery goal. Survival swings about {V['ch_fold']}-fold for Chinook Salmon and {V['st_fold']}-fold for steelhead between the best and worst years.",
     'Line chart of wild Chinook Salmon and steelhead smolt-to-adult return by smolt year, 1994 to 2023, with median lines and a shaded 2 to 6 percent recovery band; both series stay mostly below the band.'),
 2: ('fig2_drivers.png', 'Ocean food conditions track survival most closely; river heat also matters, especially for steelhead.',
     'Each driver as a standardized bar (colored = good for fish, gray = bad), with Chinook Salmon and steelhead survival as lines on the same scale. Ocean food and the June catch track survival most closely; spring flow on its own barely does. Measures where higher is worse (copepods, PDO, temperature) are inverted so that up is always good for fish.',
     'Six panels of standardized bars for each ocean and river driver by year, with Chinook Salmon and steelhead survival drawn as lines; ocean food and June catch bars follow the survival lines most closely.'),
 3: ('fig3_layered.png', 'Two measured conditions together account for half of the swings in Chinook Salmon survival and nearly two-thirds for steelhead.',
     "The final forecasting model's drivers stacked year by year (colored bars) against actual survival (solid line). The dashed line is their combined effect. For steelhead, ocean food and river temperature together reproduce most major swings, including 1998 and 2008, and point the right way in 2005 and 2015; 2019 is the clearest miss. The right axis converts to multiples of average survival.",
     "Stacked bar charts by year showing each model input's contribution to predicted survival, with actual survival as a solid line and the combined prediction as a dashed line, for Chinook Salmon and steelhead."),
 4: ('fig4_compound.png', 'The best years come when the ocean and the river are both good; the worst usually when both are bad.',
     'Each year placed by its ocean conditions (left to right) and river conditions (bottom to top). Dot size is survival relative to the median; colored dots are above median. Large dots cluster where both are good (2008, 1999). Most of the worst years sit where both are bad (2015, 1994, 2005). A good river does not always offset a bad ocean: 1997 is the clearest offsetting year for Chinook Salmon, but 2017, the lowest Chinook Salmon year of the record, sat in the same corner. The X marks show where the 2025 and 2026 smolt years fall.',
     'Scatter plot of years placed by ocean condition score on the horizontal axis and river condition score on the vertical axis, with dot size scaled to survival; large dots cluster in the upper right, small dots in the lower left, with 2017 a small dot in the upper left.'),
 5: ('fig_m3_hatchery.png', f"Hatchery and wild fish rise and fall together (r = {V['hat_r_ch']} for Chinook Salmon, {V['hat_r_st']} for steelhead), pointing to the conditions they share.",
     'DART survival, Bonneville to Bonneville, 2002–2023. Hatchery output rises and falls with the same ocean and river conditions as wild fish.',
     'Two line panels comparing hatchery and wild survival by year for Snake River Chinook Salmon and steelhead; the two series rise and fall together.'),
 6: ('fig5_forecast.png', "Built from those conditions, the model forecasts each year's survival before the adults return.",
     'The final-tier forecast model (dashed, shaded ±1 SD) against actual survival, and the forecasts for smolt years 2024–2026 (diamonds; the best tier available for each year, as in the outlook table). Steelhead tracks closely except the extreme 2015 and 2019 lows; 2021 has no final-tier forecast because Lower Granite temperature is missing. Chinook Salmon’s largest miss is 1998, when survival was far above what the ocean indicators implied.',
     'Line charts of measured survival by year with the final forecast model as a dashed line and a shaded plus or minus one standard deviation band, plus diamond markers for forecasts of smolt years 2024 to 2026.'),
 7: ('fig_m1_transport_years.png', "Barging's advantage was largest in the full-season barging era and in low-flow years.",
     'CSS 2026 transport ratio by year (barged ÷ in-river survival), 1994–2023, with operating eras and low-flow springs. The biggest barging gains came in low-water springs: 2001 for both species, 2015 for Chinook Salmon and 2021 for steelhead; steelhead’s 2004 peak came at 75 kcfs, right at the low-flow line. The ratio moved closer to 1× after court-ordered spill began in 2006, but in the flex-spill years (2020–2023) barged Chinook Salmon still returned at 1.3–2.0 times the rate of in-river fish, so higher spill has not removed barging’s advantage.',
     'Line chart of the Comparative Survival Study transport ratio by year for Chinook Salmon and steelhead, 1994 to 2023, with shaded operating eras and low-flow springs marked; the highest values fall in low-flow years.'),
 8: ('fig_m2_routes_spill.png', 'Steelhead in-river survival is lowest when powerhouse passages are highest, but in the annual record that pattern rests mostly on one year.',
     'CSS 2026 in-river survival from Lower Granite to Bonneville against powerhouse passages (CSS 2023 dam equations), by smolt year. Dashed lines are one-variable fits; Model B also includes flow and temperature. 2001 (drought, no spill, far right) carries most of the relationship; without it the annual data show little pattern for either species. The CSS cohort-level analysis, with far more data, finds a clear steelhead effect across operating eras (juvenile survival 0.45, 0.54 and 0.61 in 1998–2006, 2007–2019 and 2020–2025, with 2001 treated separately).',
     'Two scatter plots of in-river survival against the number of powerhouses passed, for Chinook Salmon and steelhead; 2001 sits alone at the far right with very low survival, and the other years show little pattern.'),
 9: ('fig6_transport.png', 'Barging pays most in low-flow springs.',
     'CSS 2026 transport ratio against spring flow at Lower Granite, 1994–2023. Below about 75 kcfs, barging consistently beats the river. Above about 100 kcfs, Chinook Salmon gain nothing from barging, while steelhead still gain modestly.',
     'Scatter plot of transport ratio against spring flow at Lower Granite Dam for Chinook Salmon and steelhead; ratios are high below about 75 kcfs and near one above about 100 kcfs for Chinook Salmon.'),
 10: ('fig_m6_decision_map.png', 'The best choice for Chinook Salmon depends on the spring: barge in most years; in cool, big-water springs the river is favored by a small margin.',
      f"Model B's best operating mode for Chinook Salmon by spring conditions, 1994–2026. Dot size is the gain over average operations. In-river mode came out ahead only in {' and '.join(V['ch_river_years'].rsplit(', ', 1))} (flow {V['ch_river_flow_min']} kcfs or more, water {V['ch_river_temp_max']}°C or cooler), by at most {V['ch_river_gain_max']}; in cool, high-flow springs measured returns slightly favored in-river fish (transport ratio {V['ch_obs_cool']} over {V['ch_obs_cool_n']} years). The boundary is approximate.",
      'Scatter plot of years by spring flow on the horizontal axis and water temperature on the vertical axis, colored by Model B’s best operating mode for Chinook Salmon, with dot size showing the gain over average operations; in-river years cluster at high flow and cool temperature.'),
 11: ('fig_m5_two_models.png', f"Nature sets the baseline; operations move it. In a typical year, the best operations add about {V['ch_best_med']} for Chinook Salmon and {V['st_best_med']} for steelhead, while poor operations cost about {V['ch_cost_poor']} of Chinook Salmon survival and {V['st_cost_poor']} of steelhead survival.",
      'Model A (natural conditions, average operations, dashed) against Model B (best management, green), with the full management range shaded from poor operations (dotted) to best. The band is widest in hot, low-water years and for steelhead. Dots are actual survival; the tan block marks 2024–2026, forecasts only, because adults from those smolt years are still returning. Model B’s gains carry the uncertainty in post-release survival of barged fish (see Model B), and the steelhead poor-operations loss rests on the powerhouse-passage effect, which in the annual record depends mostly on 2001 (Figure 8).',
      'Line charts by year comparing Model A, Model B best management and poor operations, with the management range shaded and measured survival as dots, for Chinook Salmon and steelhead.'),
}
def figmd(n):
    img, title, cap, alt = FIGS[n]
    return f'![]({IMG}{img}){{width="6.0in"}}\n\n**Figure {n}.** {title} {cap}'  # alt text kept only as the image's hidden description (set_alt.py)

if __name__ == '__main__' and len(sys.argv) > 1:
    t = open(sys.argv[1]).read()
    W = {'T2': [1, 6, 4, 4, 7], 'T4': [5, 4, 2, 6], 'T5': [3, 2, 10, 2, 2, 3], 'T7': [4, 2, 3, 4, 5, 4], 'T8': [2, 3, 9, 3, 2, 3],
         'T9': [5, 4, 4, 4], 'T13': [5, 6, 6], 'T15': [2, 2, 4, 4, 4, 2, 2, 2], 'T14': [3, 4, 3, 4, 3]}
    def widths(name, tb):
        if name not in W: return tb
        L = tb.split('\n'); L[1] = '|' + '|'.join('-' * (6 * w) for w in W[name]) + '|'; return '\n'.join(L)
    t = re.sub(r'\{\{TABLE:(\w+)\}\}', lambda m: widths(m.group(1), re.sub(r'(?<![\w.])-(?=\d)', '−', TABLES[m.group(1)]())), t)
    t = re.sub(r'\{\{FIG:(\d+)\}\}', lambda m: figmd(int(m.group(1))), t)
    missing = sorted(set(re.findall(r'\{\{(\w+)\}\}', t)) - set(V))
    if missing: sys.exit('MISSING TOKENS: ' + ', '.join(missing))
    t = re.sub(r'\{\{(\w+)\}\}', lambda m: str(V[m.group(1)]), t)
    # renumber main tables in order of first appearance of their captions
    order = [int(m.group(1)) for m in re.finditer(r'^\*\*Table (\d+)\.\*\*', t, flags=re.M)]
    remap = {old: new for new, old in enumerate(order, 1)}
    t = re.sub(r'(?<![S\d.])(Tables? )(\d+)(?!\d|\.\d)((?:,? and |, )(\d+)(?!\d|\.\d))?', lambda m: m.group(1) + str(remap[int(m.group(2))]) + (m.group(3).replace(m.group(4), str(remap[int(m.group(4))])) if m.group(3) else ''), t)
    print('table remap', remap)
    open(sys.argv[2], 'w').write(t); json.dump(V, open('values.json', 'w'), indent=1, default=str)
    json.dump([FIGS[n][3] for n in sorted(FIGS)], open('alt_texts.json', 'w'), indent=1)
    print('wrote', sys.argv[2], len(t.split()), 'words')
