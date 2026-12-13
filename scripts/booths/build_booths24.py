"""2024 Lok Sabha Form 20 (North Goa, South Goa) -> data/booths/2024/NN.json per Assembly segment.
Columns are matched to BJP/INC with the official segment results (data/sources/ls2024_segments.csv)."""
import sys, os, re, json, csv
from collections import Counter, defaultdict
import numpy as np
from scipy.optimize import linear_sum_assignment
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from solve import solve_row, opts, blank
OCR = os.environ.get('OCR_DIR', 'ocr'); out = sys.argv[1]; os.makedirs(out, exist_ok=True)
SEG = {int(r['ac_no']): r for r in csv.DictReader(open(os.path.join(HERE, '..', '..', 'data', 'sources', 'ls2024_segments.csv')))}
CANDS = json.load(open(os.path.join(HERE, '..', '..', 'data', 'sources', 'ls2024_candidates.json')))
NAMES = {int(k): r['ac'] for k, r in SEG.items()}
def status(res):
    if not res: return 'bad'
    pen, vals, TV, N, R, T, fi = res
    if fi is None and pen <= 7: return 'ok'
    if fi is not None and pen <= 9: return 'fixed'
    return 'bad'
def seg_of(head, lo, hi):
    h = head.replace('\n', ' ')
    m = re.search(r'segment\W{0,12}(\d{1,2})\s*[-–]?\s*([A-Za-z]+)', h, re.I)
    if m:
        n = int(m.group(1))
        if lo <= n <= hi: return n
    for n in range(lo, hi + 1):
        w = re.sub(r'\W', '', NAMES[n].split()[0]).lower()[:5]
        if w and w in re.sub(r'\W', '', h).lower(): return n
    return None
def rows_of(pages, pc, lo, hi):
    res = []; cur = lo
    for pi, p in enumerate(pages):
        if not p: continue
        s = seg_of(p.get('head', ''), lo, hi)
        cols = [c for c in p['cols'] if c and c['data']]
        cols = [c for c in cols if sum(1 for v in c['data'] if not blank(v)) > 0.5 * len(c['data'])]
        if len(cols) < (2 + len(CANDS[pc]) + 4 if pc == "NG" else 1 + len(CANDS[pc]) + 2): continue
        n = len(cols[0]['data'])
        # find serial columns: leading columns whose values look like booth numbers
        ns = 2 if pc == 'NG' else 1
        k = len(CANDS[pc])
        cands = cols[ns:ns+k]
        if pc == 'NG':
            tv, rej, nota, tot = cols[ns+k:ns+k+4]
        else:
            nota, tot = cols[ns+k:ns+k+2]; tv = rej = {'data': [[]]*n}
        prs = []
        for i in range(n):
            r = solve_row([c['data'][i] for c in cands], tv['data'][i], rej['data'][i], nota['data'][i], tot['data'][i])
            pso = opts(cols[ns-1]['data'][i]) or opts(cols[0]['data'][i])
            prs.append({'ps': pso[0][0] if pso else None, 'res': r})
        first = next((x['ps'] for x in prs if x['ps'] is not None), None)
        if s is None:
            # a page that restarts numbering at 1 starts the next segment
            if first is not None and first <= 2 and res and res[-1]['seg'] == cur and len([x for x in res if x['seg'] == cur]) > 5: cur += 1
            s = cur
        cur = s
        for x in prs: x['seg'] = s; res.append(x)
    return res
report = []
for pc, fn, lo, hi in (('NG', 'f20_2024_NorthGoa.json', 1, 20), ('SG', 'f20_2024_SouthGoa.json', 21, 40)):
    pages = json.load(open(os.path.join(OCR, fn)))
    allr = rows_of(pages, pc, lo, hi)
    by = defaultdict(list)
    for r in allr:
        if r['res']: by[r['seg']].append(r)
    names = CANDS[pc]
    for seg in range(lo, hi + 1):
        rows = by.get(seg, [])
        if len(rows) < 10: report.append((seg, NAMES[seg], 'rows', len(rows))); continue
        k = len(names)
        sums = [sum(r['res'][1][i] for r in rows) for i in range(k)]
        S = SEG[seg]; off = {S['win_party']: int(S['win_votes']), S['ru_party']: int(S['ru_votes'])}
        bi = next(i for i, c in enumerate(names) if c[1] == 'BJP'); ii = next(i for i, c in enumerate(names) if c[1] == 'INC')
        dev = (abs(sums[bi] - off.get('BJP', 0)) + abs(sums[ii] - off.get('INC', 0))) / max(1, off.get('BJP', 0) + off.get('INC', 0))
        st = Counter(status(r['res']) for r in rows)
        order = sorted(range(k), key=lambda i: -sums[i])
        cands = [{'name': names[i][0], 'party': names[i][1], 'total': off.get(names[i][1]) if names[i][1] in ('BJP', 'INC', 'RGP') else None, 'evm': sums[i]} for i in order]
        brows = [[r['ps'], [r['res'][1][i] for i in order], r['res'][2], r['res'][3], status(r['res'])] for r in rows]
        json.dump({'no': seg, 'name': NAMES[seg], 'year': 2024, 'pc': 'North Goa' if pc == 'NG' else 'South Goa', 'cands': cands, 'rows': brows,
                   'quality': {'rows': dict(st), 'colDev': round(dev, 4)}}, open(f'{out}/{seg:02d}.json', 'w'), separators=(',', ':'))
        report.append((seg, NAMES[seg], len(rows), dict(st), round(dev, 3), sums[bi], off.get('BJP'), sums[ii], off.get('INC')))
for r in report: print(r)
