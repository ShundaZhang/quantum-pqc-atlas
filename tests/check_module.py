"""Preserve bilingual deep links, SVG labels, local UI assets and standard lengths."""
from hashlib import sha256
from pathlib import Path
from html.parser import HTMLParser
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.raw=(ROOT/path).read_text(encoding='utf-8')
        self.events=[]
        self.feed(self.raw)

    def handle_starttag(self, tag, attrs):
        self.events.append((tag,dict(attrs)))

    def has(self, tag, key, value):
        return any(t==tag and a.get(key)==value for t,a in self.events)

for locale in ('','.zh'):
    detail=f'pqc-algorithms{locale}.html'
    page=Page(detail)
    home=Page(f'index{locale}.html')
    for k in ('module-lattice','mlkem-rounding','mlkem-encoding','mlkem-compare','mldsa-buckets','mldsa-rejection','mldsa-hint'):
        assert page.has('h3','id',k) and page.has('a','href','#'+k), k
    assert home.has('a','href',detail+'#module-lattice')
    for asset in ('module-lwe-equation','mlkem-kpke-exchange'):
        p=f'assets/lesson-figures/{asset}'+('' if locale else '.en')+'.svg'
        raw=(ROOT/p).read_bytes()
        url=p+'?v='+sha256(raw).hexdigest()[:12]
        assert page.has('a','href',url) and page.has('img','src',url)
        root=ET.fromstring(raw)
        for n in root.iter():
            assert n.tag.split('}')[-1] in {'svg','rect','text','path'}
            assert all(not k.startswith('on') and not k.endswith('href') for k in n.attrib)
    for asset,tag,key in [('module-math.css','link','href'),('module-math.mjs','script','src')]:
        assert page.has(tag,key,asset+'?v='+sha256((ROOT/asset).read_bytes()).hexdigest()[:12])
    for k in ('kem','dsa'):
        assert page.has('input','id','module-slider-'+k)
        assert page.has('output','for','module-slider-'+k)
    for content in ('1184','2400','1088','3309','1665','833','2496','γ₁−β','MakeHint','UseHint','4.25'):
        assert content in page.raw, content
    assert not any(x in page.raw for x in ('chatgpt-conversation://','/Users/','对话原图'))
    print(f'PASS {detail}: two source SVGs, two sliders, standard-byte fields and links')
