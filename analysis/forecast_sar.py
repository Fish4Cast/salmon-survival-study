import csv, math, numpy as np
r = {int(x['smolt year']): x for x in csv.DictReader(open('ocean_years.csv'))}
def f(y, c):
    v = r.get(y, {}).get(c, ''); return float(v) if v else None
for resp in ['Spring/summer Chinook wild, all', 'Steelhead wild, all']:
    for preds in (['Southern copepods May-Sep', 'LWG water temp Apr15-Jun15 (C)'], ['June yearling Chinook catch (JSOES)', 'LWG water temp Apr15-Jun15 (C)']):
        ys = [y for y in r if f(y, resp) and all(f(y, p) is not None for p in preds)]
        X = np.array([[1] + [f(y, p) for p in preds] for y in ys]); Y = np.log([f(y, resp) for y in ys])
        b, *_ = np.linalg.lstsq(X, Y, rcond=None); s = np.std(Y - X @ b, ddof=len(preds) + 1)
        med = math.exp(np.median(Y))
        out = []
        for y in (2024, 2025, 2026):
            if all(f(y, p) is not None for p in preds):
                p = X[0] * 0; x = np.array([1] + [f(y, p) for p in preds]); m = x @ b
                out.append(f"{y}: {math.exp(m):.2f}% ({math.exp(m - s):.2f}-{math.exp(m + s):.2f}){' actual %.2f' % f(y, resp) if f(y, resp) else ''}")
        print(resp, '|', ' + '.join(p.split(' May')[0].split(' Apr')[0] for p in preds), f'| n={len(ys)} median {med:.2f}% |', '; '.join(out))
