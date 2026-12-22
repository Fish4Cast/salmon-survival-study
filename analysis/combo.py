import json, numpy as np
A = json.load(open('report_analysis.json')); M = json.load(open('mgmt_model.json'))
out = {}
for sp in ('Chinook', 'Steelhead'):
    out[sp] = {}
    for y in range(1994, 2027):
        r = M[sp]['years'].get(str(y))
        if not r: continue
        # best natural forecast available: Tier 4, else Tier 3 (Chinook; Chinook skips Tier 2, which adds no out-of-sample skill) / Tier 2 (steelhead), else Tier 1
        tiers = A['tiers'][sp]; order = ['Tier 4 (winter)', 'Tier 3 (July)', 'Tier 1 (April)'] if sp == 'Chinook' else ['Tier 4 (winter)', 'Tier 2 (mid-June)', 'Tier 1 (April)']
        nat = None
        for t in order:
            p = tiers[t]['pred'].get(str(y))
            if p: nat, tier = p, t; break
        if not nat: continue
        out[sp][y] = {'tier': tier, 'natural': nat[0], 'nat_lo': nat[1], 'nat_hi': nat[2], 'best': round(nat[0] * r['mult_best'], 3), 'poor': round(nat[0] * r['mult_poor'], 3),
                      'flex60': round(nat[0] * r['mult_flex60'], 3), 'mode': r['best_mode'], 'mult_best': r['mult_best'], 'mult_poor': r['mult_poor'], 'mult_flex60': r['mult_flex60']}
    mb = [v['mult_best'] for y, v in out[sp].items()]; mp = [v['mult_poor'] for y, v in out[sp].items()]; sp_ = [v['mult_best'] / v['mult_poor'] for v in out[sp].values()]
    print(sp, 'best x median %.2f (%.2f-%.2f)' % (np.median(mb), min(mb), max(mb)), 'poor x median %.2f (%.2f-%.2f)' % (np.median(mp), min(mp), max(mp)), 'best/poor median %.2f max %.2f' % (np.median(sp_), max(sp_)))
    for y in (2024, 2025, 2026): print('  ', y, out[sp][y])
json.dump(out, open('combo.json', 'w'), indent=1)
