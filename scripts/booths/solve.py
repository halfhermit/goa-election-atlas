import re, numpy as np
from collections import Counter
INF = 1e9
def opts(variants, maxv=3000):
    c = Counter()
    for i, t in enumerate(variants or []):
        t = re.sub(r'\D', '', t or '')
        if t == '' or len(t) > 5: continue
        v = int(t)
        if v > maxv: continue
        c[v] += 1.5 if i < 2 else (1 if i < 7 else 0.5)
    return c.most_common()
def blank(variants):
    return all(not re.sub(r'\D', '', t or '') for t in (variants or []))
def cand_opts(cv, TV):
    if blank(cv): return [(0, 1.0)] + [(v, 1.5) for v in range(1, 10)]
    o = opts(cv, TV)
    return [(v, float(k)) for k, (v, n) in enumerate(o[:4])]
def dp_cands(cands, TV, free_pen=4.0):
    k = len(cands)
    dp0 = np.full(TV+1, INF); dp1 = np.full(TV+1, INF); dp0[0] = 0
    back = []
    for cv in cands:
        co = cand_opts(cv, TV)
        n0 = np.full(TV+1, INF); n1 = np.full(TV+1, INF)
        b0 = np.full((TV+1, 2), -1, dtype=np.int64); b1 = np.full((TV+1, 3), -1, dtype=np.int64)
        for v, pen in co:
            if v > TV: continue
            for src, dst, bb, flag in ((dp0, n0, b0, 0), (dp1, n1, b1, 1)):
                cand = np.full(TV+1, INF); cand[v:] = src[:TV+1-v] + pen
                m = cand < dst
                dst[m] = cand[m]
                idx = np.where(m)[0]
                if flag == 0: bb[idx, 0] = v; bb[idx, 1] = 0
                else: bb[idx, 0] = v; bb[idx, 1] = 1; bb[idx, 2] = 0
        # free: from dp0[s] to n1[s'] for s'>=s
        pm = np.minimum.accumulate(dp0) + free_pen
        arg = np.zeros(TV+1, dtype=np.int64); cur = 0
        for s in range(TV+1):
            if dp0[s] < dp0[cur]: cur = s
            arg[s] = cur
        m = pm < n1
        idx = np.where(m)[0]
        n1[m] = pm[m]; b1[idx, 0] = idx - arg[idx]; b1[idx, 1] = 0; b1[idx, 2] = 1
        back.append((b0, b1)); dp0, dp1 = n0, n1
    res = []
    for state, arr in ((0, dp0), (1, dp1)):
        if arr[TV] < INF: res.append((arr[TV], state))
    if not res: return None
    pen, state = min(res)
    s = TV; vals = []; freeidx = None
    for i in range(k-1, -1, -1):
        b0, b1 = back[i]
        if state == 0:
            v = b0[s, 0]; vals.append(int(v)); s -= v
        else:
            v, prev_state, isfree = b1[s]
            vals.append(int(v));
            if isfree: freeidx = i
            s -= v; state = prev_state
    vals.reverse()
    return pen, vals, freeidx
def solve_row(cands, tv, rej, nota, tot):
    def top(v, d=None):
        o = [x for x, _ in opts(v)[:3]]
        if not o and d is not None: o = [d]
        return o
    tvo, no, ro, to = top(tv), top(nota, 0), top(rej, 0), top(tot)
    combos = []
    for a in tvo:
        for n in no:
            for r in ro:
                for t in to:
                    if a + n + r == t: combos.append((tvo.index(a) + no.index(n) + ro.index(r) + to.index(t), a, n, r, t))
    for t in to:
        for n in no:
            combos.append((2.5 + to.index(t) + no.index(n), t - n, n, 0, t))
    for a in tvo:
        for n in no:
            combos.append((2.5 + tvo.index(a) + no.index(n), a, n, 0, a + n))
    combos = sorted(set(combos))
    best = None
    seen = set()
    for pen0, TV, N, R, T in combos:
        if TV <= 0 or TV > 3000 or TV in seen: continue
        seen.add(TV)
        if len(seen) > 5: break
        r = dp_cands(cands, TV)
        if r is None: continue
        pen, vals, fi = r
        tp = pen + pen0
        if best is None or tp < best[0]: best = (tp, vals, TV, N, R, T, fi)
    return best
