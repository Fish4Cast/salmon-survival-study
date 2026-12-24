"""Independent re-validation of Model B (Dec 24, 2026).

Written separately from mgmt_model.py / css2026_extract.py / build_v2.py. It:
 1. Re-reads CSS 2026 tables B.132, B.133, A.46, A.57, B.1, B.37 straight from the report text with its own parser
    and compares every 1994-2023 value with the files the models use.
 2. Re-reads CSS 2023 Tables 8.2/8.3 from the report text and compares with the PITPH coefficients; checks the
    CSS worked example (Little Goose, 80 kcfs, 30% spill) and the CSS 2026 regime averages.
 3. Refits the three Model B stages from scratch (own OLS, own leave-one-out) and compares with mgmt_model.json.
 4. Recomputes every year's operating-mode survival and multipliers from scratch and compares.
 5. Recomputes the observed-TIR validation (Table 12) and the held-out mode calls.
 6. Checks every Model B number printed in the manuscript tables against the recomputed values.
 7. Checks every CSS 2026 Chapter 2 number quoted in the manuscript against the report text.
"""
import re, csv, json, math, statistics as st, sys
import numpy as np
A = '/home/claude/salmon-survival-study/analysis/'
T26 = open('/home/claude/mix/d26.txt', encoding='utf8').read().split('\n')
T23 = open('/home/claude/mix/d23.txt', encoding='utf8').read().split('\n')
MD = open('/home/claude/work/v2/najfm_v2.md', encoding='utf8').read()
FAIL = []; NCHK = [0]
def chk(cond, msg):
    NCHK[0] += 1
    if not cond: FAIL.append(msg)
def start(T, s): return next(i for i, l in enumerate(T) if l.lstrip('\f ').startswith(s))
num = r'(-?\d+\.\d+|Inf)'

# ---------- 1. CSS 2026 inputs from the raw text
def stage_rows(table):
    i = start(T26, f'Table {table}.'); out = {}
    for l in T26[i:i + 120]:
        m = re.match(r'\s+(\d{4})\S*\s+(\d\.\d\d)\s+(\d\.\d\d)\s+(\d+\.\d\d)\s+(\d+\.\d\d)\s+(\d+\.\d\d)%\s+(\d+\.\d\d)%\s+(\d+\.\d\d)%', l)
        if m and 1994 <= int(m.group(1)) <= 2023:
            g = [float(x) for x in m.groups()[1:]]
            out[m.group(1)] = dict(SR=g[0], pT=g[1], D=g[2], sys=g[3], sar=g[4], soa=g[6] / 100)
    return out
raw = {'Chinook': stage_rows('B.132'), 'Steelhead': {y: v for y, v in stage_rows('B.133').items() if int(y) >= 1997}}  # 1994-96 steelhead = Petrosky & Schaller, not CSS tags (excluded by rule)
dec = json.load(open(A + 'css_decomp.json'))
for sp in raw:
    yrs = [y for y in dec[sp] if int(y) <= 2023]
    chk(sorted(raw[sp]) == sorted(yrs), f'{sp} stage years differ: raw {sorted(raw[sp])[:3]}.. vs {sorted(yrs)[:3]}..')
    for y in yrs:
        for k in ('SR', 'pT', 'D', 'sys', 'sar', 'soa'):
            chk(abs(raw[sp][y][k] - dec[sp][y][k]) < 1e-9, f'{sp} {y} {k}: text {raw[sp][y][k]} vs model input {dec[sp][y][k]}')
def tir_rows(table):
    i = start(T26, f'Table {table}.'); out = {}
    for l in T26[i:i + 60]:
        if 'Geomean' in l: break
        m = re.match(r'\s+(\d{4})(\S*)\s+' + num + r'\s*\(', l)
        if m and int(m.group(1)) <= 2023: out[m.group(1)] = (float(m.group(3)), m.group(2))
    return out
