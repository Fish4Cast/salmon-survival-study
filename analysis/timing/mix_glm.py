"""Step 1: per-fish logistic model of adult return.

Fish: wild spring/summer Chinook / steelhead first detected at Lower Granite juvenile (GRJ),
route T or C1 (ptagis_routes_v2.py), real migration years 2019-2023.
Covariates on the day the fish passed GRJ (DART / FPC daily data at LWG):
  doy   day of year of passage (centered at May 10 = doy 130, per 10 days)
  spill daytime spill % of daytime flow (centered at 50, per 10 points)
  flow  daytime flow (centered at 90 kcfs, per 10 kcfs)
Model: logit P(adult) = year + T + doy + doy^2 + spill + flow + T:doy + T:spill + T:flow
Year fixed effects absorb ocean conditions and anything else shared by a cohort, so the
spill/flow terms are within-year effects. T:spill tests whether spill on the passage day
matters differently for in-river (C1) fish than for barged fish (who leave the river).
Chinook adults exclude jacks.
"""
import glob, os, sys
import numpy as np, pandas as pd
import statsmodels.formula.api as smf

fs = [f for f in glob.glob('fpc/transport_LWG_*.csv') if os.path.getsize(f) > 0]
f = pd.concat([pd.read_csv(x) for x in fs]); f = f[f.Project == 'LWG']
f['Date'] = pd.to_datetime(f.Date); f = f.drop_duplicates('Date').set_index('Date')
f['spill_pct'] = 100 * f['Spill Day'] / f['Flow Day']

t = pd.read_csv('ptagis/tags_v2.csv', index_col=0, parse_dates=['lgr_date'])
m = t[t.mig_year.between(2019, 2023) & t.route.isin(['T', 'C1']) & t.lgr_date.notna()].copy()
m['day'] = m.lgr_date.dt.normalize()
m = m.join(f[['Flow Day', 'spill_pct']], on='day').dropna(subset=['Flow Day', 'spill_pct'])
m['y'] = m.adult_sar.astype(int)
m['T'] = (m.route == 'T').astype(int)
m['doy'] = (m.lgr_date.dt.dayofyear - 130) / 10
m['spill'] = (m.spill_pct - 50) / 10
m['flow'] = (m['Flow Day'] - 90) / 10
m['year'] = m.mig_year.astype(int).astype(str)

out = {}
for sp, g in m.groupby('species'):
    fit = smf.glm('y ~ C(year) + T*(doy + spill + flow) + I(doy**2)', g,
                  family=__import__('statsmodels.api').api.families.Binomial()).fit()
    print(f'\n===== {sp}: n={len(g)}, adults={g.y.sum()}')
    print(fit.summary2().tables[1].round(3).drop(columns=['z']).to_string())
    # T/C1 odds ratio (~ ratio of SARs at these low rates) across the season, at median spill/flow
    sp_med, fl_med = g.spill.median(), g.flow.median()
    b, V = fit.params, fit.cov_params()
    rows = []
    for d in [110, 120, 130, 140, 150, 160]:
        x = pd.Series(0.0, index=b.index)
        x['T'] = 1; x['T:doy'] = (d - 130) / 10; x['T:spill'] = sp_med; x['T:flow'] = fl_med
        est = x @ b; se = np.sqrt(x @ V @ x)
        rows.append({'passage': pd.Timestamp(2022, 1, 1) + pd.Timedelta(days=d - 1),
                     'T/C1': np.exp(est), 'lo95': np.exp(est - 1.96 * se), 'hi95': np.exp(est + 1.96 * se)})
    r = pd.DataFrame(rows); r['passage'] = r.passage.dt.strftime('%b %d')
    print(f'Barged vs in-river (odds ratio) at median spill {50+10*sp_med:.0f}% and flow {90+10*fl_med:.0f} kcfs:')
    print(r.round(2).to_string(index=False))
    out[sp] = (fit, r)
