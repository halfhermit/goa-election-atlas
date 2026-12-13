import sys, cv2, numpy as np, pytesseract, json
def load(path):
    g = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
    return g, b
def skew_angle(b):
    best = (0, 0)
    small = cv2.resize(b, None, fx=0.25, fy=0.25)
    h, w = small.shape
    for a in np.arange(-4, 4.01, 0.1):
        M = cv2.getRotationMatrix2D((w/2, h/2), a, 1)
        r = cv2.warpAffine(small, M, (w, h))
        s = np.sum(r, axis=1).astype(float)
        sc = np.sum(np.diff(s)**2)
        if sc > best[0]: best = (sc, a)
    return best[1]
def rotate(img, a, border):
    h, w = img.shape
    M = cv2.getRotationMatrix2D((w/2, h/2), a, 1)
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=border)
def lines(b):
    h, w = b.shape
    v = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, h//25)))
    hz = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (w//25, 1)))
    return v, hz
def peaks(profile, minval, mindist):
    idx = [i for i in range(len(profile)) if profile[i] >= minval]
    groups = []
    for i in idx:
        if groups and i - groups[-1][-1] <= mindist: groups[-1].append(i)
        else: groups.append([i])
    return [int(np.mean(g)) for g in groups]
if __name__ == '__main__':
    g, b = load(sys.argv[1])
    a = skew_angle(b)
    g2 = rotate(g, a, 255); b2 = rotate(b, a, 0)
    v, hz = lines(b2)
    vx = peaks(v.sum(axis=0)/255, b2.shape[0]*0.15, 8)
    hy = peaks(hz.sum(axis=1)/255, b2.shape[1]*0.3, 6)
    print('angle', a, 'vx', vx, 'nh', len(hy))
    cv2.imwrite(sys.argv[2], g2)
