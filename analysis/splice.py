"""Snake wild SAR, smolt years 1994-2023: CSS (FPC, Table B.1 / B.35 of the 2021 report) through 2018,
then DART's ESU SAR scaled to CSS using the 2006-2018 overlap (both use Group T tags from 2006)."""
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
    s = dict(c)
    for y in range(2019, 2024):
        if y in d: s[y] = round(d[y] * k, 3)
    out[nm] = {'scale': round(k, 3), 'overlap': f'{ov[0]}-{ov[-1]}', 'series': s}
    print(nm, 'DART->CSS scale', round(k, 3), sorted(s.items())[-6:])
json.dump(out, open('snake_sar.json', 'w'), indent=1)
