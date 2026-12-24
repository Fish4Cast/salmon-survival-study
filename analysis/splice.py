"""Snake wild SAR (Lower Granite smolt to Lower Granite adult), smolt years 1994-2023.

v2.0: one source for every complete year - the CSS 2026 Draft Annual Report (Fish Passage Center,
August 2026), extracted by css2026_extract.py into css_sar.json:
  wild spring/summer Chinook 1994-2023, Table B.1, LGR-to-GRA WITHOUT jacks (CSS standard statistic)
  wild steelhead 1997-2023, Table B.37, LGR-to-GRA
Chinook 2024 is marked incomplete by CSS and is not used.
"""
import json
css = json.load(open('css_sar.json'))
out = {}
for nm in ('Spring/summer Chinook', 'Steelhead'):
    s = dict(sorted({int(k): v for k, v in css[nm].items()}.items()))
    out[nm] = {'source': 'CSS 2026 draft annual report, Table B.1 (Chinook, no jacks) / Table B.37 (steelhead), all complete years',
               'series': s}
    print(nm, min(s), '-', max(s), len(s), 'years')
json.dump(out, open('snake_sar.json', 'w'), indent=1)
