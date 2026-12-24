"""Powerhouse passage index (PITPH), Lower Granite to Bonneville, by year, using the CSS method.

Method and coefficients: CSS 2023 Annual Report, Chapter 8 (McCann et al. 2023), Tables 8.2
(spring/summer Chinook) and 8.3 (steelhead), equations 8.2-8.3:
  at LGR, LGS, LMN, IHR, MCN, JDA: logit(bypass) = logit(FGE) + b1*stFlow + b2*Spill% + b3*Weir
                                   powerhouse = inv_logit(...) / FGE
  at TDA, BON:                     logit(powerhouse) = logit(P) + b1*stFlow + b2*Spill% (+ PH1%, PH2% at BON)
  stFlow = outflow - 24 kcfs (Snake projects) or - 115 kcfs (Columbia projects)
  CSS-recommended corrections: if spill < 15%, powerhouse = 1 - spill proportion; clamp to [0, 1].
  PITPH = sum over the eight dams.
Inputs: DART River Environment daily outflow and spill (dart_env/), averaged April 15 - May 31 as in
CSS 2023 Ch. 8 ("average flow and spill for the period April 15 to May 31").
Surface passage in service (weir = 1), per USACE / BPA: LGR RSW 2001, IHR RSW 2005, MCN TSWs 2007,
LMN RSW 2008, JDA TSWs 2008, LGS TSW 2009; Bonneville B2 corner collector routinely operated from 2004.
Bonneville powerhouse 1 / powerhouse 2 flow shares are not in DART; they are an assumption
(PH1_SHARE of powerhouse flow) and are varied for sensitivity.
"""
import csv, glob, math, os, sys, json
H = os.path.dirname(os.path.abspath(__file__))
logit = lambda p: math.log(p / (1 - p)); inv = lambda x: 1 / (1 + math.exp(-x))

#           FGE/P  stFlow    Spill%     Weir
TDA_P = float(os.environ.get('TDA_P', '0.995'))
COEF = {
 'Chinook': {'LGR': (0.75, 0.00226, -0.05234, -0.59574), 'LGS': (0.78, 0.01066, -0.08227, -0.34165),
             'LMN': (0.54, 0.01022, -0.07409, 0.0), 'IHR': (0.86, 0.01158, -0.09362, 0.0),
             'MCN': (0.78, 0.0, -0.05196, -0.16907), 'JDA': (0.65, 0.00503, -0.09075, 0.0),
             'TDA': (TDA_P, 0.00766, -0.16983, 0.0),   # printed as 1.00 (rounded); 0.995 used, 0.999 tested
             # BON: (P, stFlow, Spill%, PH1%, PH2%)
             'BON_CC': (0.90, 0.00331, -0.06787, -0.02574, 0.0), 'BON_noCC': (0.99, 0.00215, -0.08269, -0.04032, -0.03679)},
 'Steelhead': {'LGR': (0.85, 0.01066, -0.08227, -0.34165), 'LGS': (0.81, 0.00998, -0.07718, -0.42932),
               'LMN': (0.56, 0.01176, -0.06130, -0.49234), 'IHR': (0.95, 0.00664, -0.10070, 0.0),
               'MCN': (0.68, 0.00383, -0.06796, -0.31087), 'JDA': (0.87, 0.00554, -0.12883, 0.0),
               'TDA': (0.99, 0.00669, -0.17702, 0.0),
               'BON_CC': (0.81, 0.0, -0.03285, -0.01036, -0.03810), 'BON_noCC': (0.99, 0.0, -0.05589, -0.03213, -0.06391)},
}
WEIR_FROM = {'LGR': 2001, 'IHR': 2005, 'MCN': 2007, 'LMN': 2008, 'JDA': 2008, 'LGS': 2009}
CC_FROM = 2004
SNAKE = {'LGR', 'LGS', 'LMN', 'IHR'}
FILE = {'LGR': 'LWG', 'LGS': 'LGS', 'LMN': 'LMN', 'IHR': 'IHR', 'MCN': 'MCN', 'JDA': 'JDA', 'TDA': 'TDA', 'BON': 'BON'}


