"""Route / timing / return table, v2.

Inputs
  ptagis/TD_*.csv   Tagging Detail: every wild spring/summer Chinook and steelhead tagged
                    in the 23 Snake HUCs above Lower Granite, PTAGIS 'Migration Year' 2018-2023
  ptagis/IS_*.csv   Interrogation Summary for the same fish (one row per tag x site)
  fpc/transport_*.csv  DART 'Transportation Daily Totals' (data courtesy of Fish Passage Center)

Collector event classification (modelled on the DART PIT Tag Transportation Filter, simplified):
  * last antenna group says barge/truck load                        -> T
  * last antenna group is a sample tank / sample room              -> S
  * last antenna group is a raceway monitor (pre-2021 codes etc.)  -> T if that day falls inside
        the FPC transport window for that dam/species/year and FPC 'Bypassed' was <= 93% of
        'Collected' that day; otherwise B
  * anything else (diversion / bypass river exit, SbyC, full-flow bypass ...) -> B
  * a T or S fish detected again later as a juvenile at a downstream DAM -> B (DART 'D');
    estuary trawl detections (TWX, PD7, PD8) are ignored here because barged fish are released there
Fish-level route (CSS-style grouping):
  T  = transported at any Snake collector
  C1 = detected at >= 1 Snake collector, never transported (S fish excluded)
  NC = never detected at a Snake collector (includes fish that died before LGR; NOT a C0
       estimate - C0 needs a mark-recapture population estimate, not done here)
Migration year = year of first mainstem juvenile detection; for fish never detected in the
mainstem, the PTAGIS expected migration year is kept and flagged (my_src='label').
Adult = detection at a Bonneville (BO1-BO4) or Lower Granite (GRA) adult ladder in a later
year. Chinook SARs exclude jacks (adult year - migration year >= 2).
"""
import glob, os, sys
import numpy as np, pandas as pd

JUV = ['GRJ', 'GOJ', 'LMJ', 'ICH', 'MCJ', 'JDJ', 'B2J', 'BCC', 'TWX', 'GRX', 'LMX', 'GRS', 'PD7', 'PD8']
# downstream order (rkm, approx.) for 'later downstream' test - only order matters
ORDER = {'GRS': 1, 'GRJ': 1, 'GRX': 1, 'GOJ': 2, 'LMJ': 3, 'LMX': 3, 'ICH': 4, 'MCJ': 5, 'JDJ': 6,
         'B2J': 7, 'BCC': 7, 'TWX': 8, 'PD7': 9, 'PD8': 9}
COLL = {'GRJ': 'LWG', 'GOJ': 'LGS', 'LMJ': 'LMN'}
ADULT = {'BO1', 'BO2', 'BO3', 'BO4', 'GRA'}
SPC = {'Chinook': 'Yearling Chinook', 'Steelhead': 'Steelhead'}


def load_fpc(folder='fpc'):
    fs = [f for f in glob.glob(f'{folder}/transport_*.csv') if os.path.getsize(f) > 0]
    d = pd.concat([pd.read_csv(f) for f in fs])
    d = d[d.Project.isin(['LWG', 'LGS', 'LMN'])]
    d['Date'] = pd.to_datetime(d.Date).dt.normalize()
    d['T'] = d.Barged.fillna(0) + d.Trucked.fillna(0)
    d['byp_pct'] = d.Bypassed / d.Collected.replace(0, np.nan)
    d['y'] = d.Date.dt.year
    d = d.drop_duplicates(['Project', 'Species', 'Date'])
    win = d[d['T'] > 0].groupby(['Project', 'Species', 'y']).Date.agg(['min', 'max'])
    return d.set_index(['Project', 'Species', 'Date']), win


def classify(ev, fpc, win):
    ag = ev['Last Antenna Group Name'].fillna('').str.upper()
    cls = pd.Series('B', index=ev.index)
    cls[ag.str.contains('BARGE|TRUCK')] = 'T'
    cls[ag.str.contains('SAMPLE')] = 'S'
    rw = ag.str.contains('RACEWAY|RCWY') & ~ag.str.contains('BARGE')
    if rw.any():
        e = ev[rw]
        day = e.t.dt.normalize()
        key = list(zip(e.proj, e.fpc_sp, day))
        byp = fpc.reindex(key).byp_pct.values
        w = win.reindex(list(zip(e.proj, e.fpc_sp, day.dt.year)))
        inwin = (day.values >= w['min'].values) & (day.values <= w['max'].values)
        cls[e.index[inwin & ~(byp > 0.93)]] = 'T'
    return cls


