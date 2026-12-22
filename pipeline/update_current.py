"""Daily data refresh for the Snake River survival forecast app.

Pulls each model input from its public source, records when it posted, and writes
site/data/current.json. Inputs that are not yet complete are marked "partial" or
"projected" with an uncertainty; inputs not yet posted are "pending".

Sources (all public, no keys):
  PDO ............ NOAA NCEI ERSST v5 PDO index (monthly)
  Lower Granite .. Columbia Basin Research DART, river environment daily (flow, spill, temperature)
  Flow forecast .. NOAA Northwest River Forecast Center, ESP water-supply forecast, Lower Granite (LGDW1)
  Copepods ....... NOAA CCIEA ERDDAP cciea_EI_COP (NH05 southern biomass anomaly)
  June catch ..... NOAA CCIEA ERDDAP cciea_EI_FBN (JSOES yearling Chinook)

Run:  python3 -I pipeline/update_current.py
"""
import csv, datetime as dt, io, json, os, statistics as st, subprocess, sys, time, urllib.request

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = json.load(open(os.path.join(R, 'site', 'data', 'model.json')))
UA = 'Fish4Cast salmon survival study (https://salmon.rifflecompass.com; hello@fish4cast.net)'
ERR = []


def get(url, tries=3):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:  # network hiccup: wait and retry
            last = e; time.sleep(5 * (k + 1))
    ERR.append(f'{url}: {last}')
    return None


today = dt.datetime.now(dt.timezone.utc).date()
target = today.year + 1 if today.month >= 10 else today.year   # the coming (or current) spring migration
years = list(range(target - 2, target + 1))
inp = {y: {} for y in years}


def put(y, key, value, status, source, as_of, sd=None, note=None):
    inp[y][key] = {'value': None if value is None else round(value, 4), 'sd': None if sd is None else round(sd, 4), 'status': status,
                   'source': source, 'as_of': as_of, 'note': note}


# ---------------- PDO (winter mean Dec of prior year through Mar)
txt = get('https://www.ncei.noaa.gov/pub/data/cmb/ersst/v5/index/ersst.v5.pdo.dat')
pdo = {}
if txt:
    for ln in txt.splitlines():
        p = ln.split()
        if len(p) >= 2 and p[0].isdigit():
            for m, v in enumerate(p[1:13]):
                try:
                    v = float(v)
                    if abs(v) < 90: pdo[(int(p[0]), m + 1)] = v
                except ValueError:
                    pass
for y in years:
    months = [(y - 1, 12), (y, 1), (y, 2), (y, 3)]
    have = [pdo[k] for k in months if k in pdo]
    src = 'NOAA NCEI ERSST v5 PDO'
    if len(have) == 4:
        put(y, 'pdo_winter', sum(have) / 4, 'final', src, f'{y}-03', note='Dec–Mar mean')
    elif have:
        put(y, 'pdo_winter', sum(have) / len(have), 'partial', src, '-'.join(map(str, max(k for k in months if k in pdo))),
            sd=0.35 * (4 - len(have)) / 3 + 0.15, note=f'{len(have)} of 4 months posted')
    else:
        put(y, 'pdo_winter', None, 'pending', src, None, note='first month (December) not yet posted')

# ---------------- DART Lower Granite daily
lwg = {}
for y in years:
    if dt.date(y, 4, 15) > today: continue
    t = get(f'https://www.cbr.washington.edu/dart/cs/php/rpt/river_daily.php?sc=1&outputFormat=csv&year={y}&proj=LWG&span=no'
            f'&startdate=4/15&enddate=6/15&keys=outflow&keys=spill&keys=tempc')
    rows = []
    if t:
        for r in csv.DictReader(io.StringIO(t)):
            d = (r.get('Date') or '')
            if len(d) != 10: continue
            f = lambda k: (float(r[k]) if r.get(k) not in (None, '') else None)
            try:
                rows.append({'date': d, 'flow': f('Outflow (kcfs)'), 'spill_pct': f('Spill Percent (%)'), 'temp': f('Temperature (C)')})
            except ValueError:
                pass
    lwg[y] = rows
    time.sleep(1)


def mean(xs):
    xs = [x for x in xs if x is not None]
    return (sum(xs) / len(xs), len(xs)) if xs else (None, 0)


# ---------------- NWRFC water-supply forecast (Apr-Sep volume, kaf) -> projected Apr15-Jun15 mean flow
def nwrfc(wy):
    t = get(f'https://www.nwrfc.noaa.gov/water_supply/ws_text.cgi?id=LGDW1&wy={wy}&per=APR-SEP&type=ESP10&prob=5')
    if not t: return None
    L = [l.split(',') for l in t.replace('<br>', '\n').splitlines() if l.startswith('LGDW1,')]
    L = [l for l in L if len(l) >= 12]
    if not L: return None
    l = max(L, key=lambda l: l[1]); v = [float(x) for x in l[5:12]]
    return {'issued': l[1], 'min': v[0], 'p90': v[1], 'p75': v[2], 'p50': v[3], 'p25': v[4], 'p10': v[5], 'max': v[6]}


fcast = {}
for y in years:
    if dt.date(y, 6, 15) < today: continue
    fcast[y] = nwrfc(y); time.sleep(1)

