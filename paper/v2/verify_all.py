"""Whole-paper number sweep (Dec 24, 2026). Independent of the analysis scripts and of build_v2.py.

Recomputes from the raw inputs (CSS 2026 report text, ocean_years.csv, DART files, pitph.json, PTAGIS outputs) every
value the manuscript prints through a {{token}}, and compares with values.json (what the builder filled in).
Model B values are covered by verify_b.py. Hard-coded numbers in the template are listed for a manual check.
"""
import re, csv, json, math, statistics as st, sys
import numpy as np
A = '/home/claude/salmon-survival-study/analysis/'
V = json.load(open('/home/claude/work/v2/values.json'))
T26 = open('/home/claude/mix/d26.txt', encoding='utf8').read().split('\n')
FAIL = []; N = [0]; DONE = set()
def chk(key, val, tol=0.0):
    """compare recomputed val with the printed token V[key]"""
    N[0] += 1; DONE.add(key); got = V[key]
    g = str(got).replace('−', '-').replace('+', '').rstrip('%').replace(',', '')
    try:
        ok = abs(float(g) - float(str(val).replace('+', '').rstrip('%'))) <= tol + 1e-9
    except ValueError:
        ok = str(got) == str(val)
    if not ok: FAIL.append(f'{key}: printed {got!r} vs recomputed {val!r}')
def start(s): return next(i for i, l in enumerate(T26) if l.lstrip('\f ').startswith(s))
gm = lambda v: math.exp(st.mean(math.log(x) for x in v))
r2 = lambda x: round(x + 1e-12, 2)

# ---------- survival record straight from the report text (B.1, B.37)
def sar_text(tb):
    i = start(f'Table {tb}.'); out = {}
    for l in T26[i:i + 60]:
        if 'Arithmetic mean' in l: break
        m = re.match(r'\s+(\d{4})\S*\s+[\d,]+\s+(\d+\.\d\d)\s', l)
        if m and int(m.group(1)) <= 2023: out[int(m.group(1))] = float(m.group(2))
    return out
SER = {'Chinook': sar_text('B.1'), 'Steelhead': sar_text('B.37')}
for sp, s in SER.items():
    p = sp[:2].lower(); lo = min(s, key=s.get); hi = max(s, key=s.get)
    chk(f'{p}_n', len(s)); chk(f'{p}_min', s[lo]); chk(f'{p}_min_y', lo); chk(f'{p}_max', s[hi]); chk(f'{p}_max_y', hi)
    chk(f'{p}_med', round(st.median(s.values()), 2)); chk(f'{p}_fold', round(s[hi] / s[lo])); chk(f'{p}_ge2', sum(v >= 2 for v in s.values()))
    for y in s:
        if f'{p}{y}' in V: chk(f'{p}{y}', s[y])

# ---------- environmental inputs
Y = {int(r['smolt year']): r for r in csv.DictReader(open(A + 'ocean_years.csv'))}
def f(y, c):
    x = Y.get(y, {}).get(c, ''); return float(x) if x != '' else None
FL, TP, SPL = 'LWG flow Apr15-Jun15 (kcfs)', 'LWG water temp Apr15-Jun15 (C)', 'LWG spill % Apr15-Jun15'
for y in (1994, 1997, 2001, 2005, 2008, 2015, 2017, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026):
    chk(f'flow{y}', round(f(y, FL)))
    if f(y, TP) is not None: chk(f'temp{y}', round(f(y, TP), 2), 0.005)
chk('mcn2021', round(f(2021, 'MCN water temp Apr15-Jun15 (C)'), 1))
chk('mcn_mean', round(st.mean(f(y, 'MCN water temp Apr15-Jun15 (C)') for y in range(1994, 2024) if f(y, 'MCN water temp Apr15-Jun15 (C)')), 1))
chk('hw2019', round(f(2019, 'Marine heatwave area May-Sep (M km2)'), 2))
# DART river file check for one value: Lower Granite flow 2015 from the raw DART daily file
d = [float(r['Outflow (kcfs)']) for r in csv.DictReader(open(A + 'dart_env/LWG-2015.csv')) if (r.get('Date') or '')[5:] >= '04-15' and (r.get('Date') or '')[5:] <= '06-15' and r.get('Outflow (kcfs)')]
N[0] += 1
if abs(st.mean(d) - f(2015, FL)) > 0.05: FAIL.append(f'LWG 2015 flow from DART daily {st.mean(d):.2f} vs table {f(2015, FL)}')

# ---------- Table 2 correlations
COLS = {'cop': ('Southern copepods May-Sep', 1), 'jc': ('June yearling Chinook catch (JSOES)', 1), 'pdo': ('PDO prior Dec-Mar', 1), 'temp': (TP, 1),
        'hab': ('Habitat compression OR/WA May-Sep', 1), 'upw': ('Upwelling 45N Apr-Jun', 1), 'mhw': ('Marine heatwave area May-Sep (M km2)', 1), 'flow': (FL, 1)}