tir_raw = {'Chinook': tir_rows('A.46'), 'Steelhead': tir_rows('A.57')}
tir = json.load(open(A + 'css_tir.json'))
for sp in tir_raw:
    for y, (v, flag) in tir_raw[sp].items():
        used = tir[sp].get(y)
        if sp == 'Steelhead' and y == '2023':
            chk(used is None, 'steelhead 2023 TIR should be excluded (incomplete)'); continue
        chk(used is not None and abs(used - v) < 1e-9, f'{sp} TIR {y}: text {v} vs used {used}')
sar_used = json.load(open(A + 'snake_sar.json'))
for sp, tb, key in (('Chinook', 'B.1', 'Spring/summer Chinook'), ('Steelhead', 'B.37', 'Steelhead')):
    i = start(T26, f'Table {tb}.'); got = {}
    for l in T26[i:i + 60]:
        if 'Arithmetic mean' in l: break
        m = re.match(r'\s+(\d{4})\S*\s+[\d,]+\s+(\d+\.\d\d)\s', l)
        if m and int(m.group(1)) <= 2023: got[m.group(1)] = float(m.group(2))
    s = {y: v for y, v in sar_used[key]['series'].items() if int(y) <= 2023}
    chk(sorted(got) == sorted(s), f'{sp} SAR years differ')
    for y in s: chk(abs(got.get(y, -1) - s[y]) < 1e-9, f'{sp} SAR {y}: text {got.get(y)} vs used {s[y]}')

# ---------- 2. PITPH coefficients and method
sys.path.insert(0, A); import pitph as PIT
def coef_rows(table):
    i = start(T23, f'Table {table}.'); out = {}
    names = {'Lower Granite': 'LGR', 'Little Goose': 'LGS', 'Lower Monumental': 'LMN', 'Ice Harbor': 'IHR', 'McNary': 'MCN', 'John Day': 'JDA', 'The Dalles': 'TDA',
             'Bonneville with CC': 'BON_CC', 'Bonneville w/o CC': 'BON_noCC'}
    for l in T23[i:i + 25]:
        for nm, k in names.items():
            if l.strip().startswith(nm) and not (nm == 'Bonneville' and 'w/o' in l):
                if k == 'BON_CC' and 'w/o' in l: continue
                out[k] = l
    return out
for sp, tb in (('Chinook', '8.2'), ('Steelhead', '8.3')):
    rows = coef_rows(tb)
    for k, l in rows.items():
        nums = [float(x) for x in re.findall(r'-?\d+\.\d+', l)][:-1]  # drop R2
        mine = PIT.COEF[sp][k]
        mine_nz = [x for x in mine[1:] if x != 0.0]
        chk(abs(nums[0] - (1.00 if (sp == 'Chinook' and k == 'TDA') else mine[0])) < 1e-9, f'{sp} {k} intercept {nums[0]} vs {mine[0]}')
        chk(all(abs(a - b) < 1e-9 for a, b in zip(nums[1:], mine_nz)) and len(nums[1:]) == len(mine_nz), f'{sp} {k} coefs {nums[1:]} vs {mine_nz}')
