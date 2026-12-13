import sys, os, json, cv2, numpy as np, subprocess, glob, tesserocr
from PIL import Image
API=None
def api():
    global API
    if API is None:
        API=tesserocr.PyTessBaseAPI(path=os.environ.get('TESSDATA_PREFIX', '/usr/share/tesseract-ocr/5/tessdata/'), psm=tesserocr.PSM.SINGLE_LINE)
        API.SetVariable('tessedit_char_whitelist','0123456789')
    return API
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ocr_page import skew_angle, rotate, peaks
def comps(c, amin, hmin):
    n, lab, st, _ = cv2.connectedComponentsWithStats(c, 8)
    out = np.zeros_like(c)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a >= amin and h >= hmin:
            out[lab == i] = 255
    return out
def tess(img, psm):
    a = api(); a.SetPageSegMode(psm); a.SetImage(Image.fromarray(img)); return a.GetUTF8Text().strip().replace(' ', '').replace('\n', '')
def prep(c, scale, dil):
    if c.sum() == 0: return None
    ys, xs = np.where(c > 0)
    c = c[max(0, ys.min()-2):ys.max()+3, max(0, xs.min()-2):xs.max()+3]
    if dil: c = cv2.dilate(c, np.ones((2, 2), np.uint8))
    c = cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    img = 255 - c
    return cv2.copyMakeBorder(img, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
def ocr_cell(raw, gray=None):
    outs = []
    if gray is not None:
        for sc in (2, 3):
            gg = cv2.resize(gray, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
            gg = cv2.copyMakeBorder(gg, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
            outs.append(tess(gg, tesserocr.PSM.SINGLE_LINE))
    a = comps(raw, 40, 18); b = comps(raw, 12, 10)
    for c, sc, dl, psm in ((a, 1, 0, tesserocr.PSM.SINGLE_LINE), (a, 2, 0, tesserocr.PSM.SINGLE_LINE), (b, 2, 1, tesserocr.PSM.SINGLE_LINE), (b, 2, 0, tesserocr.PSM.SINGLE_WORD), (a, 3, 1, tesserocr.PSM.RAW_LINE), (b, 3, 1, tesserocr.PSM.SINGLE_CHAR)):
        im = prep(c, sc, dl)
        if im is None: outs.append(''); continue
        outs.append(tess(im, psm))
    return outs
def page_grid(png, rot=None):
    g = cv2.imread(png, cv2.IMREAD_GRAYSCALE)
    if rot is not None: g = cv2.rotate(g, rot)
    b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
    a = skew_angle(b)
    g = rotate(g, a, 255)
    b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
    h, w = b.shape
    v = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, 60)))
    vx = peaks(v.sum(axis=0) / 255, 150, 12)
    if len(vx) < 6: return None
    info = []
    for i in range(len(vx) - 1):
        x0, x1 = vx[i] + 3, vx[i+1] - 3
        cw = x1 - x0
        if cw < 20: info.append(None); continue
        strip = b[:, x0:x1]
        hz = cv2.morphologyEx(strip, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (max(15, int(cw*0.5)), 1)))
        hy = peaks(hz.sum(axis=1) / 255, cw * 0.5, 8)
        bands = [(hy[k], hy[k+1]) for k in range(len(hy)-1)]
        hi = next((k for k, (y0, y1) in enumerate(bands) if y1 - y0 > 140), None)
        if hi is not None and bands[hi][0] > h * 0.5: hi = None
        data, tail = [], []
        if hi is None:
            k0 = next((k for k, (y0, y1) in enumerate(bands) if 30 < y1 - y0 <= 140), None)
            if k0 is not None: hi = k0 - 1
        if hi is not None:
            k = hi + 1
            while k < len(bands) and 30 < bands[k][1] - bands[k][0] <= 140:
                data.append(bands[k]); k += 1
            tail = [bd for bd in bands[k:] if bd[1] - bd[0] > 30][:4]
        info.append(dict(x0=x0, x1=x1, hz=hz, data=data, tail=tail))
    from collections import Counter
    cnt = Counter(len(c['data']) for c in info if c and c['data'])
    if not cnt: return None
    mode = cnt.most_common(1)[0][0]
    cols = []
    for i, c in enumerate(info):
        if c is None or c['x1'] - c['x0'] < 20: cols.append(None); continue
        if len(c['data']) != mode:
            # borrow from nearest column with the mode count
            for d in range(1, len(info)):
                for j in (i-d, i+d):
                    if 0 <= j < len(info) and info[j] and len(info[j]['data']) == mode:
                        c['data'] = info[j]['data']; c['tail'] = c['tail'] or info[j]['tail']; c['borrowed'] = j; break
                if c.get('borrowed') is not None: break
        strip = b[:, c['x0']:c['x1']]
        hzall = cv2.morphologyEx(strip, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (max(40, int((c["x1"]-c["x0"])*0.6)), 1)))
        clean = cv2.bitwise_and(strip, cv2.bitwise_not(cv2.dilate(hzall, np.ones((5, 5), np.uint8))))
        gs = g[:, c['x0']:c['x1']].copy()
        gs[cv2.dilate(hzall, np.ones((5, 5), np.uint8)) > 0] = 255
        cells = [ocr_cell(clean[y0+3:y1-2], gs[y0+3:y1-2]) for (y0, y1) in c['data']]
        tails = [ocr_cell(clean[y0+3:y1-2], gs[y0+3:y1-2]) for (y0, y1) in c['tail']]
        cols.append({'x': [c['x0'], c['x1']], 'data': cells, 'tail': tails, 'yb': c['data'], 'yt': c['tail'], 'borrowed': c.get('borrowed')})
    return {'angle': float(a), 'vx': vx, 'cols': cols}
def head_text(png, rot=None):
    g = cv2.imread(png, cv2.IMREAD_GRAYSCALE)
    if rot is not None: g = cv2.rotate(g, rot)
    h = g.shape[0]
    a = tesserocr.PyTessBaseAPI(path=os.environ.get('TESSDATA_PREFIX', '/usr/share/tesseract-ocr/5/tessdata/'), psm=tesserocr.PSM.SINGLE_BLOCK)
    a.SetImage(Image.fromarray(g[:int(h*0.3)])); t = a.GetUTF8Text(); a.End(); return t
def nrows(r):
    if not r: return 0
    return max((len(c['data']) for c in r['cols'] if c), default=0)
def work(p):
    r = page_grid(p)
    if nrows(r) < 6:
        for rot in (cv2.ROTATE_90_COUNTERCLOCKWISE, cv2.ROTATE_90_CLOCKWISE):
            r2 = page_grid(p, rot)
            if nrows(r2) > nrows(r): r = r2; r['rot'] = int(rot)
    if r is not None:
        try: r['head'] = head_text(p, r.get('rot'))
        except Exception: r['head'] = ''
    return r
if __name__ == '__main__':
    pdf, out = sys.argv[1], sys.argv[2]
    tmp = '/tmp/pg_' + os.path.basename(pdf)[:-4]
    subprocess.run(['pdftoppm', '-r', '300', '-gray', '-png', pdf, tmp], check=True)
    ps = sorted(glob.glob(tmp + '-*.png'), key=lambda s: int(s.rsplit('-', 1)[1][:-4]))
    with Pool(4) as pool: res = pool.map(work, ps)
    for p in ps: os.remove(p)
    json.dump(res, open(out, 'w'))