def season(proj, y):
    f = os.path.join(H, 'dart_env', f'{FILE[proj]}-{y}.csv')
    q, s = [], []
    for r in csv.DictReader(open(f)):
        d = r.get('Date') or ''
        if not d.startswith(str(y)): continue
        md = d[5:]
        if '04-15' <= md <= '05-31':
            try: q.append(float(r['Outflow (kcfs)'])); s.append(float(r['Spill (kcfs)']))
            except (ValueError, KeyError): pass
    if len(q) < 30: return None
    Q = sum(q) / len(q); S = sum(s) / len(s)
    return Q, 100 * S / Q


def ph_dam(sp, proj, y, Q, spill, ph1_share):
    if spill < 15:
        return min(1.0, max(0.0, 1 - spill / 100))
    st = Q - (24 if proj in SNAKE else 115)
    if proj == 'BON':
        P, b1, b2, b3, b4 = COEF[sp]['BON_CC' if y >= CC_FROM else 'BON_noCC']
        phflow = 100 - spill
        x = logit(P) + b1 * st + b2 * spill + b3 * phflow * ph1_share + b4 * phflow * (1 - ph1_share)
        return min(1.0, max(0.0, inv(x)))
    P, b1, b2, b3 = COEF[sp][proj]
    weir = 1 if (proj in WEIR_FROM and y >= WEIR_FROM[proj]) else 0
    x = logit(P) + b1 * st + b2 * spill + b3 * weir
    if proj == 'TDA':
        return min(1.0, max(0.0, inv(x)))
    return min(1.0, max(0.0, inv(x) / P))


def pitph_at(sp, y, spill_pct, ph1_share=0.4):
    """PITPH for year y's April 15 - May 31 flows if every dam spilled spill_pct (scenario use)."""
    tot = 0.0
    for p in FILE:
        r = season(p, y)
        if r is None: return None
        tot += ph_dam(sp, p, y, r[0], spill_pct, ph1_share)
    return round(tot, 3)


def pitph(sp, y, ph1_share=0.4):
    tot, parts = 0.0, {}
    for p in FILE:
        r = season(p, y)
        if r is None: return None, None
        v = ph_dam(sp, p, y, r[0], r[1], ph1_share); parts[p] = round(v, 3); tot += v
    return round(tot, 3), parts


if __name__ == '__main__':
    out = {}
    for sp in COEF:
        out[sp] = {}
        for y in range(1994, 2027):
            vals = {sh: pitph(sp, y, sh)[0] for sh in (0.2, 0.4, 0.6)}
            if vals[0.4] is None: continue
            out[sp][str(y)] = {'pitph': vals[0.4], 'pitph_ph1_20': vals[0.2], 'pitph_ph1_60': vals[0.6],
                               'by_dam': pitph(sp, y, 0.4)[1]}
    json.dump(out, open(os.path.join(H, 'pitph.json'), 'w'), indent=1)
    # check against CSS 2026 Ch. 2 regime averages (Apr 15 - May 31): 2001 7.7; 1998-2006 excl. 2001 3.2;
    # 2007-2019 2.0; 2020-2025 0.6 (text does not say which species; Figure 2.4 shows both)
    reg = {'2001': [2001], '1998-2006 (excl. 2001)': [y for y in range(1998, 2007) if y != 2001],
           '2007-2019': list(range(2007, 2020)), '2020-2025': list(range(2020, 2026))}
    css = {'2001': 7.7, '1998-2006 (excl. 2001)': 3.2, '2007-2019': 2.0, '2020-2025': 0.6}
    print('regime         CSS   Chinook(PH1 20/40/60%)        Steelhead(PH1 20/40/60%)')
    for k, ys in reg.items():
        row = []
        for sp in COEF:
            row.append('/'.join(f"{sum(out[sp][str(y)][key] for y in ys)/len(ys):.2f}" for key in ('pitph_ph1_20', 'pitph', 'pitph_ph1_60')))
        print(f'{k:24s} {css[k]:4.1f}   {row[0]:28s} {row[1]}')
    for sp in COEF:
        print(sp, {y: v['pitph'] for y, v in out[sp].items()})