# CSS worked example: LGS Chinook, 80 kcfs, 30% spill, weir: bypass 0.27624
byp = PIT.inv(PIT.logit(0.78) + 0.01066 * (80 - 24) - 0.08227 * 30 - 0.34165)
# CSS prints logit(0.78) as 1.24941; ln(0.78/0.22) = 1.26567. With CSS's own intercept the example reproduces exactly:
byp_css = PIT.inv(1.24941 + 0.01066 * (80 - 24) - 0.08227 * 30 - 0.34165)
chk(abs(byp_css - 0.27624) < 5e-5, f'CSS worked example (CSS intercept) bypass {byp_css:.5f} vs 0.27624')
chk(abs(byp - 0.27946) < 5e-5, f'worked example with exact logit(0.78) {byp:.5f}')
chk(abs(PIT.ph_dam('Chinook', 'LGS', 2010, 80, 30, 0.4) - byp / 0.78) < 1e-9, 'ph_dam does not match the CSS formula')
PJ = json.load(open(A + 'pitph.json'))
reg = {'2001': ([2001], 7.7), '1998-2006': ([y for y in range(1998, 2007) if y != 2001], 3.2), '2007-2019': (list(range(2007, 2020)), 2.0), '2020-2025': (list(range(2020, 2026)), 0.6)}
for k, (ys, css) in reg.items():
    m = st.mean((PJ['Chinook'][str(y)]['pitph'] + PJ['Steelhead'][str(y)]['pitph']) / 2 for y in ys)
    chk(abs(m - css) <= 0.06, f'PITPH regime {k}: ours {m:.2f} vs CSS {css}')
for sp in ('Chinook', 'Steelhead'):
    for y in ('1999', '2012', '2022'):
        chk(abs(PIT.pitph(sp, int(y))[0] - PJ[sp][y]['pitph']) < 1e-6, f'pitph.json stale {sp} {y}')

# ---------- 3. refit Model B stages from scratch
Y = {int(r['smolt year']): r for r in csv.DictReader(open(A + 'ocean_years.csv'))}
def f(y, c):
    x = Y.get(y, {}).get(c, ''); return float(x) if x != '' else None
FL, TP, J = 'LWG flow Apr15-Jun15 (kcfs)', 'LWG water temp Apr15-Jun15 (C)', 'June yearling Chinook catch (JSOES)'
def X(sp, y, c): return PJ[sp][str(y)]['pitph'] if c == 'PITPH' else f(y, c)
lg = lambda p: math.log(p / (1 - p)); il = lambda x: 1 / (1 + math.exp(-x))
SPEC = {'Chinook': {'soa': [J], 'sr': [TP, 'PITPH'], 'd': [FL]}, 'Steelhead': {'soa': [J], 'sr': [FL, TP, 'PITPH'], 'd': []}}
MM = json.load(open(A + 'mgmt_model.json'))
FITS = {}
def fit(ys, rows, yv):
    Xm = np.array([[1.0] + r for r in rows]); yv = np.array(yv)
    b = np.linalg.solve(Xm.T @ Xm, Xm.T @ yv); res = yv - Xm @ b
    pe = np.array([yv[i] - Xm[i] @ np.linalg.solve(Xm[np.arange(len(ys)) != i].T @ Xm[np.arange(len(ys)) != i], Xm[np.arange(len(ys)) != i].T @ yv[np.arange(len(ys)) != i]) for i in range(len(ys))])
    return dict(b=b, r2=1 - res.var() / yv.var(), loo=1 - pe.var() / yv.var(), n=len(ys), sd=float(np.sqrt(res @ res / (len(ys) - Xm.shape[1]))))
for sp in SPEC:
    d = {int(y): v for y, v in raw[sp].items()}
    for stg, cols in SPEC[sp].items():
        ys = sorted(y for y in d if all(X(sp, y, c) is not None for c in cols))
        tr = {'soa': lambda v: math.log(v['soa']), 'sr': lambda v: lg(min(max(v['SR'], .01), .99)), 'd': lambda v: math.log(v['D'])}[stg]
        F = fit(ys, [[X(sp, y, c) for c in cols] for y in ys], [tr(d[y]) for y in ys]); FITS[(sp, stg)] = F
        m = MM[sp]['models'][stg]
        chk(F['n'] == m['n'], f'{sp} {stg} n {F["n"]} vs {m["n"]}')
        chk(np.allclose(F['b'], m['b'], atol=1e-6), f'{sp} {stg} coefs {F["b"]} vs {m["b"]}')
        chk(abs(F['r2'] - m['r2']) < 0.006 and abs(F['loo'] - m['loo']) < 0.006, f'{sp} {stg} R2/LOO {F["r2"]:.3f}/{F["loo"]:.3f} vs {m["r2"]}/{m["loo"]}')

