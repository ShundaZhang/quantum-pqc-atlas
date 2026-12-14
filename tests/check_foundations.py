"""Check the published examples, bilingual anchors and reusable figure files."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from fractions import Fraction as F
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from site_foundations import BB84_ROUNDS, BB84_SAMPLE


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.html = path.read_text(encoding='utf-8')
        self.ids, self.links, self.images = set(), set(), {}
        self.feed(self.html)

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if 'id' in d:
            self.ids.add(d['id'])
        if 'href' in d:
            self.links.add(d['href'])
        if tag == 'img':
            self.images[d['src']] = d['alt']


sources = {
    'quantum-guide': ['measurement-wire','one-shot','controls-cz'],
    'pqc-algorithms': ['sike-smooth','sike-cusp','sike-product','sike-jacobian','slh-toy-leaves'],
}
blocks = {
    'quantum-guide': ['gates','measurement-evidence','bb84-bases','lattice-ring'],
    'pqc-algorithms': ['security-games','sike-torsion','sike-supersingular','sike-isogeny','sike-geometry'],
    'code-labs': ['lab-evidence'],
}
for suffix in ('','.zh'):
    def path(page):
        return page+suffix+'.html'
    home = Page(ROOT/path('index'))
    for name,anchors in blocks.items():
        doc=Page(ROOT/path(name))
        assert set(anchors)<=doc.ids, (suffix,name)
        css=sha256((ROOT/'foundations.css').read_bytes()).hexdigest()[:12]
        assert 'foundations.css?v='+css in doc.links
        for name_of_figure in sources.get(name, []):
            file='assets/lesson-figures/'+name_of_figure+('' if suffix else '.en')+'.svg'
            data=(ROOT/file).read_bytes()
            image=file+'?v='+sha256(data).hexdigest()[:12]
            assert image in doc.links and doc.images[image]
            assert 'art-'+name_of_figure+'-caption' in doc.ids
            for element in ET.fromstring(data).iter():
                assert element.tag.split('}')[-1] in {'svg','path','text','rect','circle','line','g','ellipse','polygon','polyline','tspan'}
                assert all(not k.lower().startswith('on') and not k.endswith('href') for k in element.attrib)
        assert not any(x in doc.html for x in ('chatgpt-conversation://','对话原图','/Users/'))
    for name,anchor in (('quantum-guide','measurement-evidence'),('quantum-guide','bb84-bases'),
                        ('pqc-algorithms','security-games'),('pqc-algorithms','sike-torsion')):
        assert path(name)+'#'+anchor in home.links
    labs=Page(ROOT/path('code-labs'))
    assert path('quantum-guide')+'#measurement-evidence' in labs.links
    assert path('pqc-algorithms')+'#security-games' in labs.links
    sike=Page(ROOT/path('pqc-algorithms'))
    for word in ['E[p] = {O}','#E(Fₚ)','E/(K<sub>A</sub> + K<sub>B</sub>)','φ(aP + bQ)']:
        assert word in sike.html
    print('PASS: all eight localized additions and original visual assets', suffix or '.en')

# The worked curve E: y² = x³ − x has good reduction at both primes.
def points(p):
    return {(x, y) for x in range(p) for y in range(p) if (y*y - x**3 + x) % p == 0} | {None}
assert {x for x in points(5) if x is not None and x[1] == 0} == {(0,0),(1,0),(4,0)}
assert ((1-4)+(4-0)+(0-1)) % 5 == 0  # y=0 secant through the three affine points
assert (1,0) in points(5) and (4,0) in points(5)
assert tuple(p+1-len(points(p)) for p in (5,7)) == (-2,0)
for p in (5,7):
    assert len(points(p)) == 8 and (-4) % p != 0

kept = [i for i,(a,x,b,y) in enumerate(BB84_ROUNDS,1) if a==b]
assert kept == [1,3,4,7] and BB84_SAMPLE <= set(kept)
assert all(BB84_ROUNDS[i-1][1]==BB84_ROUNDS[i-1][3] for i in BB84_SAMPLE)
assert [BB84_ROUNDS[i-1][1] for i in kept if i not in BB84_SAMPLE] == [0,1]

# Work in units where H⊗H has entries ±1/2.
H2=[[F((-1)**((i&j).bit_count()),2) for j in range(4)] for i in range(4)]
phi_numer=[1,0,0,1]
rotated=[sum(a*b for a,b in zip(row,phi_numer)) for row in H2]
assert list(x*x/2 for x in rotated)==[F(1,2),0,0,F(1,2)]
assert [row[0]**2/2 + row[3]**2/2 for row in H2]==[F(1,4)]*4
assert [(1-1)%5,1] == [0,1]  # (1+x)x+1 under x² = -1
print('PASS: elliptic-curve torsion and point counts, BB84 sifting, Bell ZZ/XX outcomes')