CAL = MODEL['flow_calibration']
def calib_for(issued):
    d = dt.date.fromisoformat(issued)
    md = '01-01' if d.month >= 10 else d.strftime('%m-%d')
    keys = sorted(k for k in CAL if k <= md) or ['01-01']
    return keys[-1], CAL[keys[-1]]

OFF = MODEL['temp_offsets']
for y in years:
    rows = lwg.get(y, [])
    done = dt.date(y, 6, 15) < today
    fm, fn = mean(r['flow'] for r in rows); tm, tn = mean(r['temp'] for r in rows); sm, sn = mean(r['spill_pct'] for r in rows)
    last = max((r['date'] for r in rows), default=None)
    dsrc = 'DART river environment, Lower Granite (daily)'
    # flow
    if done and fn >= 50:
        put(y, 'lwg_flow', fm, 'final', dsrc, last, note='Apr 15–Jun 15 mean, observed')
    elif fcast.get(y):
        f = fcast[y]; k, c = calib_for(f['issued'])
        put(y, 'lwg_flow', c['slope'] * f['p50'] + c['int'], 'projected', 'NOAA NWRFC water-supply forecast (ESP), Lower Granite', f['issued'], sd=c['sd'],
            note=f"from the Apr–Sep forecast {f['p50']:,.0f} kaf (50%), calibrated on {c['n']} years of forecasts issued by {k} (±{c['sd']:.0f} kcfs)")
    else:
        put(y, 'lwg_flow', None, 'pending', 'NOAA NWRFC water-supply forecast', None)
    # temperature
    if done and tn >= 50:
        put(y, 'lwg_temp', tm, 'final', dsrc, last, note='Apr 15–Jun 15 mean, observed')
    elif tn >= 5 and last:
        md = last[5:]; keys = sorted(k for k in OFF if k <= md)
        if keys:
            o = OFF[keys[-1]]
            put(y, 'lwg_temp', tm + o[0], 'projected', dsrc, last, sd=o[1],
                note=f'Apr 15–{md} mean {tm:.2f}°C plus the average rise to the full window (+{o[0]:.2f} ±{o[1]:.2f}°C)')
        else:
            put(y, 'lwg_temp', None, 'pending', dsrc, last, note='fewer than 7 days observed')
    else:
        c = MODEL['temp_climatology']
        put(y, 'lwg_temp', c['median'], 'climatology', 'Median of 1994–2026 (no observations yet)', None, sd=c['sd'],
            note='placeholder until April 15; enter a forecast to override')
    # spill (operations, informational)
    put(y, 'lwg_spill', sm, 'final' if done else ('partial' if sn else 'pending'), dsrc, last, note='observed spill, Apr 15–Jun 15' if sm is not None else None)
    inp[y]['_daily'] = rows

# ---------------- CCIEA copepods and June catch
t = get('https://oceanview.pfeg.noaa.gov/erddap/tabledap/cciea_EI_COP.csv?time,biomass_anomaly,cohort'
        f'&time%3E={years[0]}-01-01&cohort=%22NH05%20SouthernBiomassAnomaly%22')
cop = {}
if t:
    for r in list(csv.DictReader(io.StringIO(t)))[1:]:
        try: cop.setdefault((int(r['time'][:4]), int(r['time'][5:7])), []).append(float(r['biomass_anomaly']))
        except ValueError: pass
for y in years:
    have = {m: sum(cop[(y, m)]) / len(cop[(y, m)]) for m in range(5, 10) if (y, m) in cop}
    src = 'NOAA CCIEA, Newport NH05 southern copepod biomass anomaly'
    if len(have) >= 4:
        put(y, 'copepods_south', sum(have.values()) / len(have), 'final', src, f'{y}-{max(have):02d}', note=f'May–Sep mean ({len(have)} months)')
    elif have:
        put(y, 'copepods_south', sum(have.values()) / len(have), 'partial', src, f'{y}-{max(have):02d}', note=f'{len(have)} of 5 months; Tier 4 waits for the full season')
    else:
        put(y, 'copepods_south', None, 'pending', src, None, note='posts after the May–September season')
t = get('https://oceanview.pfeg.noaa.gov/erddap/tabledap/cciea_EI_FBN.csv?time,mean_density,species_group'
        f'&time%3E={years[0]}-01-01&species_group=%22Yearling%20Chinook%22')
jso = {}
if t:
    for r in list(csv.DictReader(io.StringIO(t)))[1:]:
        try: jso[int(r['time'][:4])] = float(r['mean_density'])
        except ValueError: pass
for y in years:
    src = 'NOAA CCIEA, June juvenile salmon survey (JSOES), yearling Chinook'
    if y in jso: put(y, 'jsoes', jso[y], 'final', src, f'{y}', note='log10(fish per km + 1)')
    else: put(y, 'jsoes', None, 'pending', src, None, note='survey in June; posts later in the year')

out = {'generated_utc': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M'), 'target_year': target, 'years': {str(y): inp[y] for y in years},
       'water_supply_forecast': {str(y): v for y, v in fcast.items() if v}, 'errors': ERR}
json.dump(out, open(os.path.join(R, 'site', 'data', 'current.json'), 'w'), indent=1)
print('wrote current.json for', years, 'errors:', len(ERR))
for y in years:
    print(y, {k: (v['value'], v['status']) for k, v in inp[y].items() if not k.startswith('_')})