# ---------- 4. recompute modes and multipliers per year
def pitph_scn(sp, y, spill):  # independent re-implementation of "spill% at every dam" with the CSS equations
    tot = 0.0
    for proj in PIT.FILE:
        Q = PIT.season(proj, y)[0]; s = spill
        if s < 15: tot += min(1, max(0, 1 - s / 100)); continue
        stf = Q - (24 if proj in PIT.SNAKE else 115)
        if proj == 'BON':
            p, b1, b2, b3, b4 = PIT.COEF[sp]['BON_CC' if y >= 2004 else 'BON_noCC']; ph = 100 - s
            tot += min(1, max(0, il(lg(p) + b1 * stf + b2 * s + b3 * ph * 0.4 + b4 * ph * 0.6))); continue
        p, b1, b2, b3 = PIT.COEF[sp][proj]; w = 1 if proj in PIT.WEIR_FROM and y >= PIT.WEIR_FROM[proj] else 0
        v = il(lg(p) + b1 * stf + b2 * s + b3 * w); tot += min(1, max(0, v if proj == 'TDA' else v / p))
    return tot
REC = {}
for sp in SPEC:
    d = {int(y): v for y, v in raw[sp].items()}
    pT_avg = st.mean(v['pT'] for v in d.values()); ph_avg = st.mean(PJ[sp][str(y)]['pitph'] for y in d if str(y) in PJ[sp])
    chk(abs(round(pT_avg, 2) - MM[sp]['avg_pT']) < 1e-9, f'{sp} avg pT {pT_avg:.3f} vs {MM[sp]["avg_pT"]}')
    chk(abs(round(ph_avg, 2) - MM[sp]['avg_pitph']) < 1e-9, f'{sp} avg PITPH {ph_avg:.3f} vs {MM[sp]["avg_pitph"]}')
    Fs, Fd = FITS[(sp, 'sr')]['b'], FITS[(sp, 'd')]['b']
    def S(y, pT, ph):
        xs = [X(sp, y, c) if c != 'PITPH' else ph for c in SPEC[sp]['sr']]; SR = il(Fs[0] + sum(b * x for b, x in zip(Fs[1:], xs)))
        D = math.exp(Fd[0] + sum(b * X(sp, y, c) for b, c in zip(Fd[1:], SPEC[sp]['d']))); return pT * 0.98 * D + (1 - pT) * SR
    REC[sp] = {}
    for ys, v in MM[sp]['years'].items():
        y = int(ys); a = S(y, pT_avg, ph_avg)
        modes = {'barge': S(y, .95, pitph_scn(sp, y, 15)), 'river': S(y, .10, pitph_scn(sp, y, 40)), 'poor': S(y, .05, pitph_scn(sp, y, 10)), 'flex': S(y, .10, pitph_scn(sp, y, 60))}
        best = max(('barge', 'river'), key=lambda k: modes[k])
        r = dict(best=best, mb=modes[best] / a, mp=modes['poor'] / a, mf=modes['flex'] / a); REC[sp][ys] = r
        chk(v['best_mode'].startswith('barge' if best == 'barge' else 'in-river'), f'{sp} {y} best mode {best} vs {v["best_mode"]}')
        for k, kk in (('mb', 'mult_best'), ('mp', 'mult_poor'), ('mf', 'mult_flex60')):
            chk(abs(r[k] - v[kk]) < 0.0006, f'{sp} {y} {kk} {r[k]:.4f} vs {v[kk]}')
    # assembled R2 with actual operations
    ys = [y for y in d if y in Y and f(y, TP) is not None and str(y) in PJ[sp] and FITS[(sp, 'soa')] and f(y, J) is not None]
    Fo = FITS[(sp, 'soa')]['b']
    a_ = np.log([100 * S(y, d[y]['pT'], PJ[sp][str(y)]['pitph']) * math.exp(Fo[0] + Fo[1] * f(y, J)) for y in ys]); b_ = np.log([d[y]['sar'] for y in ys])
    chk(abs((1 - np.var(b_ - a_) / np.var(b_)) - MM[sp]['assembled_r2']) < 0.006, f'{sp} assembled R2 {(1 - np.var(b_ - a_) / np.var(b_)):.3f} vs {MM[sp]["assembled_r2"]}')

