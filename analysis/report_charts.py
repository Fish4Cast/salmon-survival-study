"""Charts for the Word report (PNG, 200 dpi)."""
import json, math, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, 'report'); os.makedirs(OUT, exist_ok=True)
A = json.load(open(os.path.join(H, 'report_analysis.json')))
snake = json.load(open(os.path.join(H, 'snake_sar.json')))
mg = json.load(open(os.path.join(H, 'mgmt.json')))
import csv
yrs = {int(r['smolt year']): r for r in csv.DictReader(open(os.path.join(H, 'ocean_years.csv')))}

INK = '#1f2a33'; MUTED = '#6b7782'; GRID = '#e3e7ea'
C_CH = '#2a6f97'; C_ST = '#d1603d'; C_OC = '#2a6f97'; C_FOOD = '#3a8f6e'; C_TEMP = '#d1603d'; C_FLOW = '#7b5ea7'; C_PDO = '#c9a227'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.edgecolor': '#9aa5ad', 'axes.labelcolor': INK,
                     'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.titleweight': 'bold', 'axes.titlesize': 10,
                     'axes.titlecolor': INK, 'legend.frameon': False})
CH = {int(y): v for y, v in snake['Spring/summer Chinook']['series'].items() if int(y) <= 2023}
ST = {int(y): v for y, v in snake['Steelhead']['series'].items() if int(y) <= 2023}
pct = FuncFormatter(lambda v, _: f'{v:g}%')


def save(fig, name):
    # Every year axis gets its year labels and a title, on every panel (Adam, Dec 21: no chart without a horizontal axis).
    fixed = False
    for ax in fig.axes:
        lo, hi = ax.get_xlim()
        if 1985 < lo < 2030 and 1990 < hi < 2035:
            ax.tick_params(axis='x', labelbottom=True, labelsize=7.5)
            if not ax.get_xlabel(): ax.set_xlabel('Smolt year (spring the young fish went to sea)', fontsize=7.5, color=MUTED)
            fixed = True
    if fixed and len(fig.axes) > 1:
        top = 0.95 if fig._suptitle is not None else 1
        bottom = 0.06 if fig.legends else 0
        fig.tight_layout(rect=(0, bottom, 1, top))
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches='tight', facecolor='white'); plt.close(fig)


def col(c):
    return {y: float(r[c]) for y, r in yrs.items() if r.get(c)}


# Fig 1: SAR over time
fig, ax = plt.subplots(figsize=(7.2, 3.4))
for d, c, lab in ((CH, C_CH, 'Wild spring/summer Chinook'), (ST, C_ST, 'Wild steelhead')):
    ys = sorted(d); ax.plot(ys, [d[y] for y in ys], color=c, lw=2, marker='o', ms=4, label=lab)
    ax.axhline(np.median(list(d.values())), color=c, lw=1, ls=':', alpha=0.8)
ax.axhspan(2, 6, color='#3a8f6e', alpha=0.06); ax.text(1994.3, 4.6, 'NPCC 2–6% recovery goal', color='#3a8f6e', fontsize=8)
ax.set_yscale('log'); ax.set_ylim(0.08, 6); ax.yaxis.set_major_formatter(pct); ax.set_yticks([0.1, 0.2, 0.5, 1, 2, 4])
for y, t, dx, dy in ((1997, 'big water,\nbad ocean', -14, 14), (2001, 'drought,\ngood ocean', 0, -48), (2008, 'cold ocean,\ncool river', 0, 14), (2015, 'drought + hot river\n+ ocean heatwave', 44, -6)):
    v = ST[y] if y == 2015 else CH[y]
    ax.annotate(t, (y, v), textcoords='offset points', xytext=(dx, dy), ha='center', fontsize=7, color=MUTED)
ax.set_xlim(1993.5, 2023.5); ax.set_ylabel('Smolt-to-adult return (log scale)')
ax.set_title('Snake River wild survival, smolt years 1994–2023 (dotted = median)', loc='left')
ax.legend(loc='upper right', fontsize=8)
save(fig, 'fig1_sar.png')