def build(td_path, is_paths):
    td = pd.read_csv(td_path, dtype=str)
    tags = td.groupby('Tag Code').agg(species=('Species Name', 'first'),
                                      label_my=('Migration Year YYYY', 'first'),
                                      rel_site=('Release Site Name', 'first'),
                                      rel_date=('Release Date MMDDYYYY', 'first'),
                                      length=('Length mm', 'first'))
    tags['label_my'] = tags.label_my.astype(int)
    d = pd.concat([pd.read_csv(p, dtype=str) for p in is_paths]).drop_duplicates().reset_index(drop=True)
    d = d[d['Tag Code'].isin(tags.index)].copy()
    d['site'] = d['Site Name'].str.split(' - ').str[0]
    d['t'] = pd.to_datetime(d['First Time Value'], format='%m/%d/%Y %I:%M:%S %p')
    d['species'] = d['Tag Code'].map(tags.species)

    # a detection at a juvenile site counts as juvenile only within 400 days of release
    # (ICH 'Combined' also logs adult-ladder detections years later)
    rel = pd.to_datetime(d['Tag Code'].map(tags.rel_date), format='%m/%d/%Y')
    d['juv_ok'] = (d.t - rel).dt.days.between(-1, 400)
    juv = d[d.site.isin(JUV) & d.juv_ok].sort_values('t')
    fj = juv.groupby('Tag Code').t.first()
    tags['mig_year'] = fj.dt.year
    tags['my_src'] = np.where(tags.mig_year.notna(), 'detected', 'label')
    tags['mig_year'] = tags.mig_year.fillna(tags.label_my).astype(int)

    fpc, win = load_fpc()
    ev = d[d.site.isin(COLL) & d.juv_ok].copy()
    ev['proj'] = ev.site.map(COLL)
    ev['fpc_sp'] = ev.species.map(SPC)
    ev['cls'] = classify(ev, fpc, win)
    # downstream override
    # only dam detections count (barged fish are released below Bonneville and can show up
    # in the estuary trawl TWX / PD7 / PD8 - those must not undo a transport call)
    dams = juv[~juv.site.isin(['TWX', 'PD7', 'PD8'])]
    last_juv = dams.assign(o=dams.site.map(ORDER)).groupby('Tag Code').apply(
        lambda g: list(zip(g.t, g.o)), include_groups=False)
    def later_down(row):
        o = ORDER[row.site]
        return any(row.t < t <= row.t + pd.Timedelta(days=60) and oo > o
                   for t, oo in last_juv.get(row['Tag Code'], []))
    ts = ev.cls.isin(['T', 'S'])
    ev.loc[ts, 'down'] = ev[ts].apply(later_down, axis=1)
    ev.loc[ts & ev.down.fillna(False).astype(bool), 'cls'] = 'B'

    g = ev.sort_values('t').groupby('Tag Code')
    anyT = g.cls.apply(lambda s: (s == 'T').any())
    anyS = g.cls.apply(lambda s: (s == 'S').any())
    tags['route'] = 'NC'
    tags.loc[anyT.index, 'route'] = 'C1'
    tags.loc[anyS[anyS].index, 'route'] = 'S'
    tags.loc[anyT[anyT].index, 'route'] = 'T'
    tags['first_coll'] = g.site.first()
    tags['coll_date'] = g.t.first()
    tags['T_site'] = ev[ev.cls == 'T'].sort_values('t').groupby('Tag Code').site.first()
    grj = d[d.site == 'GRJ'].groupby('Tag Code').t.min()
    tags['lgr_date'] = grj
    pdate = tags.lgr_date.fillna(tags.coll_date)
    tags['pass_week'] = pdate.dt.isocalendar().week
    tags['pass_doy'] = pdate.dt.dayofyear

    ad = d[d.site.isin(ADULT)].merge(tags[['mig_year']], left_on='Tag Code', right_index=True)
    ad = ad[ad.t.dt.year > ad.mig_year]
    fa = ad.groupby('Tag Code').t.min()
    tags['adult'] = tags.index.isin(fa.index)
    tags['adult_yrs'] = (fa.dt.year - tags.mig_year.reindex(fa.index))
    tags['adult_sar'] = tags.adult & ((tags.species != 'Chinook') | (tags.adult_yrs >= 2))
    return tags, ev


if __name__ == '__main__':
    tags, ev = build('ptagis/TD_CHN_STH_W_MY2018-23.csv', sorted(glob.glob('ptagis/IS_*.csv')))
    tags.to_csv('ptagis/tags_v2.csv')
    ev[['Tag Code', 'site', 't', 'Last Antenna Group Name', 'cls']].to_csv('ptagis/collector_events_v2.csv', index=False)
    m = tags[tags.mig_year.between(2019, 2023)]
    pd.set_option('display.width', 200)
    for sp, gsp in m.groupby('species'):
        print('\n==', sp, ' tagged fish by migration year x route (n / adults / SAR%)')
        t = gsp.groupby(['mig_year', 'route']).agg(n=('adult_sar', 'size'), a=('adult_sar', 'sum'))
        t['SAR'] = (100 * t.a / t.n).round(2)
        print(t.unstack('route').to_string())
        tc = gsp[gsp.route.isin(['T', 'C1'])].groupby('mig_year').apply(
            lambda x: pd.Series({'pT_detected': round((x.route == 'T').mean(), 3),
                                 'SAR_T': round(100 * x[x.route == 'T'].adult_sar.mean(), 2),
                                 'SAR_C1': round(100 * x[x.route == 'C1'].adult_sar.mean(), 2)}),
            include_groups=False)
        tc['T/C1'] = (tc.SAR_T / tc.SAR_C1).round(2)
        print(tc.to_string())