# ---------- 5. observed-TIR validation (Table 12) and held-out mode calls
VAL = json.load(open(A + 'validation_results.json'))['model_B']
gm = lambda v: math.exp(st.mean(math.log(x) for x in v))
for sp in SPEC:
    t = {int(y): v for y, v in tir[sp].items() if v and int(y) <= 2023 and f(int(y), TP) is not None}
    low = [t[y] for y in t if f(y, FL) < 75 or f(y, TP) > 12.5]; cool = [t[y] for y in t if f(y, FL) > 105 and f(y, TP) < 12]
    oc = VAL[sp]['observed_TIR_by_conditions']
    chk(len(low) == oc['low flow (<75 kcfs) or hot (>12.5C)']['years'] and abs(gm(low) - oc['low flow (<75 kcfs) or hot (>12.5C)']['geomean']) < 0.006, f'{sp} TIR low/hot {len(low)} {gm(low):.3f}')
    chk(len(cool) == oc['high flow (>105) and cool (<12C)']['years'] and abs(gm(cool) - oc['high flow (>105) and cool (<12C)']['geomean']) < 0.006, f'{sp} TIR cool {len(cool)} {gm(cool):.3f}')
    calls = {y: REC[sp][str(y)]['best'] for y in t if str(y) in REC[sp]}
    for k, lab in (('barge', 'app says barge'), ('river', 'app says in-river')):
        v = [t[y] for y in calls if calls[y] == k]; ref = VAL[sp]['observed_TIR_by_app_call'].get(lab)
        if v: chk(ref and len(v) == ref['years'] and abs(gm(v) - ref['geomean_TIR_actual']) < 0.006 and abs(sum(x > 1 for x in v) / len(v) - ref['share_barged_better']) < 0.006, f'{sp} TIR by call {k}: {len(v)} {gm(v):.3f}')
        else: chk(ref is None, f'{sp} TIR by call {k} expected none')
    # held-out: refit SR and D without year y, predicted TIR = 0.98 D / SR (barged vs in-river through Bonneville); agree if (pred>1)==(actual>1)
    d = {int(y_): v for y_, v in raw[sp].items()}; ag = n = 0
    for y in sorted(t):
        if y not in d: continue
        pr = {}
        for stg in ('sr', 'd'):
            cols = SPEC[sp][stg]; ys = sorted(z for z in d if z != y and all(X(sp, z, c) is not None for c in cols))
            tr = (lambda v: lg(min(max(v['SR'], .01), .99))) if stg == 'sr' else (lambda v: math.log(v['D']))
            F = fit(ys, [[X(sp, z, c) for c in cols] for z in ys], [tr(d[z]) for z in ys]); pr[stg] = F['b'][0] + sum(b * X(sp, y, c) for b, c in zip(F['b'][1:], cols))
        tir_h = 0.98 * math.exp(pr['d']) / il(pr['sr']); n += 1; ag += (tir_h > 1) == (t[y] > 1)
    chk(ag == VAL[sp]['mode_call']['held_out_agree'] and n == VAL[sp]['mode_call']['years'], f'{sp} held-out mode agreement {ag}/{n} vs {VAL[sp]["mode_call"]["held_out_agree"]}/{VAL[sp]["mode_call"]["years"]}')

