"""Wild Snake River SAR for smolt years 1998-2005 from DART PIT observation detail.

Smolts: unique wild tags detected as juveniles at Lower Granite (bypass GRJ / spillway GRS) in year Y.
Adults: those tags detected at the Lower Granite adult ladder (GRA) in years Y+1..Y+4.
DART's own ESU SAR starts in 2002, so 2002-2005 overlap is used to check and scale this method.
"""
import csv, os, json
from collections import defaultdict

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pit98')


def tags(fn, keep):
    out = {}
    p = os.path.join(D, fn)
    if not os.path.exists(p):
        return None
    for r in csv.DictReader(open(p, encoding='utf-8', errors='ignore')):
        t = (r.get('Tag ID') or '').strip(); s = (r.get('SpRRT') or '').strip()
        if t and keep(s):
            out.setdefault(t, r)
    return out


SP = {'Spring/summer Chinook': (1, lambda s: s[:2] in ('11', '12') and s.endswith('W')),
      'Steelhead': (3, lambda s: s[:1] == '3' and s.endswith('W'))}
res = {}
for name, (sp, keep) in SP.items():
    ad = {}
    for y in range(1999, 2010):
        t = tags(f'A-{sp}-{y}.csv', keep)
        if t is None: continue
        for k in t:
            ad.setdefault(k, y)
    res[name] = {}
    for y in range(1998, 2006):
        j = tags(f'J-{sp}-{y}.csv', keep)
        if not j: continue
        n = len(j)
        back = [k for k in j if k in ad and y < ad[k] <= y + 4]
        trans = sum(1 for k in j if (j[k].get('Obs Site') or '').strip() == 'GRJ')
        res[name][y] = {'smolts': n, 'adults': len(back), 'sar': round(100 * len(back) / n, 3) if n else None}
json.dump(res, open(os.path.join(os.path.dirname(D), 'sar98.json'), 'w'), indent=1)

# compare with DART ESU SAR (all routes, wild)
dart = {}
for name, f in (('Spring/summer Chinook', 'SR_Ch1_LWG_W.csv'), ('Steelhead', 'SR_Sthd_LWG_W.csv')):
    dart[name] = {}
    for r in csv.DictReader(open(os.path.join(os.path.dirname(D), 'sar', f))):
        try: dart[name][int(r['year'])] = float(r['meanSAR'])
        except (ValueError, TypeError, KeyError): pass
for name in res:
    print('##', name)
    for y, v in sorted(res[name].items()):
        print(f"  {y}: smolts {v['smolts']:6d}  adults {v['adults']:4d}  SAR {v['sar']}%  DART {dart[name].get(y, '-')}")