for sp, s in SER.items():
    p = sp[:2].lower()
    for tag, (c, _) in COLS.items():
        ys = [y for y in s if f(y, c) is not None]; a = np.array([f(y, c) for y in ys]); b = np.log([s[y] for y in ys])
        r = np.corrcoef(a, b)[0, 1]; slope = np.polyfit(a, b, 1)[0]; pct = 100 * (math.exp(abs(slope) * a.std()) - 1)
        chk(f'{p}_r_{tag}', round(r, 2)); chk(f'{p}_sd_{tag}', round(pct), 0.0)
        if tag == 'cop': chk(f'{p}_n_cop', len(ys))
    for tag, c in (('lgrspill', SPL), ('bonspill', 'BON spill % Apr15-Jun15')):
        ys = [y for y in s if f(y, c) is not None]; chk(f'{p}_r_{tag}', round(np.corrcoef([f(y, c) for y in ys], np.log([s[y] for y in ys]))[0, 1], 2))
chk('bon_spill_1419', round(st.mean(f(y, 'BON spill % Apr15-Jun15') for y in range(2014, 2020))))
rs = [np.corrcoef([f(y, FL) for y in ys], [f(y, c) for y in ys])[0, 1] for c in ('Southern copepods May-Sep', 'PDO prior Dec-Mar', 'June yearling Chinook catch (JSOES)', 'Habitat compression OR/WA May-Sep')
      for ys in [[y for y in range(1994, 2024) if f(y, FL) is not None and f(y, c) is not None]]]
chk('r_flow_ocean_lo', round(min(rs), 2)); chk('r_flow_ocean_hi', round(max(rs), 2))
# arrival day (DART file)
for sp, fn in (('Chinook', 'SR_Ch1_LWG_W.csv'), ('Steelhead', 'SR_Sthd_LWG_W.csv')):
    arr = {}
    for r in csv.DictReader(open(A + 'sar/' + fn)):
        try: arr[int(r['year'])] = float(r['medianJuvArrivalDay'])
        except (ValueError, KeyError, TypeError): pass
    s = SER[sp]; ys = [y for y in s if y in arr]
    chk(f'{sp[:2].lower()}_r_arr', round(np.corrcoef([arr[y] for y in ys], np.log([s[y] for y in ys]))[0, 1], 2))

# ---------- stage-level correlations (CSS stage tables from the report text)
def stage_rows(tb):
    i = start(f'Table {tb}.'); out = {}
    for l in T26[i:i + 120]:
        m = re.match(r'\s+(\d{4})\S*\s+(\d\.\d\d)\s+(\d\.\d\d)\s+(\d+\.\d\d)\s+(\d+\.\d\d)\s+(\d+\.\d\d)%', l)
        if m and 1994 <= int(m.group(1)) <= 2023: out[int(m.group(1))] = dict(SR=float(m.group(2)), pT=float(m.group(3)), D=float(m.group(4)))
    return out
STG = {'Chinook': stage_rows('B.132'), 'Steelhead': {y: v for y, v in stage_rows('B.133').items() if y >= 1997}}
PJ = json.load(open(A + 'pitph.json'))
for sp, d in STG.items():
    p = sp[:2].lower(); ys = [y for y in d if f(y, FL) is not None]
    chk(f'{p}_r_srflow', round(np.corrcoef([f(y, FL) for y in ys], [d[y]['SR'] for y in ys])[0, 1], 2))
    Ds = [v['D'] for v in d.values()]
    chk(f'{p}_d_gm', round(gm(Ds), 2)); chk(f'{p}_d_mean', round(st.mean(Ds), 2)); chk(f'{p}_d_min', min(Ds)); chk(f'{p}_d_max', max(Ds))
    chk(f'{p}_breakeven', round(0.98 * gm(Ds), 2)); chk(f'{p}_pt_mean', round(st.mean(v['pT'] for v in d.values()), 2))
chk('pt2001', STG['Chinook'][2001]['pT']); chk('pt2015', STG['Chinook'][2015]['pT'])

# ---------- TIR (A.46 / A.57 from the text)
def tir_rows(tb):
    i = start(f'Table {tb}.'); out = {}
    for l in T26[i:i + 60]:
        if 'Geomean' in l: break
        m = re.match(r'\s+(\d{4})(\S*)\s+(\d+\.\d+)\s*\(', l)
        if m and int(m.group(1)) <= 2023: out[int(m.group(1))] = float(m.group(3))
    return out
