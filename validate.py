#!/usr/bin/env python3
"""Dependency-free checks for generated portfolio pages and discovery files."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
import argparse
import json
SOURCE_ROOT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--site-dir',type=Path,default=SOURCE_ROOT,help='Root of the generated website to validate')
args=parser.parse_args()
ROOT=args.site_dir.resolve()
DOMAIN='https://pranilshrestha.com.np'
class Page(HTMLParser):
    def __init__(self,path):
        super().__init__();self.path=path;self.refs=[];self.ids=set();self.duplicate_ids=[];self.h1=0;self.meta={};self.canonical=[];self.ld=[];self.title='';self.scripts=[];self.bad_alt=[];self.capture=None
        self.feed(path.read_text(encoding='utf-8'))
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            if a['id'] in self.ids:self.duplicate_ids.append(a['id'])
            self.ids.add(a['id'])
        if tag=='h1': self.h1+=1
        if tag=='title':self.capture='title'
        if tag=='meta' and 'content' in a:self.meta[a.get('name',a.get('property'))]=a['content']
        if tag=='link' and a.get('rel')=='canonical':self.canonical.append(a['href'])
        if tag=='script' and a.get('type')=='application/ld+json':self.capture='ld';self.ld.append('')
        if tag=='img' and not a.get('alt'):self.bad_alt.append(a.get('src'))
        if tag in ('a','link','img','script'):
            ref=a.get('href') or a.get('src')
            if ref:self.refs.append(ref)
    def handle_data(self,data):
        if self.capture=='title':self.title+=data
        elif self.capture=='ld':self.ld[-1]+=data
    def handle_endtag(self,tag):
        if tag in ('title','script'):self.capture=None
expected_projects={p['id'] for p in json.loads((SOURCE_ROOT/'json/projects.json').read_text(encoding='utf-8'))}
actual_projects={p.parent.name for p in ROOT.glob('projects/*/index.html')}
assert actual_projects==expected_projects,('Missing or stale generated projects',expected_projects-actual_projects,actual_projects-expected_projects)
paths=[ROOT/'index.html',ROOT/'archive/index.html',ROOT/'expertise/index.html',ROOT/'resume/index.html',*sorted(ROOT.glob('projects/*/index.html'))]
pages={p:Page(p) for p in paths}
titles=set();descriptions=set();canonicals=set()
for path,pg in pages.items():
    assert pg.h1==1 and not pg.duplicate_ids and not pg.bad_alt,path
    assert pg.title and pg.title not in titles,path
    titles.add(pg.title)
    desc=pg.meta.get('description');assert desc and desc not in descriptions,path
    descriptions.add(desc)
    assert 'noindex' not in pg.meta.get('robots','').lower(),path
    rel=path.parent.relative_to(ROOT)
    expected=DOMAIN+'/'+(rel.as_posix()+'/' if rel!=Path('.') else '')
    assert pg.canonical==[expected] and pg.meta.get('og:url')==expected,path
    canonicals.add(expected)
    assert pg.ld and all(json.loads(x).get('@graph') for x in pg.ld),path
    for key in ('og:title','og:description','og:image','og:image:width','og:image:height','og:image:alt','twitter:card','twitter:image'):
        assert pg.meta.get(key), (path,key)
    image_url=pg.meta['og:image']
    assert image_url.startswith(DOMAIN+'/') and (ROOT/image_url.removeprefix(DOMAIN+'/')).is_file(),path
    for ref in pg.refs:
        u=urlsplit(ref)
        if u.scheme or u.netloc:
            if not ref.startswith(DOMAIN+'/'):continue
            dst=(ROOT/unquote(u.path).lstrip('/')).resolve()
        elif u.path.startswith('/'):
            dst=(ROOT/unquote(u.path).lstrip('/')).resolve()
        else:
            dst=(path.parent/unquote(u.path)).resolve() if u.path else path
        assert dst==ROOT or ROOT in dst.parents,(path,ref,'Reference escapes site root')
        if dst.is_dir():dst=dst/'index.html'
        assert dst.exists(),(path,ref)
        if u.fragment and dst in pages:assert unquote(u.fragment) in pages[dst].ids,(path,ref)
sitemap=ET.parse(ROOT/'sitemap.xml')
ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
locs=[e.text for e in sitemap.findall('s:url/s:loc',ns)]
assert len(locs)==len(set(locs)) and set(locs)==canonicals
assert 'Sitemap: '+DOMAIN+'/sitemap.xml' in (ROOT/'robots.txt').read_text(encoding='utf-8')
assert 'Backend Engineer in Nepal' in pages[ROOT/'index.html'].title
assert 'backend engineer in nepal' in (ROOT/'index.html').read_text(encoding='utf-8').lower()
assert 'Backend Engineering Expertise in Nepal' in pages[ROOT/'expertise/index.html'].title
assert 'Pranil Shrestha CV' in pages[ROOT/'resume/index.html'].title
assert {'toolkit','backend-apis','open-source'} <= pages[ROOT/'expertise/index.html'].ids
assert {'experience','education','skills','projects'} <= pages[ROOT/'resume/index.html'].ids
assert 'java' not in [v.lower() for g in json.loads((SOURCE_ROOT/'json/expertise.json').read_text(encoding='utf-8'))['core_toolkit'] for v in g['items']]
missing=Page(ROOT/'404.html')
assert 'noindex' in missing.meta['robots'] and not missing.canonical and missing.h1==1
assert (ROOT/'.nojekyll').is_file()
assert (ROOT/'CNAME').read_text(encoding='utf-8').strip()=='pranilshrestha.com.np'
assert (ROOT/'googled0c840fa215994ec.html').read_text(encoding='utf-8').rstrip('\n')=='google-site-verification: googled0c840fa215994ec.html', 'Google Search Console verification file missing or invalid'
assert (ROOT/'img/cv/PranilShresthaCV.pdf').read_bytes().startswith(b'%PDF-')
for ref in missing.refs:
    u=urlsplit(ref)
    if u.path.startswith('/') and not u.netloc and not u.scheme:
        dest=ROOT/u.path.lstrip('/')
        if dest.is_dir():dest=dest/'index.html'
        assert dest.is_file(),ref
print(f'Passed: {len(pages)} pages, unique SEO metadata, schema JSON, crawlable local links, alt text, robots.txt and sitemap.')