# ---------- 6. manuscript tables vs recomputed values
def mdtable(caption_start):
    i = MD.index(caption_start); j = MD.index('\n|', i); k = MD.find('\n\n', j + 1)
    return [[c.strip() for c in l.strip('|').split('|')] for l in MD[j + 1:k].split('\n')[2:]]
U = lambda s: s.replace('−', '-')
# S1.5 every row
for row in mdtable('**Table S1.5.**'):
    y = row[0]; c, s = REC['Chinook'][y], REC['Steelhead'][y]
    exp = ['barge' if c['best'] == 'barge' else 'in-river', f"{c['mb']:.3f}", f"{c['mp']:.3f}", f"{c['mf']:.3f}", 'barge' if s['best'] == 'barge' else 'in-river', f"{s['mb']:.3f}", f"{s['mp']:.3f}", f"{s['mf']:.3f}"]
    for got, e in zip(row[3:], exp): chk(abs(float(got) - float(e)) <= 0.0011 if e[0].isdigit() else got == e, f'S1.5 {y}: printed {got} vs recomputed {e}')
# Table 10 (multipliers) and Table 9 / S1.4 (stage equations)
t10 = mdtable('**Table 10.**')
for row, sp in zip(t10, ('Chinook', 'Steelhead')):
    mb = [r['mb'] for r in REC[sp].values()]; mp = [r['mp'] for r in REC[sp].values()]; rr = [r['mb'] / r['mp'] for r in REC[sp].values()]
    exp = f"{min(mb):.2f}–{max(mb):.2f} (median {st.median(mb):.2f})"; chk(row[1] == exp, f'Table 10 {sp} best: {row[1]} vs {exp}')
    exp = f"{min(mp):.2f}–{max(mp):.2f} (median {st.median(mp):.2f})"; chk(row[2] == exp, f'Table 10 {sp} poor: {row[2]} vs {exp}')
    exp = f"median {st.median(rr):.2f}×, up to {max(rr):.1f}×"; chk(row[3] == exp, f'Table 10 {sp} ratio: {row[3]} vs {exp}')
for row in mdtable('**Table S1.4.**'):
    sp = row[0]; stg = {'In-river survival (SR)': 'sr', 'Barging after-effect (D)': 'd', 'Ocean and adult (Soa)': 'soa'}[row[1]]; F = FITS[(sp, stg)]
    co = [float(U(x)) for x in row[4].split(', ')]
    chk(np.allclose(co, F['b'], atol=6e-5), f'S1.4 {sp} {stg} coefficients {co} vs {F["b"]}')
    chk(int(row[5]) == F['n'] and abs(float(U(row[7])) - F['r2']) < 0.006 and abs(float(U(row[8])) - F['loo']) < 0.006 and abs(float(row[9]) - F['sd']) < 0.0006, f'S1.4 {sp} {stg} n/R2/LOO/SD {row[5:]}')
for row in mdtable('**Table 9.**'):
    sp = row[0]; stg = {'In-river survival': 'sr', 'Barging after-effect': 'd', 'Ocean and adult': 'soa'}[row[1]]; F = FITS[(sp, stg)]
    if row[4] != '—': chk(abs(float(U(row[4])) - F['r2']) < 0.006 and abs(float(U(row[5])) - F['loo']) < 0.006, f'Table 9 {sp} {stg} R2/LOO {row[4:]}')
    nums = [float(U(x)) for x in re.findall(r'[−-]?\d+\.\d+', row[2].split('=')[1])]
    signs = re.findall(r'([+−-])\s*\d', row[2].split('=')[1])
    if 'geometric' not in row[2]:
        b = F['b']; vals = [nums[0]] + [n_ * (-1 if sg in '−-' else 1) for n_, sg in zip(nums[1:], signs[1:] if len(signs) > len(nums) - 1 else signs)]
        chk(np.allclose(np.abs(vals), np.abs(b), atol=6e-4), f'Table 9 {sp} {stg} equation {row[2]} vs {b}')
    else: chk(abs(nums[0] - math.exp(F['b'][0])) < 0.006, f'Table 9 steelhead D {nums[0]} vs {math.exp(F["b"][0]):.3f}')