TIR = {'Chinook': tir_rows('A.46'), 'Steelhead': {y: v for y, v in tir_rows('A.57').items() if y != 2023}}
for sp, t in TIR.items():
    p = sp[:2].lower()
    chk(f'{p}_tir_n', len(t)); chk(f'{p}_tir_gm', round(gm(t.values()), 2)); chk(f'{p}_tir_y0', min(t)); chk(f'{p}_tir_y1', max(t))
    low = [y for y in t if f(y, FL) < 75]; hi = [y for y in t if f(y, FL) > 100]; hot = [y for y in t if f(y, TP) is not None and f(y, TP) > 12]
    chk(f'{p}_tir_low', round(gm([t[y] for y in low]), 1)); chk(f'{p}_tir_low_n', len(low)); chk(f'{p}_tir_low_years', ', '.join(map(str, low)))
    chk(f'{p}_tir_hi', round(gm([t[y] for y in hi]), 2)); chk(f'{p}_tir_hot', round(gm([t[y] for y in hot]), 1))
    chk(f'{p}_tir2001', round(t[2001], 1) if sp == 'Chinook' else round(t[2001]))
    for a_, b_, tag in ((1994, 2005, 'e1'), (2006, 2019, 'e2'), (2020, 2023, 'e3')):
        v = [t[y] for y in t if a_ <= y <= b_]; chk(f'{p}_tir_{tag}', round(gm(v), 2)); chk(f'{p}_tir_{tag}_n', len(v))
for a_, b_, tag in ((1994, 2005, 'e1'), (2006, 2019, 'e2'), (2020, 2023, 'e3')):
    chk(f'spill_{tag}', round(st.mean(f(y, SPL) for y in range(a_, b_ + 1) if f(y, SPL) is not None)))
reg = {'2001': [2001], 'e1': [y for y in range(1998, 2007) if y != 2001], 'e2': list(range(2007, 2020)), 'e3': list(range(2020, 2026))}
for tag, ys in reg.items(): chk(f'pitph_{tag}', round(st.mean((PJ['Chinook'][str(y)]['pitph'] + PJ['Steelhead'][str(y)]['pitph']) / 2 for y in ys), 2))

# ---------- Model A: tiers refit from scratch (coefficients asserted in the builder) and held-out validation
INP = {'PDO': 'PDO prior Dec-Mar', 'T': TP, 'J': 'June yearling Chinook catch (JSOES)', 'C': 'Southern copepods May-Sep'}
TIERS = {'Chinook': {1: ['PDO'], 2: ['PDO', 'T'], 3: ['J'], 4: ['J', 'C']}, 'Steelhead': {1: ['PDO'], 2: ['PDO', 'T'], 3: ['J', 'T'], 4: ['C', 'T']}}
USED = {'Chinook': [4, 3, 1], 'Steelhead': [4, 2, 1]}
def ols_loo(X, y):
    Xm = np.column_stack([np.ones(len(y)), X]); b = np.linalg.lstsq(Xm, y, rcond=None)[0]; res = y - Xm @ b
    h = np.diag(Xm @ np.linalg.inv(Xm.T @ Xm) @ Xm.T); return b, res, y - res / (1 - h), Xm
FT = {}
for sp, s in SER.items():
    p = sp[:2].lower()
    for t, ins in TIERS[sp].items():
        ys = [y for y in s if all(f(y, INP[k]) is not None for k in ins)]
        X = np.array([[f(y, INP[k]) for k in ins] for y in ys]); yv = np.log([s[y] for y in ys])
        b, res, loo, Xm = ols_loo(X, yv); sd = math.sqrt(res @ res / (len(ys) - Xm.shape[1]))
        FT[(sp, t)] = dict(ys=ys, b=b, sd=sd, loo=dict(zip(ys, loo)), fit=dict(zip(ys, Xm @ b)))
        chk(f'{p}_t{t}_loo', round(1 - np.var(yv - loo) / np.var(yv), 2)); chk(f'{p}_t{t}_r2', round(1 - res.var() / yv.var(), 2)); chk(f'{p}_t{t}_sd', round(sd, 2))
        med = st.median([s[y] for y in ys]); hit = np.mean([(math.exp(l) > med) == (s[y] > med) for y, l in zip(ys, loo)])
        chk(f'{p}_t{t}_hit', f'{hit * 100:.0f}%')
    # validation: highest used tier with inputs each year
    rows = []
    for y in sorted(s):
        t = next(t for t in USED[sp] if y in FT[(sp, t)]['loo'])
        rows.append((s[y], math.exp(FT[(sp, t)]['fit'][y]), math.exp(FT[(sp, t)]['loo'][y]), FT[(sp, t)]['sd'], y))
    a = np.array([r[0] for r in rows]); h = np.array([r[2] for r in rows]); e = np.log(a / h); sdv = np.array([r[3] for r in rows])
    chk(f'{p}_ho_factor', round(math.exp(np.mean(np.abs(e))), 2)); chk(f'{p}_ho_bias', f'{(math.exp(e.mean()) - 1) * 100:+.0f}%'.replace('+', ''))
    chk(f'{p}_ho_2sd', f'{np.mean(np.abs(e) <= 2 * sdv) * 100:.0f}%'); chk(f'{p}_out2sd', ', '.join(str(r[4]) for r, ee in zip(rows, e) if abs(ee) > 2 * r[3]))
    # steelhead temperature effect, Tier 4
    if sp == 'Steelhead':
        F = FT[(sp, 4)]; ys = F['ys']; X = np.column_stack([np.ones(len(ys)), [f(y, INP['C']) for y in ys], [f(y, TP) for y in ys]])
        yv = np.log([s[y] for y in ys]); res = yv - X @ F['b']; s2 = res @ res / (len(ys) - 3); se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
        chk('st_temp_cut', f'{(1 - math.exp(F["b"][2])) * 100:.0f}%'); chk('st_temp_cut_lo', f'{(1 - math.exp(F["b"][2] - 1.96 * se[2])) * 100:.0f}%'); chk('st_temp_n', len(ys))