# Fig 2: individual drivers, sign-aligned z (up = good for fish) vs Chinook and steelhead log-SAR z
def z(d):
    v = np.array(list(d.values())); m, s = v.mean(), v.std(); return {y: (x - m) / s for y, x in d.items()}
lz_ch = z({y: math.log(v) for y, v in CH.items()}); lz_st = z({y: math.log(v) for y, v in ST.items()})
DRV = [('Southern copepods May-Sep', -1, 'Ocean food: warm-water copepods (inverted)', C_FOOD),
       ('June yearling Chinook catch (JSOES)', 1, 'Ocean survival check: June juvenile catch', C_FOOD),
       ('PDO prior Dec-Mar', -1, 'Ocean temperature: winter PDO (inverted)', C_PDO),
       ('Habitat compression OR/WA May-Sep', 1, 'Cool-water habitat off Oregon/Washington', C_PDO),
       ('LWG water temp Apr15-Jun15 (C)', -1, 'River: spring water temperature (inverted)', C_TEMP),
       ('LWG flow Apr15-Jun15 (kcfs)', 1, 'River: spring flow', C_FLOW)]
fig, axs = plt.subplots(3, 2, figsize=(7.4, 7.6), sharex=True)
for ax, (c, s, t, colr) in zip(axs.flat, DRV):
    d = {y: s * v for y, v in z(col(c)).items() if 1994 <= y <= 2026}
    ys = sorted(d)
    ax.bar(ys, [d[y] for y in ys], color=[colr if d[y] >= 0 else '#b9c2c9' for y in ys], width=0.75, alpha=0.9, label='driver (colored = good for fish, gray = bad)')
    for lz, cc, lab in ((lz_ch, C_CH, 'Chinook survival'), (lz_st, C_ST, 'steelhead survival')):
        yy = sorted(lz); ax.plot(yy, [lz[y] for y in yy], color=cc, lw=1.4, label=lab)
    r1 = A['effects']['Chinook'].get(next(k for k, v in A['effects']['Chinook'].items() if v and k), {})
    ax.set_title(t, loc='left', fontsize=8.5); ax.axhline(0, color='#9aa5ad', lw=0.8); ax.set_ylim(-3, 3)
h, l = axs[0, 0].get_legend_handles_labels()
fig.legend(h, l, loc='lower center', ncol=3, fontsize=8.5, bbox_to_anchor=(0.5, 0.0))
for ax in axs[:, 0]: ax.set_ylabel('standard deviations')
fig.suptitle('Each driver on its own (bars) against survival (lines), 1994–2026', x=0.02, ha='left', fontweight='bold', fontsize=10, color=INK)
fig.tight_layout(rect=(0, 0, 1, 0.93))
save(fig, 'fig2_drivers.png')

# Fig 3: layered compound index with contributions (steelhead final model: copepods + temp; Chinook: catch + copepods)
def contrib(sp, tier):
    m = A['tiers'][sp][tier]; names = m['inputs']
    src = {'Southern (warm-water) copepods': col('Southern copepods May-Sep'), 'June juvenile Chinook catch': col('June yearling Chinook catch (JSOES)'),
           'Spring river temperature (Lower Granite)': col('LWG water temp Apr15-Jun15 (C)'), 'Winter PDO (Dec-Mar)': col('PDO prior Dec-Mar')}
    ys = sorted(y for y in range(1994, 2027) if all(y in src[n] for n in names))
    means = {n: np.mean([src[n][y] for y in ys if y <= 2023]) for n in names}
    return ys, {n: {y: m['coef'][n] * (src[n][y] - means[n]) for y in ys} for n in names}, m
