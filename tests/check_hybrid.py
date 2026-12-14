"""Verify both published lessons expose the same scope and local visual assets."""
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from build_learning import main

class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.events = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.events.append((tag, dict(attrs)))

pages = ['index.html', 'index.zh.html', 'pqc-algorithms.html', 'pqc-algorithms.zh.html']
originals = {f: (ROOT/f).read_bytes() for f in pages}
main()
assert all((ROOT/f).read_bytes() == b for f,b in originals.items()), 'non-deterministic generator output'
anchors = ['hybrid', 'hybrid-join', 'hybrid-deployments', 'hybrid-signatures', 'sike-case', 'hybrid-qday']
for suffix in ('', '.zh'):
    detail=f'pqc-algorithms{suffix}.html'
    raw=originals[detail].decode()
    events=Page(raw).events
    ids=Counter(a.get('id') for _,a in events)
    for ident in anchors:
        assert ids[ident] == 1, (detail, ident)
        assert any(tag=='a' and a.get('href')=='#'+ident for tag,a in events), (detail, ident)
    assert sum(a.get('href') == detail+'#hybrid' for _,a in Page(originals[f'index{suffix}.html'].decode()).events)==2
    hybrid=raw.split('id="hybrid"',1)[1].split('</section>',1)[0]
    for value in ('1216','1120','CECPQ2b','SIKEp434','X25519MLKEM768','id-MLDSA65-Ed25519-SHA512',
                  'rfc9954.html','rfc10024.html','rfc10042.html','rfc9370.html','rfc10073.html',
                  'https://csrc.nist.gov/pubs/ir/8545/final','φ(aP + bQ)'):
        assert value in hybrid, (detail,value)
    for key in ('hybrid-kem','hybrid-signatures'):
        file=f'assets/lesson-figures/{key}'+('' if suffix else '.en')+'.svg'
        svg=(ROOT/file).read_bytes()
        tree=ET.fromstring(svg)
        assert tree.attrib['viewBox'].split()[2] == '340'
        assert {x.tag.split('}')[-1] for x in tree.iter()} <= {'svg','line','path','rect','text','g','circle'}
        url=file+'?v='+sha256(svg).hexdigest()[:12]
        assert ids['art-'+key+'-caption']==1
        assert any(tag=='a' and a.get('href')==url for tag,a in events)
        assert any(tag=='img' and a.get('src')==url and a['alt'] for tag,a in events)
    css=next(a['href'] for tag,a in events if tag=='link' and a.get('href','').startswith('hybrid.css?'))
    assert urlsplit(css).query=='v='+sha256((ROOT/'hybrid.css').read_bytes()).hexdigest()[:12]
    assert not any(x in hybrid for x in ('chatgpt-conversation','ChatGPT','对话原图','/Users/'))
    print(f'PASS: {detail}: hybrid and SIKE links, source references, hashed SVGs, and TLS share lengths')
