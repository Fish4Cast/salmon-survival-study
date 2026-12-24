"""Step 2: CSS-style C0 group via a Cormack-Jolly-Seber model.

Occasions after release (tagging): 1 GRJ (Lower Granite collection), 2 GOJ, 3 LMJ, 4 MCJ,
5 JDJ, 6 Bonneville (B2J/BCC), 7 estuary trawl (TWX). Time-specific survival (phi) and
detection (p) per species x migration year. Fish transported or sampled at a collector are
removed at that occasion (losses on capture). Spillway (GRS) detections are not collections
and are ignored as captures.
  N_LGR  = tagged fish x phi0                         (tagged fish alive at Lower Granite)
  C0_LGR = N_LGR x (1-p1) x [1 - phi1 p2 - phi1 (1-p2) phi2 p3]
           (alive at LGR and never collected at LGR, LGS or LMN)
  SAR_C0 = adults among fish never collected at GRJ/GOJ/LMJ / C0_LGR
  TIR    = SAR_T / SAR_C0   (CSS definition), compared with CSS 2026 draft Tables A.46/A.57.
Simplification vs CSS: no LGR-equivalent adjustment of T and C1 for mortality before LGS/LMN,
and the last phi*p is confounded (only phi0-phi2, p1-p3 are used).
"""
import numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.special import expit

OCC = {'GRJ': 1, 'GOJ': 2, 'LMJ': 3, 'MCJ': 4, 'JDJ': 5, 'B2J': 6, 'BCC': 6, 'TWX': 7}
K = 7

tags = pd.read_csv('ptagis/tags_v2.csv', index_col=0)
ev = pd.read_csv('ptagis/collector_events_v2.csv', parse_dates=['t'])
import glob
d = pd.concat([pd.read_csv(p, dtype=str, usecols=['Tag Code', 'Site Name', 'First Time Value'])
               for p in glob.glob('ptagis/IS_*.csv')]).drop_duplicates()
d = d[d['Tag Code'].isin(tags.index)]
d['site'] = d['Site Name'].str.split(' - ').str[0]
d = d[d.site.isin(OCC)]
d['t'] = pd.to_datetime(d['First Time Value'], format='%m/%d/%Y %I:%M:%S %p')
rel = pd.to_datetime(d['Tag Code'].map(tags.rel_date), format='%m/%d/%Y')
d = d[(d.t - rel).dt.days.between(-1, 400)]
d['occ'] = d.site.map(OCC)

hist = {}
for tag, g in d.groupby('Tag Code'):
    hist[tag] = set(g.occ)
loss = {}
rm = ev[ev.cls.isin(['T', 'S'])]
for tag, g in rm.groupby('Tag Code'):
    loss[tag] = min(OCC[s] for s in g.site)


def fit_cjs(H, L):
    """H: (n,K) 0/1 captures at occasions 1..K; L: loss occasion (0 = none). All released at 0."""
    keys = [tuple(h) + (l,) for h, l in zip(H, L)]
    u, cnt = np.unique(np.array(keys), axis=0, return_counts=True)
    def nll(th):
        phi = expit(th[:K]); p = expit(th[K:])
        # chi[j] = P(never seen after occasion j | alive at j), j=0..K
        chi = np.ones(K + 1)
        for j in range(K - 1, -1, -1):
            chi[j] = (1 - phi[j]) + phi[j] * (1 - p[j]) * chi[j + 1]
        ll = 0.0
        for row, c in zip(u, cnt):
            h, l = row[:K], row[K]
            seen = np.nonzero(h)[0]
            if len(seen) == 0:
                ll += c * np.log(chi[0]); continue
            last = seen[-1]
            lp = 0.0
            for j in range(last + 1):          # occasions 1..last (index j -> occasion j+1)
                lp += np.log(phi[j]) + (np.log(p[j]) if h[j] else np.log(1 - p[j]))
            if not (l and l == last + 1):
                lp += np.log(chi[last + 1])
            ll += c * lp
        return -ll
    th0 = np.r_[np.full(K, 1.0), np.full(K, -1.0)]
    r = minimize(nll, th0, method='L-BFGS-B', bounds=[(-8, 8)] * (2 * K))
    return expit(r.x[:K]), expit(r.x[K:])


css = {('Chinook', 2019): 0.71, ('Chinook', 2020): 1.45, ('Chinook', 2021): 1.99, ('Chinook', 2022): 1.34, ('Chinook', 2023): 1.53,
       ('Steelhead', 2019): 2.11, ('Steelhead', 2020): 1.33, ('Steelhead', 2021): 6.25, ('Steelhead', 2022): 1.96, ('Steelhead', 2023): 1.68}
rows = []
import sys
SMOLT = len(sys.argv) > 1 and sys.argv[1] == 'smolt'
tt = tags[tags.mig_year.between(2019, 2023)].copy()
if SMOLT:   # only fish tagged Mar 1 - Jun 30 of their migration year (label year == real year)
    rd = pd.to_datetime(tt.rel_date, format='%m/%d/%Y')
    tt = tt[(rd.dt.year == tt.mig_year) & rd.dt.month.between(3, 6) & (tt.label_my == tt.mig_year)]
for (sp, y), g in tt.groupby(['species', 'mig_year']):
    idx = g.index
    H = np.zeros((len(idx), K), int)
    for i, tg in enumerate(idx):
        for o in hist.get(tg, ()):
            H[i, o - 1] = 1
    L = np.array([loss.get(tg, 0) for tg in idx])
    phi, p = fit_cjs(H, L)
    R0 = len(idx)
    N = R0 * phi[0]
    c0 = N * (1 - p[0]) * (1 - phi[1] * p[1] - phi[1] * (1 - p[1]) * phi[2] * p[2])
    nc = g[g.route == 'NC']
    sarc0 = nc.adult_sar.sum() / c0
    sarT = g[g.route == 'T'].adult_sar.mean()
    sarC1 = g[g.route == 'C1'].adult_sar.mean()
    rows.append(dict(species=sp, year=int(y), tagged=R0, N_LGR=round(N), p_GRJ=round(p[0], 3),
                     C0=round(c0), adults_C0=int(nc.adult_sar.sum()), SAR_C0=round(100 * sarc0, 2),
                     SAR_T=round(100 * sarT, 2), SAR_C1=round(100 * sarC1, 2),
                     TIR=round(sarT / sarc0, 2), CSS_TIR=css[(sp, int(y))]))
out = pd.DataFrame(rows)
out.to_csv('ptagis/cjs_c0_tir%s.csv' % ('_smolt' if SMOLT else ''), index=False)
print(out.to_string(index=False))