COLORS = {'Southern (warm-water) copepods': C_FOOD, 'June juvenile Chinook catch': '#7fb89c', 'Spring river temperature (Lower Granite)': C_TEMP, 'Winter PDO (Dec-Mar)': C_PDO}
LAB = {'Southern (warm-water) copepods': 'ocean food (copepods)', 'June juvenile Chinook catch': 'June juvenile catch', 'Spring river temperature (Lower Granite)': 'river temperature', 'Winter PDO (Dec-Mar)': 'winter PDO'}
fig, axs = plt.subplots(2, 1, figsize=(7.4, 6.4), sharex=True)
for ax, sp, tier, d, cc in ((axs[0], 'Chinook', 'Tier 4 (winter)', CH, C_CH), (axs[1], 'Steelhead', 'Tier 4 (winter)', ST, C_ST)):
    ys, parts, m = contrib(sp, tier)
    pos = np.zeros(len(ys)); neg = np.zeros(len(ys))
    for n, p in parts.items():
        v = np.array([p[y] for y in ys]); vp = np.where(v > 0, v, 0); vn = np.where(v < 0, v, 0)
        ax.bar(ys, vp, bottom=pos, color=COLORS[n], width=0.75, label=LAB[n]); ax.bar(ys, vn, bottom=neg, color=COLORS[n], width=0.75)
        pos += vp; neg += vn
    tot = pos + neg
    ax.plot(ys, tot, color=INK, lw=1.2, ls='--', marker='.', label='combined (model)')
    mu = np.mean([math.log(d[y]) for y in ys if y in d])
    oy = [y for y in ys if y in d]; ax.plot(oy, [math.log(d[y]) - mu for y in oy], color=cc, lw=2, marker='o', ms=3.5, label='actual survival')
    ax.axhline(0, color='#9aa5ad', lw=0.8)
    ax.set_ylabel('log survival vs average'); ax.set_title(f'{sp}: drivers layered together ({" + ".join(LAB[n] for n in m["inputs"])})', loc='left')
    ax.legend(fontsize=7, ncol=4, loc='lower left')
    sec = ax.secondary_yaxis('right', functions=(lambda x: np.exp(x), lambda x: np.log(np.maximum(x, 1e-6))))
    sec.set_ylabel('× average survival', color=MUTED); sec.set_yticks([0.25, 0.5, 1, 2, 4])
fig.tight_layout()
save(fig, 'fig3_layered.png')

# Fig 4: compound map (ocean vs river), point size = survival
fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.6), sharey=True)
comp = {int(y): v for y, v in A['compound'].items()}
for ax, key, cc, lab in ((axs[0], 'chinook', C_CH, 'Chinook'), (axs[1], 'steelhead', C_ST, 'Steelhead')):
    med = np.median([v[key] for v in comp.values() if v[key]])
    for y, v in comp.items():
        if v[key] is None: continue
        rel = v[key] / med
        ax.scatter(v['ocean'], v['river'], s=40 * rel ** 1.2 + 6, color=cc if rel >= 1 else '#b9c2c9', edgecolor='white', lw=0.6, zorder=3)
        if y in (1994, 1997, 2001, 2005, 2008, 2015, 2017, 2021, 1999, 2011): ax.annotate(str(y), (v['ocean'], v['river']), xytext=((4, -10) if y in (1994, 2001) else (6, -9) if y == 2021 else (4, 3)), textcoords='offset points', fontsize=6.5, color=MUTED)
    for y in (2025, 2026):
        v = comp.get(y)
        if v: ax.scatter(v['ocean'], v['river'], marker='x', color=INK, s=30, zorder=4); ax.annotate(f'{y} smolts', (v['ocean'], v['river']), xytext=((-58, -3) if y == 2026 else (6, -4)), textcoords='offset points', fontsize=6.5, color=INK)
    ax.axhline(0, color='#9aa5ad', lw=0.8); ax.axvline(0, color='#9aa5ad', lw=0.8)
    ax.set_xlabel('Ocean conditions (z, right = good)'); ax.set_title(f'{lab}: dot size = survival vs median', loc='left', fontsize=9)
    ax.text(1.5, 1.9, 'both good', fontsize=7, color=MUTED, ha='center'); ax.text(-1.4, -2.3, 'compounding', fontsize=7, color=MUTED, ha='center')
    ax.text(-1.4, 1.9, 'offsetting', fontsize=7, color=MUTED, ha='center'); ax.text(1.5, -2.3, 'offsetting', fontsize=7, color=MUTED, ha='center')
    ax.set_xlim(-2.2, 2.4); ax.set_ylim(-2.6, 2.3)
