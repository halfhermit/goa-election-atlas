"""Build data/proj27.json: inputs for the unofficial 2027 projection.
Sources: 2022 Assembly results per seat (Wikipedia constituency pages, which cite ECI),
2024 Lok Sabha assembly-segment results (Wikipedia, citing ECI), sitting MLAs from tracker.json."""
import json, csv, sys
src, ls, trk, out = sys.argv[1:5]
A = json.load(open(src)); T = json.load(open(trk))
L = {int(r['ac_no']): r for r in csv.DictReader(open(ls))}
order = [s['name'] for s in T['seats']]
alias = {'Vasco-Da-Gama': 'Vasco-Da-Gama', 'St.Cruz': 'St. Cruz'}
def key(n):
    n = {'Santa Cruz': 'St. Cruz', 'Vasco da Gama': 'Vasco-Da-Gama'}.get(n, n)
    for k in A:
        if k.replace(' ', '').lower().replace('-', '') == n.replace(' ', '').lower().replace('-', ''): return k
    raise KeyError(n)
seats = []
for s in T['seats']:
    k = key(s['name']); rows = A[k]
    tot = sum(v for _, p, v in rows if p != 'NOTA')
    cands = [[c, p, v] for c, p, v in rows if p != 'NOTA']
    l = L[s['no']]
    lsv = {l['win_party']: float(l['win_pct']), l['ru_party']: float(l['ru_pct'])}
    seats.append({'no': s['no'], 'name': s['name'], 'c22': cands, 'tot22': tot,
                  'ls': {'BJP': lsv.get('BJP', 0), 'INC': lsv.get('INC', 0), 'OTH': round(100 - sum(lsv.values()), 2)},
                  'mla': s.get('mla'), 'party': s.get('party'), 'p22': s.get('p22'), 'w22': s.get('w22')})
json.dump({'seats': seats, 'alliances': T['alliances']}, open(out, 'w'), separators=(',', ':'))
print(len(seats), sum(x['tot22'] for x in seats))
