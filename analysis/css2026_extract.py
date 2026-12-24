"""Extract the Snake River wild survival record from the CSS 2026 Draft Annual Report.

Source: Fish Passage Center (2026). Comparative Survival Study of PIT-tagged spring/summer/fall
Chinook, summer steelhead, and sockeye: 2026 Draft Annual Report (August 2026).
https://www.fpc.org/documents/CSS/2026%20Draft%20CSS%20Annual%20Report.pdf
Input: text of that PDF (pdftotext -layout), path given as argv[1].

Writes (v2.0 uses ONE source, the CSS 2026 report, for every complete year):
  css2026/sar_chinook_B1.csv     Table B.1   LGR-to-GRA SAR, wild spring/summer Chinook, 1994-2024,
                                             without and with jacks
  css2026/sar_steelhead_B37.csv  Table B.37  LGR-to-GRA SAR, wild steelhead, 1997-2023
  css2026/stages_chinook_B132.csv  Table B.132  SR, pT, D, system survival, SAR, S.oa ... 1994-2024
  css2026/stages_steelhead_B133.csv Table B.133 same, 1997-2023 (1994-96 rows there come from
                                             Petrosky & Schaller 2010, not CSS tags: not used)
  css_sar.json     Model A record: Chinook B.1 without jacks (CSS standard), steelhead B.37
  css_decomp.json  Model B stages: B.132 / B.133 (CSS-based years only)
  css2026/tir_chinook_A46.csv, tir_steelhead_A57.csv, css_tir.json
                   CSS transport ratio (TIR) and D with 90% CI, Tables A.46 / A.57
Years CSS marks incomplete (Chinook 2024: 2-salt returns through July 21, 2026) are kept in the CSVs
with a flag and left out of the JSON used for model fitting.
"""
import csv, json, os, re, sys

H = os.path.dirname(os.path.abspath(__file__))
txt = open(sys.argv[1]).read().splitlines()
os.makedirs(os.path.join(H, 'css2026'), exist_ok=True)
num = r'(-?\d+(?:\.\d+)?)%?'


def block(title_re, n=140):
    for i, l in enumerate(txt):
        if re.match(title_re, l.strip()):
            return txt[i:i + n]
    raise SystemExit('table not found: ' + title_re)


def rows(lines, y0, y1, ncols):
    out = {}
    for l in lines:
        m = re.match(r'\s*((?:19|20)\d\d)([A-Z]?)\s+(.*)$', l)
        if not m: continue
        y = int(m.group(1))
        if not (y0 <= y <= y1) or y in out: continue
        vals = re.findall(r'-?\d[\d,]*\.?\d*%?|--+', m.group(3))
        if len(vals) < ncols: continue
        out[y] = (m.group(2), vals[:ncols])
    return out


def f(x):
    return None if x.startswith('--') else float(x.rstrip('%').replace(',', ''))


# Table B.1: year, smolts, SAR noJ, LL, UL, SAR J, LL, UL
b1 = rows(block(r'^Table B\.1\. Overall LGR-to-GRA SARs for Snake River Basin \(above LGR\) Wild Chinook'), 1994, 2024, 7)
b37 = rows(block(r'^Table B\.37\. Overall LGR-to-GRA and LGR-to-BOA SARs for Snake River Basin \(above LGR\) Wild'), 1997, 2023, 7)
b132 = rows(block(r'^Table B\.132\. Estimation of ocean', 200), 1994, 2024, 9)
b133 = rows(block(r'^Table B\.133\. Estimation of ocean', 200), 1997, 2023, 9)

def write(name, hdr, d, conv):
    with open(os.path.join(H, 'css2026', name), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['year', 'flag'] + hdr)
        for y in sorted(d):
            flag, v = d[y]; w.writerow([y, flag] + [conv(x) for x in v])