axs[0].set_ylabel('River conditions (z, up = cool + high flow)')
fig.tight_layout(); save(fig, 'fig4_compound.png')

# Fig 5: forecast tiers, fitted vs actual and 2024-2026
fig, axs = plt.subplots(2, 1, figsize=(7.4, 5.8), sharex=True)
for ax, sp, d, cc in ((axs[0], 'Chinook', CH, C_CH), (axs[1], 'Steelhead', ST, C_ST)):
    m = A['tiers'][sp]['Tier 4 (winter)']; p = {int(y): v for y, v in m['pred'].items()}
    ys = sorted(p); ax.fill_between(ys, [p[y][1] for y in ys], [p[y][2] for y in ys], color=cc, alpha=0.12, label='model ±1 SD')
    ax.plot(ys, [p[y][0] for y in ys], color=cc, lw=1.4, ls='--', label=f'Tier 4 model (LOO skill {m["loo_r2"]})')
    oy = sorted(d); ax.plot(oy, [d[y] for y in oy], color=cc, lw=2, marker='o', ms=3.5, label='actual')
    # v2.0: diamonds = the forecast actually reported (best tier available for each smolt year; Table 13)
    CBj = json.load(open(os.path.join(H, 'combo.json')))
    for y in (2024, 2025, 2026):
        ax.scatter([y], [CBj[sp][str(y)]['natural']], marker='D', s=22, color=INK, zorder=5)
    ax.scatter([], [], marker='D', s=22, color=INK, label='2024–2026 forecast (best tier available)')
    ax.axvspan(2023.5, 2026.5, color='#f2efe6', zorder=0); ax.text(2025, ax.get_ylim()[1] if False else 0.12, 'still\nreturning', ha='center', fontsize=7, color=MUTED)
    ax.set_yscale('log'); ax.yaxis.set_major_formatter(pct); ax.set_yticks([0.1, 0.2, 0.5, 1, 2, 4]); ax.set_ylim(0.08, 6)
    ax.set_title(f'{sp}: forecast model vs actual survival', loc='left'); ax.legend(fontsize=7, loc='upper left', ncol=2)
axs[1].set_xlim(1995.5, 2026.5)
fig.tight_layout(); save(fig, 'fig5_forecast.png')

# Fig 6: transport benefit (CSS TIR) vs spring flow
fig, ax = plt.subplots(figsize=(7.2, 3.4))
fl = col('LWG flow Apr15-Jun15 (kcfs)')
for sp, cc in (('Chinook', C_CH), ('Steelhead', C_ST)):
    t = {int(y): v for y, v in mg['tir'][sp].items()}
    ys = [y for y in t if y in fl]
    ax.scatter([fl[y] for y in ys], [t[y] for y in ys], color=cc, s=26, label=f'Wild {sp.lower() if sp == "Steelhead" else sp}', edgecolor='white', lw=0.5, zorder=3)
    for y in ys:
        if y in (2001, 2015, 2004, 1997): ax.annotate(str(y), (fl[y], t[y]), xytext=(4, 2), textcoords='offset points', fontsize=6.5, color=MUTED)
ax.axhline(1, color=INK, lw=1); ax.text(168, 1.08, 'barged = in-river', fontsize=7, color=INK, ha='right')
ax.axvspan(0, 75, color='#d1603d', alpha=0.06); ax.text(52, 0.3, 'low flow\n(<75 kcfs)', fontsize=7, color='#d1603d')
ax.set_yscale('log'); ax.set_yticks([0.2, 0.5, 1, 2, 5, 10, 30]); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}×'))
ax.set_xlabel('Lower Granite spring flow, Apr 15–Jun 15 (kcfs)'); ax.set_ylabel('Barged ÷ in-river survival (TIR)')
ax.set_title('Barging pays off in low-flow springs (CSS transport ratio, 1994–2023)', loc='left'); ax.legend(fontsize=8, loc='upper right')
ax.set_xlim(45, 175)
save(fig, 'fig6_transport.png')
print('charts ok', os.listdir(OUT))
