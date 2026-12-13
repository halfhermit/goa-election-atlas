import sys
import os
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site') + '/'
def patch(path):
    s = open(path).read()
    if 'id="proj27"' in s: print('already', path); return
    a = '<a href="#tracker" role="tab">2027 tracker</a>'
    assert s.count(a) == 1
    s = s.replace(a, a + '<a href="#proj27" role="tab">2027 projection</a><a href="#booths" role="tab">Booth results</a>')
    t = "const TABS=['projection','tracker',"
    assert s.count(t) == 1
    s = s.replace(t, "const TABS=['projection','tracker','proj27','booths',")
    m = '<section class="band" id="map">'
    assert s.count(m) == 1
    s = s.replace(m, open(W + 'proj27.html').read() + open(W + 'booths.html').read() + m)
    g = 'gpick(11);\n'
    assert s.count(g) == 1
    s = s.replace(g, 'window.__ATLAS={GEO,esc,fmt,PC};\n' + g)
    i = s.rindex('</body>')
    s = s[:i] + '<script>\n' + open(W + 'proj27.js').read() + '\n' + open(W + 'booths.js').read() + '\n</script>\n' + s[i:]
    open(path, 'w').write(s); print('patched', path)
for p in sys.argv[1:]: patch(p)
