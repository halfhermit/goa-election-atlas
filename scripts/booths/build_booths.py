"""Turn OCR output of Form 20 (2022) into data/booths/2022/NN.json, matching OCR columns to candidates
by comparing column sums with official candidate totals."""
import sys, json, glob, os, re
import numpy as np
from scipy.optimize import linear_sum_assignment
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assemble import assemble
src = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'sources', 'ac2022_src.json')))
OCR = os.environ.get('OCR_DIR', 'ocr')
names = {1:'Mandrem',2:'Pernem',3:'Bicholim',4:'Tivim',5:'Mapusa',6:'Siolim',7:'Saligao',8:'Calangute',9:'Porvorim',10:'Aldona',11:'Panaji',12:'Taleigao',13:'St. Cruz',14:'St. Andre',15:'Cumbarjua',16:'Maem',17:'Sanquelim',18:'Poriem',19:'Valpoi',20:'Priol',21:'Ponda',22:'Siroda',23:'Marcaim',24:'Mormugao',25:'Vasco-Da-Gama',26:'Dabolim',27:'Cortalim',28:'Nuvem',29:'Curtorim',30:'Fatorda',31:'Margao',32:'Benaulim',33:'Navelim',34:'Cuncolim',35:'Velim',36:'Quepem',37:'Curchorem',38:'Sanvordem',39:'Sanguem',40:'Canacona'}
def status(res):
    if not res: return 'bad'
    pen, vals, TV, N, R, T, fi = res
    if fi is None and pen <= 7: return 'ok'
    if fi is not None and pen <= 9: return 'fixed'
    return 'bad'
outdir = sys.argv[1]; os.makedirs(outdir, exist_ok=True)
report = []
for no in range(1, 41):
    f = glob.glob(f'{OCR}/f20_2022_{no:02d}_*.json')
    if not f: report.append((no, names[no], 'no file')); continue
    rows, tails = assemble(f[0])
    rows = [r for r in rows if r['res']]
    if not rows: report.append((no, names[no], 'no rows')); continue
    from collections import Counter
    k = Counter(len(r['res'][1]) for r in rows).most_common(1)[0][0]
    rows = [r for r in rows if len(r['res'][1]) == k]
    cands = [c for c in src[names[no]] if c[1] != 'NOTA']
    sums = np.array([sum(r['res'][1][i] for r in rows) for i in range(k)])
    tot = np.array([c[2] for c in cands])
    # cost: relative difference; EVM sums should be slightly below totals (postal votes)
    C = np.abs(sums[:, None] - tot[None, :] * 0.97) / (tot[None, :] + 50)
    ri, ci = linear_sum_assignment(C)
    mapping = {int(r): int(c) for r, c in zip(ri, ci)}
    cost = float(C[ri, ci].sum())
    # ordered by official rank
    order = sorted(range(k), key=lambda i: -tot[mapping[i]] if i in mapping else 0)
    out_c = [{'name': cands[mapping[i]][0], 'party': cands[mapping[i]][1], 'total': int(tot[mapping[i]]), 'evm': int(sums[i])} if i in mapping else {'name': '?', 'party': '?', 'total': None, 'evm': int(sums[i])} for i in order]
    seen = set(); brows = []
    for r in rows:
        ps = r['ps']
        st = status(r['res'])
        brows.append([ps, [r['res'][1][i] for i in order], r['res'][2], r['res'][3], st])
    # fix booth numbers to be sequential where OCR failed
    for i, br in enumerate(brows):
        if br[0] is None or (i and brows[i-1][0] is not None and br[0] != brows[i-1][0] + 1 and br[0] > 600): br[0] = (brows[i-1][0] + 1) if i else 1
    nst = Counter(b[4] for b in brows)
    dev = sum(abs(c['evm'] - c['total']) for c in out_c if c['total']) / max(1, sum(c['total'] or 0 for c in out_c))
    report.append((no, names[no], len(brows), dict(nst), round(cost, 3), round(dev, 3), len(cands), k))
    json.dump({'no': no, 'name': names[no], 'year': 2022, 'cands': out_c, 'rows': brows, 'quality': {'rows': dict(nst), 'colDev': round(dev, 4)}}, open(f'{outdir}/{no:02d}.json', 'w'), separators=(',', ':'))
for r in report: print(r)
