"""Step 3: day-cluster bootstrap of the seasonal barged/in-river ratio from mix_glm.py.
Resamples passage days (with replacement) within each migration year, refits the model,
and reports percentile 95% intervals for T/C1 at fixed dates (median spill and flow)."""
import numpy as np, pandas as pd, warnings, sys
warnings.filterwarnings('ignore')
import statsmodels.api as sm, statsmodels.formula.api as smf
exec(open('scripts/mix_glm.py').read().split("out = {}")[0])
rng = np.random.default_rng(20261224)
DAYS = list(range(105, 163, 7)); B = int(sys.argv[1]) if len(sys.argv) > 1 else 300
res = {}
for sp, g in m.groupby('species'):
    spm, flm = g.spill.median(), g.flow.median()
    def curve(df):
        b = smf.glm('y ~ C(year) + T*(doy + spill + flow) + I(doy**2)', df, family=sm.families.Binomial()).fit().params
        return [np.exp(b['T'] + b['T:doy'] * (d - 130) / 10 + b['T:spill'] * spm + b['T:flow'] * flm) for d in DAYS]
    base = curve(g)
    days = {y: gg.groupby('day') for y, gg in g.groupby('year')}
    draws = []
    for _ in range(B):
        parts = []
        for y, grp in days.items():
            keys = list(grp.groups)
            for k in rng.choice(len(keys), len(keys)):
                parts.append(grp.get_group(keys[k]))
        try: draws.append(curve(pd.concat(parts)))
        except Exception: pass
    D = np.array(draws)
    r = pd.DataFrame({'passage': [(pd.Timestamp(2022,1,1)+pd.Timedelta(days=d-1)).strftime('%b %d') for d in DAYS],
                      'T/C1': np.round(base, 2), 'lo95': np.round(np.percentile(D, 2.5, 0), 2),
                      'hi95': np.round(np.percentile(D, 97.5, 0), 2), 'P(T>C1)': np.round((D > 1).mean(0), 2)})
    print(f'\n{sp} ({len(D)} bootstrap fits)'); print(r.to_string(index=False)); res[sp] = r
pd.concat(res).to_csv('ptagis/season_ratio_weekly.csv')
