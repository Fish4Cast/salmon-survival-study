"""Wild Snake River subyearling fall Chinook: stand-alone descriptive record (study v2.0).

Reads the CSS 2026 Draft Annual Report text (argv[1]) and extracts, for the Snake River wild/natural
subyearling fall Chinook group only:
  Table B.54  LGR-to-GRA SAR (%), without and with jacks, 90% CI, smolts arriving LGR
  Table A.8   in-river survival LGR-BON (SR), wild/natural column, 90% CI
  Table A.70  transport-to-in-river ratio (TIR) and D, 90% CI
Adds summer river conditions May 20 - July 15 (the CSS subyearling window): Lower Granite flow, spill %
and temperature, and powerhouse passages (PITPH) from CSS 2023 Table 8.4 (pitph_sub.py).
PITPH here is the mean of daily values over the window. That method reproduces the CSS 2026 figure for
2025 (CSS 0.95; daily mean 0.91; seasonal-average method 0.65), so it is used; both are written out.
No model is fitted: four SAR years cannot support one. Updates planned 2027-2029.
"""
import re, sys, os, csv, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitph as P, pitph_sub as S
H = os.path.dirname(os.path.abspath(__file__))
T = open(sys.argv[1], encoding='utf8').read().split('\n')
NUM = r'(\d+\.\d+|\d+)'


def block(start, stop, n=60):
    i = next(k for k, l in enumerate(T) if l.lstrip('\f ').startswith(start))
    out = []
    for l in T[i:i + n]:
        if stop in l and out: break
        out.append(l)
    return out


sar = {}
for l in block('Table B.54.', 'Arithmetic mean'):
    m = re.match(r'\s+(20\d\d)\S*\s+([\d,]+)\s+' + r'\s+'.join([NUM] * 6) + r'\s*$', l)
    if m:
        y = m.group(1); v = [float(x) for x in m.groups()[2:]]
        sar[y] = {'smolts_lgr': int(m.group(2).replace(',', '')), 'sar': v[0], 'sar_lo90': v[1], 'sar_hi90': v[2],
                  'sar_jacks': v[3], 'sar_jacks_lo90': v[4], 'sar_jacks_hi90': v[5]}

sr = {}
for l in block('Table A.8.', 'Geomean'):
    m = re.match(r'\s+(20\d\d)\S*\s+' + NUM + r' \(' + NUM + r' - ' + NUM + r'\)', l)
    if m: sr[m.group(1)] = {'sr': float(m.group(2)), 'sr_lo90': float(m.group(3)), 'sr_hi90': float(m.group(4))}

tir = {}
for l in block('Table A.70.', 'Geomean'):
    m = re.match(r'\s+(20\d\d)\S*\s+' + NUM + r' \(' + NUM + r' - ' + NUM + r'\)\s+' + NUM + r' \(' + NUM + r' - ' + NUM + r'\)', l)
    if m:
        g = [float(x) for x in m.groups()[1:]]
        tir[m.group(1)] = {'tir': g[0], 'tir_lo90': g[1], 'tir_hi90': g[2], 'd': g[3], 'd_lo90': g[4], 'd_hi90': g[5]}

assert set(sar) == {'2006', '2008', '2009', '2011'}, sar.keys()
assert set(sr) >= {'2006', '2008', '2009'} and set(tir) == {'2006', '2009'}, (sr.keys(), tir.keys())
sr = {y: v for y, v in sr.items() if y <= '2011'}   # wild column only; later rows belong to hatchery columns


def daily_env(proj, y):
    out = {}
    f = os.path.join(H, 'dart_env', f'{P.FILE[proj]}-{y}.csv')
    if not os.path.exists(f): return out
    for r in csv.DictReader(open(f)):
        d = r.get('Date') or ''
        if d.startswith(str(y)) and S.WIN[0] <= d[5:] <= S.WIN[1]:
            try:
                Q = float(r['Outflow (kcfs)']); Sp = float(r['Spill (kcfs)'])
                t = r.get('Temperature (C)') or ''
                out[d] = (Q, 100 * Sp / Q if Q > 0 else 0.0, float(t) if t else None)
            except (ValueError, KeyError): pass
    return out


def summer(y, spill_override=None):
    dd = {p: daily_env(p, y) for p in P.FILE}
    days = sorted(set.intersection(*[set(v) for v in dd.values()]))
    if len(days) < 40: return None
    tot = sum(sum(S.ph_dam(p, y, dd[p][d][0], dd[p][d][1] if spill_override is None else spill_override) for p in P.FILE) for d in days)
    lgr = [dd['LGR'][d] for d in days]
    temps = [x[2] for x in lgr if x[2] is not None]
    return {'pitph': round(tot / len(days), 3), 'pitph_seasonal_avg_method': S.pitph(y)[0],
            'lgr_flow_kcfs': round(sum(x[0] for x in lgr) / len(lgr), 1),
            'lgr_spill_pct': round(sum(x[1] for x in lgr) / len(lgr), 1),
            'lgr_temp_c': round(sum(temps) / len(temps), 2) if len(temps) >= 30 else None, 'days': len(days)}


env = {}
for y in range(1994, 2027):
    s = summer(y)
    if s: env[str(y)] = s
out = {
 'about': 'Wild/natural Snake River subyearling fall Chinook, CSS 2026 Draft Annual Report (Fish Passage Center, Aug 2026). '
          'Descriptive only; not fitted. Summer conditions May 20 - July 15.',
 'sources': {'sar': 'CSS 2026 draft Table B.54 (LGR-to-GRA)', 'sr': 'CSS 2026 draft Table A.8', 'tir': 'CSS 2026 draft Table A.70',
             'pitph': 'CSS 2023 Annual Report Ch. 8 Table 8.4; DART daily flow and spill', 'window': 'CSS 2026 draft Figure 1.6'},
 'notes': {'2007': 'SAR not possible (low sample size)', '2010': 'SAR not reported (high holdover)',
           '2011': 'SAR uses total tag release (no pre-assignment); all fish routed in-river, so no TIR',
           '2008': 'no TIR (no returning adults in the barged group)'},
 'check_2025_pitph': {'css': 0.95, 'daily_mean': env.get('2025', {}).get('pitph'), 'seasonal_avg': env.get('2025', {}).get('pitph_seasonal_avg_method')},
 'sar': sar, 'sr': sr, 'tir': tir, 'summer': env,
 'geomean_sar_excl_zero': 0.67, 'update_years': [2027, 2028, 2029],
}
json.dump(out, open(os.path.join(H, 'fall_chinook.json'), 'w'), indent=1)
for k in ('sar', 'sr', 'tir'): print(k, out[k])
for y in ('2006', '2008', '2009', '2011', '2025'): print(y, env.get(y))
print('check', out['check_2025_pitph'])