write('sar_chinook_B1.csv', ['smolts_LGR', 'sar_noJ', 'noJ_LL90', 'noJ_UL90', 'sar_J', 'J_LL90', 'J_UL90'], b1, f)
write('sar_steelhead_B37.csv', ['smolts_LGR', 'sar_LGR_GRA', 'LL90', 'UL90', 'sar_LGR_BOA', 'BOA_LL90', 'BOA_UL90'], b37, f)
SH = ['SR', 'pT', 'D', 'system_survival', 'sar_LGR_LGR', 'sar_LGR_ColR', 'soa_LGR', 'soa_ColR', 'so1']
write('stages_chinook_B132.csv', SH, b132, f)
write('stages_steelhead_B133.csv', SH, b133, f)

complete = lambda d: {y: v for y, (flag, v) in d.items() if not flag}
sar = {'Spring/summer Chinook': {str(y): f(v[1]) for y, v in complete(b1).items()},
       'Steelhead': {str(y): f(v[1]) for y, v in complete(b37).items()}}
json.dump(sar, open(os.path.join(H, 'css_sar.json'), 'w'), indent=1)
dec = {}
for sp, d in (('Chinook', b132), ('Steelhead', b133)):
    dec[sp] = {}
    for y, v in complete(d).items():
        SR, pT, D, sysv, s, _, soa, _, _ = [f(x) for x in v]
        dec[sp][str(y)] = {'SR': SR, 'pT': pT, 'D': D, 'sys': sysv, 'sar': s, 'soa': round(soa / 100, 5)}
json.dump(dec, open(os.path.join(H, 'css_decomp.json'), 'w'), indent=1)
for sp in sar: print(sp, 'SAR years', min(sar[sp]), '-', max(sar[sp]), len(sar[sp]))
for sp in dec: print(sp, 'stage years', min(dec[sp]), '-', max(dec[sp]), len(dec[sp]))
print('incomplete (kept in CSV, excluded from fits):', {n: [y for y, (fl, _) in d.items() if fl] for n, d in (('B.1', b1), ('B.132', b132))})


# Tables A.46 / A.57: TIR (90% CI) and D (90% CI)
def tir_rows(title_re, y0, y1):
    out = {}
    for l in block(title_re, 70):
        if 'Geomean' in l: break            # end of this table (the next table follows directly)
        m = re.match(r'\s*((?:19|20)\d\d)([A-Z]?)\s+([\d.]+)\s+\(([\d.]+)\s*-\s*([\d.]+|Inf)\)\s+([\d.]+)\s+\(([\d.]+)\s*-\s*([\d.]+|Inf)\)', l)
        if m and y0 <= int(m.group(1)) <= y1 and int(m.group(1)) not in out:
            out[int(m.group(1))] = (m.group(2), m.groups()[2:])
    return out
tir = {'Chinook': tir_rows(r'^Table A\.46\. Estimated TIR and D of PIT-tagged wild Chinook', 1994, 2024),
       'Steelhead': tir_rows(r'^Table A\.57\. Estimated TIR and D of PIT-tagged wild steelhead', 1997, 2023)}
for sp, nm in (('Chinook', 'tir_chinook_A46.csv'), ('Steelhead', 'tir_steelhead_A57.csv')):
    write(nm, ['TIR', 'TIR_LL90', 'TIR_UL90', 'D', 'D_LL90', 'D_UL90'], tir[sp], lambda x: float('inf') if x == 'Inf' else float(x))  # 'Inf' = unbounded upper CI (steelhead 1997)
# footnote E (Chinook 2024, steelhead 2023): "Incomplete, 2-salt returns through July 21, 2026" in A.46.
# Steelhead 2023 TIR is flagged E in A.57 but its SAR (B.37) is not marked incomplete; flagged years are
# excluded from the TIR record for consistency with the CSS footnote.
json.dump({sp: {str(y): float(v[0]) for y, (fl, v) in d.items() if fl not in ('E',)} for sp, d in tir.items()},
          open(os.path.join(H, 'css_tir.json'), 'w'), indent=1)
print('TIR years', {sp: (min(d), max(d), [y for y, (fl, _) in d.items() if fl]) for sp, d in tir.items()})
