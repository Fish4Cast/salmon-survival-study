import json, csv, os, math, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
exec(open('report_charts.py').read().split('# Fig 1')[0])  # shared style, data, helpers
mg = json.load(open('mgmt.json'))
def load(f):
    d = {}
    for r in csv.DictReader(open(os.path.join(H, 'sar', f))):
        try:
            y, s, n, a = int(r['year']), float(r['meanSAR']), int(r['juvCount']), int(r['adultCount'])
            if n >= 300 and a >= 3 and s > 0 and y <= 2023: d[y] = s
        except (ValueError, KeyError, TypeError): pass
    return d
spill_l = col('LWG spill % Apr15-Jun15'); spill_b = col('BON spill % Apr15-Jun15'); fl = col('LWG flow Apr15-Jun15 (kcfs)')

# M1: transport ratio by year with operating eras and flow
fig, ax = plt.subplots(figsize=(7.2, 3.5))
for sp, cc in (('Chinook', C_CH), ('Steelhead', C_ST)):
    tr = {int(y): v for y, v in mg['tir'][sp].items()}; ys = sorted(tr)
    ax.plot(ys, [tr[y] for y in ys], color=cc, lw=1.8, marker='o', ms=3.5, label=f'Wild {sp if sp=="Chinook" else "steelhead"}')
ax.axhline(1, color=INK, lw=1)
for a, b, lab in ((1993.5, 2005.5, 'full-season barging'), (2005.5, 2019.5, 'court-ordered spill, later barging start')):
    ax.axvspan(a, b, color='#eef2f4' if a < 2000 else '#f7f3ea', zorder=0); ax.text((a + b) / 2, 45, lab, ha='center', fontsize=7, color=MUTED)
for y in range(1994, 2020):
    if fl.get(y, 999) < 75: ax.annotate('low\nflow', (y, 0.13), ha='center', fontsize=6, color='#d1603d')
ax.set_yscale('log'); ax.set_ylim(0.1, 80); ax.set_yticks([0.2, 0.5, 1, 2, 5, 10, 30]); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}×'))
ax.set_ylabel('Barged ÷ in-river survival'); ax.set_xlim(1993.5, 2019.5)
ax.set_title('Transport ratio by year (CSS), with operating eras and low-flow springs', loc='left'); ax.legend(fontsize=8, loc='upper right', bbox_to_anchor=(1, 0.88))
save(fig, 'fig_m1_transport_years.png')

# M2: in-river vs barged SAR, plus spill % in its own panel (DART, wild)
from matplotlib.ticker import MaxNLocator
fig, axs = plt.subplots(3, 1, figsize=(7.2, 6.6), sharex=True, gridspec_kw={'height_ratios': [3, 3, 1.6]})
for ax, sp, e, cc in ((axs[0], 'Chinook', 'SR_Ch1', C_CH), (axs[1], 'Steelhead', 'SR_Sthd', C_ST)):
    I = load(f'{e}_LWG-I_W.csv'); T = load(f'{e}_LWG-T_W.csv')
    yi = sorted(I); yt = sorted(T)
    ax.plot(yi, [I[y] for y in yi], color=cc, lw=2, marker='o', ms=3.5, label='left in river')
    ax.plot(yt, [T[y] for y in yt], color=cc, lw=1.4, ls='--', marker='s', ms=3, label='barged')
    ax.axvspan(2019.5, 2023.5, color='#f2efe6', zorder=0)
    ax.set_ylabel('SAR %'); ax.set_ylim(0, 4.6); ax.yaxis.set_major_formatter(pct)
    ax.set_title(f'Wild {sp if sp == "Chinook" else "steelhead"}: survival by route (Lower Granite to Lower Granite)', loc='left'); ax.legend(fontsize=7, ncol=2, loc='upper left')
ys = [y for y in range(2002, 2024) if y in spill_l]
axs[2].bar(ys, [spill_l[y] for y in ys], color='#9fb3c2', width=0.75)
axs[2].axvspan(2019.5, 2023.5, color='#f2efe6', zorder=0); axs[2].text(2021.5, 70, 'flex spill', ha='center', fontsize=7, color=MUTED)
axs[2].set_ylabel('spill %'); axs[2].set_title('Lower Granite spill, Apr 15–Jun 15', loc='left', fontsize=9); axs[2].set_ylim(0, 82)
axs[2].xaxis.set_major_locator(MaxNLocator(integer=True)); axs[2].set_xlim(2001.5, 2023.5)
fig.tight_layout(); save(fig, 'fig_m2_routes_spill.png')