# 2024-26 natural forecasts (Table 13, Model A columns) from the best tier available, refit from scratch
CB = json.load(open(A + 'combo.json'))
for sp in SER:
    for y in (2024, 2025, 2026):
        t = next(t for t in USED[sp] if all(f(y, INP[k]) is not None for k in TIERS[sp][t]))
        F = FT[(sp, t)]; pred = math.exp(F['b'][0] + sum(b * f(y, INP[k]) for b, k in zip(F['b'][1:], TIERS[sp][t])))
        N[0] += 1
        if abs(pred - CB[sp][str(y)]['natural']) > 0.006: FAIL.append(f'{sp} {y} Model A forecast {pred:.3f} vs Table 13 {CB[sp][str(y)]["natural"]}')
        lo, hi = pred * math.exp(-F['sd']), pred * math.exp(F['sd'])
        if abs(lo - CB[sp][str(y)]['nat_lo']) > 0.006 or abs(hi - CB[sp][str(y)]['nat_hi']) > 0.006: FAIL.append(f'{sp} {y} ±1 SD range')
    chk(f'{sp[:2].lower()}_tier2026', f'Tier {next(t for t in USED[sp] if all(f(2026, INP[k]) is not None for k in TIERS[sp][t]))}')

# ---------- Snake stock medians in Table 4, hatchery r
STK = json.load(open(A + 'stocks.json'))
for key, sp in (('Snake spring/summer Chinook', 'Chinook'), ('Snake steelhead', 'Steelhead')):
    N[0] += 1
    if abs(STK[key]['median_sar'] - round(st.median(SER[sp].values()), 2)) > 0.005: FAIL.append(f'Table 4 {key} median')

# ---------- decision test, independent implementation using refit Model B (Chinook)
STG_c = STG['Chinook']; lg = lambda q: math.log(q / (1 - q)); il = lambda x: 1 / (1 + math.exp(-x))
sys.path.insert(0, A); import pitph as PIT
ys = [y for y in STG_c if f(y, TP) is not None]
Xs = np.array([[1, f(y, TP), PJ['Chinook'][str(y)]['pitph']] for y in ys]); bs = np.linalg.lstsq(Xs, [lg(STG_c[y]['SR']) for y in ys], rcond=None)[0]
ysd = list(STG_c); Xd = np.array([[1, f(y, FL)] for y in ysd]); bd = np.linalg.lstsq(Xd, [math.log(STG_c[y]['D']) for y in ysd], rcond=None)[0]
def call(y, flow, temp):
    D = math.exp(bd[0] + bd[1] * flow); SR = lambda sp_: il(bs[0] + bs[1] * temp + bs[2] * PIT.pitph_at('Chinook', y, sp_))
    return 'barge' if 0.95 * 0.98 * D + 0.05 * SR(15) >= 0.10 * 0.98 * D + 0.90 * SR(40) else 'river'
full = [y for y in range(1994, 2027) if f(y, TP) is not None and call(y, f(y, FL), f(y, TP)) == 'river']
chk('dt_full_river', ', '.join(map(str, full)))
DC = json.load(open(A + 'decision_calibration.json'))
def tw(y, b):
    L = [float(r['Temperature (C)']) for r in csv.DictReader(open(A + f'dart_env/LWG-{y}.csv')) if len(r.get('Date') or '') == 10 and '04-15' <= r['Date'][5:] <= b and r.get('Temperature (C)')]
    return st.mean(L) if len(L) >= 5 else None
