"""Verify rendered reading paths, accessibility metadata and exact toy arithmetic."""
import cmath
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import math
import re
import subprocess
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = []
        self.links = []
        self.h1 = 0
        self.figures = []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'h1':
            self.h1 += 1
        if tag == 'figure' and a.get('aria-labelledby', '').startswith('depth-'):
            self.figures.append(a['aria-labelledby'])
        self.links.extend(a[k] for k in ('href','src') if k in a)

pages = {p.name:Page(p) for p in ROOT.glob('*.html')}
for name, page in pages.items():
    assert page.h1 == 1, name
    assert len(page.ids) == len(set(page.ids)), (name, Counter(page.ids))
    assert set(page.figures) <= set(page.ids)
    for target in page.links:
        u = urlsplit(target)
        if u.scheme or u.netloc:
            continue
        target_name = unquote(u.path) or name
        assert (ROOT/target_name).exists(), (name, target)
        if u.fragment and target_name in pages:
            assert unquote(u.fragment) in pages[target_name].ids, (name, target)

for base, ids, fig_count in [
    ('quantum-guide', ['gates','hardware','hardware-evidence','hardware-budget','shor-fourier','shor-rsa-ecc','grover-aes-hash','shor-demo','grover-demo'],10),
    ('pqc-algorithms',['kem-vs-exchange','mlkem-worked','mldsa-worked','slh-trace','falcon-coset','hqc-decoding','lms-walkthrough','lms-cost'],13)
]:
    en, zh = [pages[base+s+'.html'] for s in ('','.zh')]
    assert set(ids) <= set(en.ids) & set(zh.ids)
    assert en.figures == zh.figures and len(en.figures) == fig_count
    for s in ('','.zh'):
        src = (ROOT/(base+s+'.html')).read_text()
        assert not any(x in src for x in ('chatgpt-conversation://','ChatGPT','对话原图','DISCUSSION ORIGINALS','/Users/','<foreignObject','2026_10_12.pdf'))
    print(f'PASS: {base} EN/中文 share {fig_count} new labeled figures and all target anchors')

# Every original ships locally, as a full-size link and an image in both languages.
assets = sorted(ROOT.glob('assets/discussion/*.svg'))
assert len(assets) == 15
for svg in assets:
    rel = svg.relative_to(ROOT).as_posix()
    ref = rel + '?v=' + sha256(svg.read_bytes()).hexdigest()[:12]
    pages_with_original = [p for p in ROOT.glob('*.html')
                           if '<img src="' + ref + '"' in p.read_text()]
    assert pages_with_original, rel
    for p in pages_with_original:
        twin = p.name.replace('.zh.html', '.html') if p.name.endswith('.zh.html') else p.stem+'.zh.html'
        src = p.read_text()
        assert f'<a href="{ref}" target="_blank"' in src
        assert f'<img src="{ref}"' in (ROOT/twin).read_text()
        assert re.search(r'<link rel="stylesheet" href="discussion-figures.css\?v=[a-f0-9]{12}">',src)
print(f'PASS: {len(assets)} source SVGs linked in both languages with hashed local URLs')

# HZH |0> = |1>; compare amplitudes, not just a displayed probability.
H = lambda a,b: ((a+b)/math.sqrt(2), (a-b)/math.sqrt(2))
a,b = H(1,0)
a,b = H(a,-b)
assert abs(a) < 1e-12 and abs(b-1) < 1e-12

assert [pow(2,j,15) for j in range(8)] == [1,2,4,8]*2
spectrum = [abs(sum(cmath.exp(-2j*math.pi*k*x/32) for x in range(0,32,4)))**2/(32*8) for k in range(32)]
assert [k for k,p in enumerate(spectrum) if p > 1e-12] == [0,8,16,24]
assert all(abs(spectrum[k]-F(1,4)) < 1e-12 for k in [0,8,16,24])
spectrum256 = [abs(sum(cmath.exp(-2j*math.pi*k*x/256) for x in range(0,256,4)))**2/(256*64) for k in range(256)]
assert [k for k,p in enumerate(spectrum256) if p > 1e-12] == [0,64,128,192]
assert all(abs(spectrum256[k]-F(1,4)) < 1e-12 for k in [0,64,128,192])

coset = [(a,b) for a in range(5) for b in range(5) if (a+2*b)%5 == 1]
peaks = [(u,v) for u in range(5) for v in range(5) if abs(sum(
    cmath.exp(2j*math.pi*(a*u+b*v)/5) for a,b in coset
)) > 1e-12]
assert peaks == [(u,(2*u)%5) for u in range(5)]
assert 1*pow(3,-1,5)%5 == 2

a = [-1]+[1]*7 # unnormalized oracle output; each amplitude in units of 1/sqrt(8)
mean = F(sum(a),len(a))
assert (2*mean-a[0])**2/8 == F(25,32)
assert (11*3+8-2*16)%17 == 9
assert 7*(4+1*2) - 1*(7*2+1) == 27

digits = [3,10]+[0]*62
cs = sum(15-d for d in digits)<<4
assert cs == 0x3B30 and [cs>>n&15 for n in (12,8,4)] == [3,11,3]
steps = sum(digits) + sum(cs>>n&15 for n in (12,8,4))
assert steps == 30 and 67*15-steps == 975
assert 32*67*16*32 == 1_097_728 and 32*34*256*32 == 8_912_896
assert (2*32-1)*32 == 2_016
r=32+2
assert [(r>>j)^1 for j in range(5)] == [35,16,9,5,3]
assert 4+4+16+32 == 56
assert 4+4+32+67*32+4+5*32 == 2348

def hashes():
    return {p.name:sha256(p.read_bytes()).hexdigest() for p in ROOT.glob('*.html')}

before=hashes()
subprocess.run(['python3','-B','build_learning.py'],check=True,cwd=ROOT)
assert hashes() == before, 'non-idempotent HTML rebuild'
print('PASS: all local references, gate amplitudes, Fourier peaks, Grover probability, scalar PQC, LMS checksum/path/bytes and deterministic build')