# M3: hatchery vs wild
fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.2), sharey=True)
for ax, sp, e, cc in ((axs[0], 'Snake spring/summer Chinook', 'SR_Ch1', C_CH), (axs[1], 'Snake steelhead', 'SR_Sthd', C_ST)):
    W = load(f'{e}_BON_W.csv'); Hh = load(f'{e}_BON_H.csv')
    for d, ls, lab in ((W, '-', 'wild'), (Hh, '--', 'hatchery')):
        ys = sorted(d); ax.plot(ys, [d[y] for y in ys], color=cc, ls=ls, lw=1.8 if ls == '-' else 1.4, label=lab)
    r = mg['hatchery'][sp]['r_log']
    ax.set_title(f'{sp} (r = {r:.2f})', loc='left', fontsize=9); ax.set_yscale('log'); ax.set_yticks([0.2, 0.5, 1, 2, 5]); ax.yaxis.set_major_formatter(pct); ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, _: '')); ax.legend(fontsize=7)
axs[0].set_ylabel('SAR, Bonneville to Bonneville')
fig.suptitle('Hatchery and wild survival move together (DART, 2002–2023)', x=0.02, ha='left', fontweight='bold', fontsize=10, color=INK)
fig.tight_layout(rect=(0, 0, 1, 0.94)); save(fig, 'fig_m3_hatchery.png')
print('ok')

# M5: natural forecast vs managed range
CB = json.load(open(os.path.join(H, 'combo.json')))
fig, axs = plt.subplots(2, 1, figsize=(7.4, 6.2), sharex=True)
for ax, sp, d, cc in ((axs[0], 'Chinook', CH, C_CH), (axs[1], 'Steelhead', ST, C_ST)):
    c = {int(y): v for y, v in CB[sp].items() if int(y) >= 1998}; ys = sorted(c)
    ax.fill_between(ys, [c[y]['poor'] for y in ys], [c[y]['best'] for y in ys], color='#3a8f6e', alpha=0.16, label='management range: poor → best operations')
    ax.plot(ys, [c[y]['best'] for y in ys], color='#3a8f6e', lw=1.6, label='Model B: best management')
    ax.plot(ys, [c[y]['natural'] for y in ys], color=cc, lw=1.6, ls='--', label='Model A: natural conditions, average operations')
    ax.plot(ys, [c[y]['poor'] for y in ys], color='#9aa5ad', lw=1, ls=':', label='poor operations')
    oy = [y for y in sorted(d) if y >= 1998]; ax.plot(oy, [d[y] for y in oy], color=cc, lw=0, marker='o', ms=3.5, label='actual')
    ax.axvspan(2023.5, 2026.5, color='#f2efe6', zorder=0)
    ax.set_yscale('log'); ax.set_yticks([0.1, 0.2, 0.5, 1, 2, 4]); ax.yaxis.set_major_formatter(pct); ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, _: ''))
    ax.set_ylim(0.08, 6.5); ax.set_title(f'{sp}: forecast survival, natural vs managed', loc='left')
axs[1].set_xlim(1997.5, 2026.5)
h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc='lower center', ncol=3, fontsize=7.5, bbox_to_anchor=(0.5, -0.005))
fig.tight_layout(rect=(0, 0.06, 1, 1)); save(fig, 'fig_m5_two_models.png')

# M6: Chinook decision map (which operating mode wins), flow vs temperature
MM = json.load(open(os.path.join(H, 'mgmt_model.json')))
fig, ax = plt.subplots(figsize=(7.2, 3.8))
for y, r in MM['Chinook']['years'].items():
    y = int(y); b = r['best_mode'].startswith('barge')
    ax.scatter(r['flow'], r['temp'], s=30 + 400 * (r['mult_best'] - 1), color=C_TEMP if b else C_CH, edgecolor='white', lw=0.6, zorder=3)
    if y in (1994, 1997, 2001, 2005, 2008, 2011, 2015, 2017, 2021, 2024, 2025, 2026): ax.annotate(str(y), (r['flow'], r['temp']), xytext=(5, 3), textcoords='offset points', fontsize=6.5, color=MUTED)
ax.scatter([], [], color=C_TEMP, s=40, label='barging wins'); ax.scatter([], [], color=C_CH, s=40, label='spill / in-river wins')
ax.axvline(105, color=MUTED, lw=0.8, ls=':'); ax.axhline(12, color=MUTED, lw=0.8, ls=':'); ax.text(106, 13.75, 'about 105 kcfs', fontsize=7, color=MUTED)
ax.set_xlabel('Lower Granite spring flow (kcfs)'); ax.set_ylabel('Spring water temperature (°C)')
ax.set_title('Chinook: best operating mode by spring conditions (dot size = gain over average operations)', loc='left', fontsize=9)
ax.legend(fontsize=8, loc='upper right')
save(fig, 'fig_m6_decision_map.png')
print('m5 m6 ok')
