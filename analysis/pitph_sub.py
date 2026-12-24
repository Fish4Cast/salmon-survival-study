"""Powerhouse passages (PITPH) for subyearling fall Chinook, Lower Granite to Bonneville, by year.

Coefficients: CSS 2023 Annual Report, Chapter 8 (McCann et al. 2023), Table 8.4 (subyearling Chinook).
Same equations and corrections as pitph.py (spill < 15% -> powerhouse = 1 - spill share; clamp to [0,1]).
Lower Granite has no flow term in Table 8.4 (blank), so b1 = 0 there.
Season: May 20 - July 15, the summer window CSS uses for subyearling Chinook (CSS 2026 draft, Figure 1.6).
Check: CSS 2026 draft (p. 21) reports cumulative PITPH 0.95 for Snake River subyearling Chinook in 2025.
"""
import csv, os, json, math
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitph as P
H = os.path.dirname(os.path.abspath(__file__))
TDA_P = float(os.environ.get('TDA_P', '0.995'))
COEF = {'LGR': (0.53, 0.0, -0.03652, -0.98139), 'LGS': (0.67, 0.00739, -0.06259, -0.40871),
        'LMN': (0.52, 0.00675, -0.06031, -0.47346), 'IHR': (0.70, 0.01077, -0.06438, 0.0),
        'MCN': (0.57, 0.00607, -0.05607, -0.34178), 'JDA': (0.53, 0.00890, -0.10694, 0.0),
        'TDA': (0.99, 0.00581, -0.16326, 0.0),
        'BON_CC': (0.95, 0.0, -0.05952, 0.01178, -0.03208), 'BON_noCC': (0.99, 0.0, -0.07619, -0.00687, -0.04869)}
WIN = ('05-20', '07-15')


def season(proj, y):
    f = os.path.join(H, 'dart_env', f'{P.FILE[proj]}-{y}.csv')
    if not os.path.exists(f): return None
    q, s = [], []
    for r in csv.DictReader(open(f)):
        d = r.get('Date') or ''
        if not d.startswith(str(y)): continue
        if WIN[0] <= d[5:] <= WIN[1]:
            try: q.append(float(r['Outflow (kcfs)'])); s.append(float(r['Spill (kcfs)']))
            except (ValueError, KeyError): pass
    if len(q) < 40: return None
    Q = sum(q) / len(q); S = sum(s) / len(s)
    return Q, 100 * S / Q


def ph_dam(proj, y, Q, spill, ph1_share=0.4):
    if spill < 15: return min(1.0, max(0.0, 1 - spill / 100))
    st = Q - (24 if proj in P.SNAKE else 115)
    if proj == 'BON':
        p, b1, b2, b3, b4 = COEF['BON_CC' if y >= P.CC_FROM else 'BON_noCC']
        ph = 100 - spill
        return min(1.0, max(0.0, P.inv(P.logit(p) + b1 * st + b2 * spill + b3 * ph * ph1_share + b4 * ph * (1 - ph1_share))))
    p, b1, b2, b3 = COEF[proj]
    weir = 1 if (proj in P.WEIR_FROM and y >= P.WEIR_FROM[proj]) else 0
    x = P.inv(P.logit(p) + b1 * st + b2 * spill + b3 * weir)
    return min(1.0, max(0.0, x if proj == 'TDA' else x / p))


def pitph(y, ph1_share=0.4, spill_override=None):
    tot, parts, env = 0.0, {}, {}
    for pr in P.FILE:
        r = season(pr, y)
        if r is None: return None, None, None
        sp = r[1] if spill_override is None else spill_override
        v = ph_dam(pr, y, r[0], sp, ph1_share); parts[pr] = round(v, 3); tot += v
        env[pr] = (round(r[0], 1), round(r[1], 1))
    return round(tot, 3), parts, env


if __name__ == '__main__':
    out = {}
    for y in range(1994, 2027):
        v, parts, env = pitph(y)
        if v is None: continue
        out[str(y)] = {'pitph': v, 'pitph_ph1_20': pitph(y, 0.2)[0], 'pitph_ph1_60': pitph(y, 0.6)[0],
                       'by_dam': parts, 'lgr_flow_kcfs': env['LGR'][0], 'lgr_spill_pct': env['LGR'][1]}
    json.dump(out, open(os.path.join(H, 'pitph_sub.json'), 'w'), indent=1)
    for y, v in out.items(): print(y, v['pitph'], v['pitph_ph1_20'], v['pitph_ph1_60'], v['lgr_flow_kcfs'], v['lgr_spill_pct'])
    print('check 2025: CSS 0.95, ours', out.get('2025', {}).get('pitph'))
