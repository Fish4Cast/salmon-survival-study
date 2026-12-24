"""Snake wild SAR (Lower Granite smolt to Lower Granite adult), smolt years 1994-2023.

v2.0: one source for every complete year - the CSS 2026 Draft Annual Report (Fish Passage Center,
August 2026), extracted by css2026_extract.py into css_sar.json:
  wild spring/summer Chinook 1994-2023, Table B.1, LGR-to-GRA WITHOUT jacks (CSS standard statistic)
  wild steelhead 1997-2023, Table B.37, LGR-to-GRA
Chinook 2024 is marked incomplete by CSS and is not used. v1's DART ESU SARs scaled to CSS for
2019-2023 are kept in snake_sar.json for comparison only.
"""
import json, csv, math
css = json.load(open('css_sar.json'))
out = {}
for nm, f in (('Spring/summer Chinook', 'sar/SR_Ch1_LWG_W.csv'), ('Steelhead', 'sar/SR_Sthd_LWG_W.csv')):
    d = {}
    for r in csv.DictReader(open(f)):
        try: d[int(r['year'])] = float(r['meanSAR'])
        except (ValueError, TypeError, KeyError): pass
    c = {int(k): v for k, v in css[nm].items()}
    ov = [y for y in range(2006, 2019) if y in c and y in d]
    k = math.exp(sum(math.log(c[y] / d[y]) for y in ov) / len(ov))
    s = dict(sorted(c.items()))
    v1 = {y: round(d[y] * k, 3) for y in range(2019, 2024) if y in d}
    out[nm] = {'source': 'CSS 2026 draft annual report, Table B.1 (Chinook, no jacks) / Table B.37 (steelhead), all complete years',
               'series': s, 'v1_dart_scaled_2019_2023': v1, 'v1_scale': round(k, 3)}
    print(nm, min(s), '-', max(s), {y: (v1.get(y), s[y]) for y in range(2019, 2024)})
json.dump(out, open('snake_sar.json', 'w'), indent=1)