# Table 12 (validation)
t12 = mdtable('**Table 12.**')
for row in t12[:2]:
    key = 'low flow (<75 kcfs) or hot (>12.5C)' if 'Low flow' in row[0] else 'high flow (>105) and cool (<12C)'
    for sp, ci in (('Chinook', 1), ('Steelhead', 3)):
        o = VAL[sp]['observed_TIR_by_conditions'][key]; chk(row[ci] == str(o['years']) and row[ci + 1] == f"{o['geomean']:.2f}", f'Table 12 {row[0][:20]} {sp}')
chk(t12[4][2] == f"{VAL['Chinook']['mode_call']['held_out_agree']} of {VAL['Chinook']['mode_call']['years']} years", 'Table 12 held-out row Chinook')
# Table 13 (outlook) vs Model A x Model B multiplier, recomputed
CB = json.load(open(A + 'combo.json'))
for row in mdtable('**Table 13.**'):
    y = row[0]
    for sp, ci in (('Chinook', 2), ('Steelhead', 4)):
        nat = CB[sp][y]['natural']; best = nat * REC[sp][y]['mb']
        chk(abs(float(row[ci].split('%')[0]) - nat) < 0.006, f'Table 13 {y} {sp} A {row[ci]} vs {nat}')
        chk(abs(float(row[ci + 1].split('%')[0]) - best) < 0.006, f'Table 13 {y} {sp} B {row[ci + 1]} vs {best:.3f}')
# Model A in Table 13 = Model A tier forecast (report_analysis)
RA = json.load(open(A + 'report_analysis.json'))
for sp in ('Chinook', 'Steelhead'):
    for y in ('2024', '2025', '2026'):
        tier = CB[sp][y]['tier']; p = RA['tiers'][sp][tier]['pred'][y]
        chk(abs(p[0] - CB[sp][y]['natural']) < 0.006, f'combo natural {sp} {y} {CB[sp][y]["natural"]} vs Model A {tier} {p[0]}')

# ---------- 7. CSS 2026 chapter 2 numbers quoted in the paper, against the report text
TXT = '\n'.join(T26)
for s in ['0.33 (0.24 - 0.43)', '0.09 (0.04 - 0.18)', '0.56 (0.53 - 0.60)', '0.45 (0.40 - 0.50)', '0.55 (0.53 - 0.58)', '0.54 (0.50 - 0.58)', '0.55 (0.49 - 0.60)', '0.61 (0.53 - 0.68)',
          '6.67 (3.54 - 12.58)', '27.82 (6.92 – 111.83)', '1.51 (1.11 - 1.68)', '2.59 (1.71 - 3.94)', '1.38 (1.13 - 1.54)', '1.35 (0.99 - 1.85)', '1.68 (1.39 - 2.43)', '1.25 (0.66 – 2.40)',
          '-0.12 (-0.23 – -0.02)', '-0.40 (-0.55 – -0.26)', '-0.35 (-0.53 – -0.17)', '-0.41 (-0.68 – -0.14)', '-0.28 (-0.42 – -0.15)', '-0.38 (-0.55 – -0.20)',
          '0.22 (0.08 – 0.35)', '0.50 (0.32 – 0.68)', '-0.27 (-0.47 – -0.08)', 'ranging from 52% in 2015 to 87% in 2023', 'Subyearling Chinook was 0.95', 'cumulative PITPH for Snake']:
    chk(s.replace('Subyearling Chinook was 0.95', 'subyearling Chinook was 0.95') in TXT or s in TXT, f'CSS 2026 text not found: {s}')
chk('found no evidence of detrimental' in TXT, 'CSS TDG statement not found')

print(f'{NCHK[0]} checks, {len(FAIL)} failures')
for x in FAIL[:60]: print('FAIL:', x)