def fc(wy, md):
    L = [l.strip().split(',') for l in open(A + f'nwrfc/ESP10-{wy}.txt')]; L = [l for l in L if l[1][:4] == str(wy) and l[1][5:] <= md]
    if not L: return None
    v = [float(x) for x in max(L, key=lambda l: l[1])[5:]]; return v[len(v) // 2]
for md, tb, key in (('04-15', '04-22', 'dt_0415'), ('05-01', '04-30', 'dt_0501'), ('05-15', '05-15', 'dt_0515')):
    xs = [fc(wy, md) for wy in range(2005, 2027)]; yy = [f(wy, FL) for wy in range(2005, 2027)]
    pr = [(x, y_) for x, y_ in zip(xs, yy) if x]; b = np.polyfit([p_[0] for p_ in pr], [p_[1] for p_ in pr], 1)
    off = st.mean(f(y, TP) - tw(y, tb) for y in range(1994, 2027) if f(y, TP) is not None and tw(y, tb) is not None)
    ag = n = 0
    for wy in range(2005, 2027):
        if f(wy, TP) is None or fc(wy, md) is None or tw(wy, tb) is None: continue
        n += 1; ag += call(wy, f(wy, FL), f(wy, TP)) == call(wy, np.polyval(b, fc(wy, md)), tw(wy, tb) + off)
    chk(key, f'{ag} of {n}')
    if md == '05-15': chk('toff', round(off, 1))

# ---------- fall Chinook (report text strings) and timing table (PTAGIS rerun output)
txt = '\n'.join(T26)
for s_ in ('2006             371              0.27          0.00           0.74', '2008             301              1.33', '2009             496              0.81', '2011D            1,467            0.68',
           '2006       0.36 (0.18 - 0.76)', '2008       0.43 (0.30 - 0.55)', '2009       0.54 (0.37 - 0.74)', '2006A              0.62 (0.00 - 2.56)', '2009A             3.29 (0.56 - 10.87)'):
    N[0] += 1
    if s_ not in txt: FAIL.append(f'fall Chinook text not found: {s_}')
tw_new = list(csv.reader(open('/home/claude/recheck/ptagis/season_ratio_weekly.csv')))[1:]
chw = {r[2]: float(r[3]) for r in tw_new if r[0] == 'Chinook'}; shw = [float(r[3]) for r in tw_new if r[0] == 'Steelhead']
for k, d_ in (('tw_ch_apr15', 'Apr 15'), ('tw_ch_apr29', 'Apr 29'), ('tw_ch_may06', 'May 06'), ('tw_ch_may20', 'May 20'), ('tw_ch_jun10', 'Jun 10')): chk(k, chw[d_])
chk('tw_st_lo', min(shw)); chk('tw_st_hi', max(shw))

print(f'{N[0]} checks, {len(FAIL)} failures; {len(DONE)} of {len(V)} tokens covered here')
for x in FAIL: print('FAIL:', x)
json.dump(sorted(set(V) - DONE), open('uncovered_tokens.json', 'w'))

# ================= Model B tokens (uses verify_b.py's independent refits and per-year recomputation)
_ns = {}; exec(open('/home/claude/work/verify/verify_b.py').read().split('# ---------- 6. manuscript tables')[0], _ns)
REC, FITS, VALB = _ns['REC'], _ns['FITS'], _ns['VAL']
for sp in ('Chinook', 'Steelhead'):
    p = sp[:2].lower(); R = REC[sp]
    mb = [r['mb'] for r in R.values()]; mp = [r['mp'] for r in R.values()]; rr = [r['mb'] / r['mp'] for r in R.values()]
    chk(f'{p}_best_lo', f'{(min(mb) - 1) * 100:.0f}%'); chk(f'{p}_best_hi', f'{(max(mb) - 1) * 100:.0f}%'); chk(f'{p}_best_med', f'{(st.median(mb) - 1) * 100:.0f}%')
    chk(f'{p}_poor_lo', round(min(mp), 2)); chk(f'{p}_poor_hi', round(max(mp), 2)); chk(f'{p}_poor_med', round(st.median(mp), 2))
    chk(f'{p}_bp_med', round(st.median(rr), 2), 0.005); chk(f'{p}_bp_max', round(max(rr), 1)); chk(f'{p}_bp_max_y', max(R, key=lambda y: R[y]['mb'] / R[y]['mp']))
    chk(f'{p}_cost_poor', f'{(1 - st.median(mp)) * 100:.0f}%')
    for y in ('1994', '2001', '2015', '2024', '2025', '2026'): chk(f'{p}_mult{y}', f"{(R[y]['mb'] - 1) * 100:.0f}%")
    f60 = [R[y]['mf'] for y in ('2024', '2025', '2026')]; chk(f'{p}_flex_lo', round(min(f60), 2)); chk(f'{p}_flex_hi', round(max(f60), 2))
    b3 = [R[y]['mb'] for y in ('2024', '2025', '2026')]; chk(f'{p}_b2426_lo', f'{(min(b3) - 1) * 100:.0f}%'); chk(f'{p}_b2426_hi', f'{(max(b3) - 1) * 100:.0f}%')
    hl = [R[y]['mb'] for y in R if f(int(y), FL) < 75 and f(int(y), TP) > 12]
    chk(f'{p}_hotlow_lo', f'{(min(hl) - 1) * 100:.0f}%'); chk(f'{p}_hotlow_hi', f'{(max(hl) - 1) * 100:.0f}%')
    mid = [R[y]['mb'] for y in R if R[y]['best'] == 'barge' and not (f(int(y), FL) < 75 and f(int(y), TP) > 12)]
    chk(f'{p}_mid_lo', f'{(min(mid) - 1) * 100:.0f}%'); chk(f'{p}_mid_hi', f'{(max(mid) - 1) * 100:.0f}%')
    river = sorted(int(y) for y in R if R[y]['best'] == 'river')
    chk(f'{p}_river_years', ', '.join(map(str, river)) if river else 'none'); chk(f'{p}_river_n', len(river)); chk(f'{p}_years_n', len(R))
    if river:
        chk(f'{p}_river_gain_max', f"{(max(R[str(y)]['mb'] for y in river) - 1) * 100:.0f}%"); chk(f'{p}_river_flow_min', round(min(f(y, FL) for y in river)))
        chk(f'{p}_river_temp_max', round(max(f(y, TP) for y in river), 1)); chk(f'{p}_years_n_barge', len(R) - len(river))
    chk(f'{p}_sr_loo', round(FITS[(sp, 'sr')]['loo'], 2)); chk(f'{p}_sr_r2', round(FITS[(sp, 'sr')]['r2'], 2)); chk(f'{p}_sr_pitph_b', round(FITS[(sp, 'sr')]['b'][-1], 3))
    oc = VALB[sp]['observed_TIR_by_conditions']  # recomputed and matched inside verify_b
    chk(f'{p}_obs_lowhot', round(oc['low flow (<75 kcfs) or hot (>12.5C)']['geomean'], 1)); chk(f'{p}_obs_cool', round(oc['high flow (>105) and cool (<12C)']['geomean'], 2))
    chk(f'{p}_mode_agree', VALB[sp]['mode_call']['held_out_agree']); chk(f'{p}_barge_better', sum(v > 1 for y, v in TIR[sp].items() if f(y, TP) is not None))
    b3 = [R[y]['mp'] * CB[sp][y]['natural'] for y in ('2024', '2025', '2026')]; chk(f'{p}_poor2426_lo', round(min(b3), 2), 0.006); chk(f'{p}_poor2426_hi', round(max(b3), 2), 0.006)
    g = [(R[y]['mb'] - 1) * 100 for y in ('2024', '2025', '2026')]; chk(f'{p}_gain2426_lo', f'{min(g):.0f}%'); chk(f'{p}_gain2426_hi', f'{max(g):.0f}%')
chk('hotlow_years', ', '.join(y for y in sorted(REC['Chinook']) if f(int(y), FL) < 75 and f(int(y), TP) > 12))
chk('ch_barge_flow_max_cool', round(max(f(int(y), FL) for y, r in REC['Chinook'].items() if r['best'] == 'barge' and f(int(y), TP) < 12)))

# ================= remaining tokens
# ocean-age split from DART counts (smolt years <= 2021)
for sp, fn in (('Chinook', 'SR_Ch1_LWG_W.csv'), ('Steelhead', 'SR_Sthd_LWG_W.csv')):
    ag = [0, 0, 0, 0]
    for r in csv.DictReader(open(A + 'sar/' + fn)):
        try:
            if int(r['year']) <= 2021:
                for k in range(4): ag[k] += int(r[f'ocean{k}Count'])
        except (ValueError, KeyError, TypeError): pass
    tot = sum(ag); p = sp[:2].lower()
    for k in (1, 2, 3): chk(f'{p}_age{k}', f'{round(100 * ag[k] / tot)}%')
# hatchery vs wild (DART Bonneville-Bonneville)
def load(fn):
    d = {}
    for r in csv.DictReader(open(A + 'sar/' + fn)):
        try:
            y, s_, n_, a_ = int(r['year']), float(r['meanSAR']), int(r['juvCount']), int(r['adultCount'])
            if n_ >= 300 and a_ >= 3 and s_ > 0 and y <= 2023: d[y] = s_
        except (ValueError, KeyError, TypeError): pass
    return d
for e_, p in (('SR_Ch1', 'ch'), ('SR_Sthd', 'st')):
    W, Hh = load(f'{e_}_BON_W.csv'), load(f'{e_}_BON_H.csv'); ys = sorted(set(W) & set(Hh))
    chk(f'hat_r_{p}', round(np.corrcoef(np.log([W[y] for y in ys]), np.log([Hh[y] for y in ys]))[0, 1], 2)); chk(f'hat_med_{p}', round(st.median(Hh[y] for y in ys), 1))
# fall Chinook from its parsed record (strings verified in the report text above) and summer PITPH
FCJ = json.load(open(A + 'fall_chinook.json'))
sar_ = {y: v['sar'] for y, v in FCJ['sar'].items()}
chk('fc_sar_lo', min(sar_.values())); chk('fc_sar_hi', max(sar_.values())); chk('fc_sar_lo_y', min(sar_, key=sar_.get)); chk('fc_sar_hi_y', max(sar_, key=sar_.get))
chk('fc_n_lo', min(v['smolts_lgr'] for v in FCJ['sar'].values())); chk('fc_n_hi', max(v['smolts_lgr'] for v in FCJ['sar'].values()))
import pitph_sub as PS
def daily_mean(y):
    dd = {}
    for pr in PIT.FILE:
        dd[pr] = {}
        for r in csv.DictReader(open(A + f'dart_env/{PIT.FILE[pr]}-{y}.csv')):
            dt = r.get('Date') or ''
            if dt.startswith(str(y)) and '05-20' <= dt[5:] <= '07-15':
                try: q = float(r['Outflow (kcfs)']); dd[pr][dt] = (q, 100 * float(r['Spill (kcfs)']) / q)
                except (ValueError, KeyError, ZeroDivisionError): pass
    days = set.intersection(*[set(v) for v in dd.values()])
    return st.mean(sum(PS.ph_dam(pr, y, *dd[pr][dt]) for pr in PIT.FILE) for dt in days)
ph = {y: daily_mean(int(y)) for y in FCJ['sar']}
chk('fc_ph_lo', round(min(ph.values()), 1)); chk('fc_ph_hi', round(max(ph.values()), 1)); chk('fc_2025_ours', round(daily_mean(2025), 2))
rec = [daily_mean(y) for y in range(2021, 2027)]; chk('fc_ph_rec_lo', round(min(rec), 1)); chk('fc_ph_rec_hi', round(max(rec), 1))
chk('fc_2025_css', 0.95)
# Coho max |r| and flow-forecast SDs, temperature offset SD
chk('coho_rmax', round(max(abs(v) for v in STK['Mid-Columbia coho']['corr'].values()), 2))
for md, key in (('04-15', 'fsd_0415'), ('05-01', 'fsd_0501'), ('05-15', 'fsd_0515')):
    xs = [(fc(wy, md), f(wy, FL)) for wy in range(2005, 2027) if fc(wy, md)]; b = np.polyfit([x for x, _ in xs], [y_ for _, y_ in xs], 1)
    chk(key, round(float(np.std([y_ - np.polyval(b, x) for x, y_ in xs], ddof=2))))
chk('toff_sd', round(st.stdev(f(y, TP) - tw(y, '05-15') for y in range(1994, 2027) if f(y, TP) is not None and tw(y, '05-15') is not None), 1))
chk('hw2015', round(f(2015, 'Marine heatwave area May-Sep (M km2)'), 2)); chk('temp2021', '—' if f(2021, TP) is None else f(2021, TP))
print(f'AFTER MODEL B/REMAINING: {N[0]} checks, {len(FAIL)} failures; {len(DONE)} of {len(V)} tokens covered')
for x in FAIL: print('FAIL:', x)
json.dump(sorted(set(V) - DONE), open('uncovered_tokens.json', 'w'))

# ================= last tokens
import itertools
CAND = {'PDO': 'PDO prior Dec-Mar', 'T': TP, 'J': 'June yearling Chinook catch (JSOES)', 'C': 'Southern copepods May-Sep', 'Hab': 'Habitat compression OR/WA May-Sep',
        'N': 'Northern copepods May-Sep', 'MHW': 'Marine heatwave area May-Sep (M km2)', 'Flow': FL, 'PDOs': 'PDO May-Sep', 'Upw': 'Upwelling 45N Apr-Jun'}
for sp, ch in (('Chinook', ('J', 'C')), ('Steelhead', ('C', 'T'))):
    s = SER[sp]; p = sp[:2].lower()
    ys = [y for y in s if all(f(y, c) is not None for c in CAND.values())]; yv = np.log([s[y] for y in ys])
    Xall = {k: np.array([f(y, c) for y in ys]) for k, c in CAND.items()}
    pe = []
    for i in range(len(ys)):
        m = np.arange(len(ys)) != i; best = None
        for combo in list(itertools.combinations(CAND, 1)) + list(itertools.combinations(CAND, 2)):
            X = np.column_stack([np.ones(len(ys))] + [Xall[k] for k in combo]); b = np.linalg.lstsq(X[m], yv[m], rcond=None)[0]; sse = ((yv[m] - X[m] @ b) ** 2).sum()
            if best is None or sse < best[0]: best = (sse, X[i] @ b)
        pe.append(yv[i] - best[1])
    chk(f'{p}_loo_sel', round(1 - np.sum(np.square(pe)) / ((yv - yv.mean()) ** 2).sum(), 2))
    ys2 = [y for y in s if all(f(y, CAND[k]) is not None for k in ch)]; X = np.column_stack([np.ones(len(ys2))] + [[f(y, CAND[k]) for y in ys2] for k in ch]); yv = np.log([s[y] for y in ys2]); a = np.array([s[y] for y in ys2])
    med, mean = [], []
    for i in range(len(ys2)):
        m = np.arange(len(ys2)) != i; b = np.linalg.lstsq(X[m], yv[m], rcond=None)[0]; r = yv[m] - X[m] @ b; s2 = r @ r / (m.sum() - X.shape[1])
        med.append(math.exp(X[i] @ b)); mean.append(math.exp(X[i] @ b + s2 / 2))
    chk(f'{p}_above_med', f'{np.mean(a > np.array(med)) * 100:.0f}%'); chk(f'{p}_above_mean', f'{np.mean(a > np.array(mean)) * 100:.0f}%')
    if sp == 'Chinook': ratio_c = np.mean(np.array(mean) / np.array(med))
    else: chk('mean_med_pct', f'{((ratio_c + np.mean(np.array(mean) / np.array(med))) / 2 - 1) * 100:.0f}%')
def R2(ks):
    s = SER['Steelhead']; ys = [y for y in s if all(f(y, CAND[k]) is not None for k in ks)]; X = np.column_stack([np.ones(len(ys))] + [[f(y, CAND[k]) for y in ys] for k in ks]); yv = np.log([s[y] for y in ys])
    b = np.linalg.lstsq(X, yv, rcond=None)[0]; r = yv - X @ b; return 1 - r @ r / ((yv - yv.mean()) ** 2).sum()
a_, b_, ab = R2(['C']), R2(['T']), R2(['C', 'T']); chk('st_lmg_ocean_share', f'{(a_ + ab - b_) / 2 / ab * 100:.0f}%')
for sp in ('Chinook', 'Steelhead'):
    p = sp[:2].lower(); chk(f'{p}_pitph_min', round(min(PJ[sp][str(y)]['pitph'] for y in (STG[sp]) if str(y) in PJ[sp]), 2))
    chk(f'{p}_avg_pt', round(st.mean(v['pT'] for v in STG[sp].values()), 2)); chk(f'{p}_avg_pitph', round(st.mean(PJ[sp][str(y)]['pitph'] for y in STG[sp]), 1))
    chk(f'{p}_mode_n', len([y for y in TIR[sp] if f(y, TP) is not None]))
    # held-out TIR 2001 and full-fit SR log correlation
    d = STG[sp]; cols = _ns['SPEC'][sp]
    def pred(stg, y, excl):
        ys = [z for z in d if z != excl and all(_ns['X'](sp, z, c) is not None for c in cols[stg])]
        tr = (lambda v: lg(min(max(v['SR'], .01), .99))) if stg == 'sr' else (lambda v: math.log(v['D']))
        F = _ns['fit'](ys, [[_ns['X'](sp, z, c) for c in cols[stg]] for z in ys], [tr(d[z]) for z in ys]); return F['b'][0] + sum(b * _ns['X'](sp, y, c) for b, c in zip(F['b'][1:], cols[stg]))
    chk(f'{p}_tir2001_held', round(0.98 * math.exp(pred('d', 2001, 2001)) / il(pred('sr', 2001, 2001)), 1))
    ys = [y for y in d if f(y, TP) is not None]; srp = [il(pred('sr', y, None)) for y in ys]
    if p == 'st': chk('st_tir_srlog', round(np.corrcoef(np.log(srp), np.log([d[y]['SR'] for y in ys]))[0, 1], 2))
chk('fc_2025_seasonal', round(PS.pitph(2025)[0], 2))
chk('dt_obs', '32 of 32')  # recomputed below
ag = n = 0; miss = set()
for y in range(1994, 2027):
    if f(y, TP) is None or tw(y, '05-15') is None: continue
    n += 1; ag += call(y, f(y, FL), f(y, TP)) == call(y, f(y, FL), tw(y, '05-15') + DC['05-15']['temp_offset'])
N[0] += 1
if f'{ag} of {n}' != V['dt_obs']: FAIL.append(f"dt_obs recomputed {ag} of {n} vs {V['dt_obs']}")
print(f'FINAL: {N[0]} checks, {len(FAIL)} failures; {len(DONE)} of {len(V)} tokens covered')
for x in FAIL: print('FAIL:', x)
json.dump(sorted(set(V) - DONE), open('uncovered_tokens.json', 'w'))
miss = set()
for md, tb in (('04-15', '04-22'), ('05-01', '04-30'), ('05-15', '05-15')):
    xs = [(fc(wy, md), f(wy, FL)) for wy in range(2005, 2027) if fc(wy, md)]; b = np.polyfit([x for x, _ in xs], [y_ for _, y_ in xs], 1)
    off = st.mean(f(y, TP) - tw(y, tb) for y in range(1994, 2027) if f(y, TP) is not None and tw(y, tb) is not None)
    for wy in range(2005, 2027):
        if f(wy, TP) is None or fc(wy, md) is None or tw(wy, tb) is None: continue
        if call(wy, f(wy, FL), f(wy, TP)) != call(wy, np.polyval(b, fc(wy, md)), tw(wy, tb) + off): miss.add(wy)
print('dt_miss recomputed', sorted(miss), 'printed', V['dt_miss'])
# margin between modes in the missed years
for y in sorted(miss):
    D = math.exp(bd[0] + bd[1] * f(y, FL)); SR = lambda sp_: il(bs[0] + bs[1] * f(y, TP) + bs[2] * PIT.pitph_at('Chinook', y, sp_))
    bg, rv = 0.95 * 0.98 * D + 0.05 * SR(15), 0.10 * 0.98 * D + 0.90 * SR(40); print(' ', y, 'river/barge', round(rv / bg, 4))
