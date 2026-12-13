"""Verify rendered reading paths, accessibility metadata and exact toy arithmetic."""
import cmath
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import math
import sys
import re
import subprocess
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from slh_lesson import PARAMS, TOY_FORS, digest_layout, path_siblings, signature_parts, wots_len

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
    ('pqc-algorithms',['kem-vs-exchange','mlkem-worked','mldsa-worked','slh-trace','depth-slh-digest','slh-fors','slh-hypertree','slh-state','slh-parameters','slh-vs-lms','interface-slh-dsa','falcon-coset','hqc-decoding','lms-walkthrough','lms-cost'],17)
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
assert 2**15*67*16*32 == 1_124_073_472 > 2**30
r=32+2
assert [(r>>j)^1 for j in range(5)] == [35,16,9,5,3]
assert 4+4+16+32 == 56
assert 4+4+32+67*32+4+5*32 == 2348

# SLH-DSA FIPS 205 Table 2. Recompute amounts, addressing and path order.
assert [sum(signature_parts(n,h,d,a,k)) for _,n,h,d,a,k,_ in PARAMS] == [7856,17088,16224,35664,29792,49856]
assert [sum(size for _,size in digest_layout(h,d,a,k)) for _,n,h,d,a,k,_ in PARAMS] == [30,34,39,42,47,49]
assert digest_layout(63,7,12,14)==[(168,21),(54,7),(9,2)]
assert signature_parts(16,63,7,12,14)==(16,2912,3920,1008)
assert tuple(wots_len(n) for n in (16,24,32)) == (35,51,67)
assert 14*(1<<12)==57344 and 14*((1<<13)-1)==114674
assert ((1<<12)+100)^1==4197
assert [path_siblings(i,j,2) for i,j in enumerate(TOY_FORS)]==[(0,1),(7,2),(10,4)]
assert path_siblings(1,100,12)[0]==4197
# For every FORS leaf, its sibling at each height remains inside its own tree's address range.
for i in range(14):
    for j in (0,1,100,4095):
        for z,sibling in enumerate(path_siblings(i,j,12)):
            assert i<<(12-z) <= sibling < (i+1)<<(12-z)
            assert sibling//2 == ((i<<(12-z))+(j>>z))//2
assert 12+32*(67+1)+32*20==2828
assert 12+32*(34+1)+32*20==1772
assert (2**63*35*16*16)//(2**70)==70
for suffix in ('','.zh'):
    page=(ROOT/('pqc-algorithms'+suffix+'.html')).read_text()
    assert '53,248–57,343' in page and '7,856 B' in page and '4,196' in page
    assert '<path class="slh-branch"' in page
print('PASS: SLH-DSA digest split, all parameter sizes, FORS index/sibling arithmetic and LMS comparisons')

def hashes():
    return {p.name:sha256(p.read_bytes()).hexdigest() for p in ROOT.glob('*.html')}

before=hashes()
subprocess.run(['python3','-B','build_learning.py'],check=True,cwd=ROOT)
assert hashes() == before, 'non-idempotent HTML rebuild'
print('PASS: all local references, gate amplitudes, Fourier peaks, Grover probability, scalar PQC, LMS checksum/path/bytes and deterministic build')
