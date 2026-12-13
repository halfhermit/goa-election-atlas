import json, sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solve import solve_row, opts, blank
def assemble(path, ncand=None):
    pages = json.load(open(path))
    rows, tails = [], []
    for pi, p in enumerate(pages):
        if not p: continue
        cols = [c for c in p['cols'] if c and c['data']]
        cols = [c for c in cols if sum(1 for v in c['data'] if not blank(v)) > 0.5 * len(c["data"])]
        if len(cols) < 8: continue
        ser, ps = cols[0], cols[1]
        k = len(cols) - 7
        if ncand and k != ncand:
            print('WARN', path, 'page', pi, 'ncols', len(cols), 'expected cands', ncand, file=sys.stderr)
        cands = cols[2:2+k]; tv, rej, nota, tot, tend = cols[2+k:2+k+5]
        n = len(ser['data'])
        for i in range(n):
            r = solve_row([c['data'][i] for c in cands], tv['data'][i], rej['data'][i], nota['data'][i], tot['data'][i])
            pso = opts(ps['data'][i]) or opts(ser['data'][i])
            rows.append({'page': pi, 'i': i, 'ps': pso[0][0] if pso else None, 'res': r,
                         'ys': ser['yb'][i], 'raw': [c['data'][i] for c in cands] + [tv['data'][i], nota['data'][i], tot['data'][i]],
                         'xs': [c['x'] for c in cols]})
        if any(c['tail'] for c in cands):
            tails.append({'page': pi, 'cands': [c['tail'] for c in cands], 'tv': tv['tail'], 'nota': nota['tail'], 'tot': tot['tail']})
    return rows, tails
if __name__ == '__main__':
    rows, tails = assemble(sys.argv[1])
    bad = 0
    for r in rows:
        res = r['res']
        flag = 'OK ' if res and res[0] <= 3 else 'BAD'
        if flag == 'BAD': bad += 1
        print(flag, r['page'], r['ps'], res[0] if res else None, res[1:6] if res else r['raw'])
    print('rows', len(rows), 'bad', bad)
    for t in tails:
        print('TAIL', [opts(c[0])[:2] if c else None for c in t['cands']], opts(t['tv'][0]) if t['tv'] else None)
