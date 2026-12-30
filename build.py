#!/usr/bin/env python3
"""Build static portfolio pages from the existing JSON content. No dependencies."""
from pathlib import Path
import argparse
import json
import re
import shutil
from html import escape
from datetime import date
from struct import unpack
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent
def load(name): return json.loads((ROOT / 'json' / (name + '.json')).read_text(encoding='utf-8'))
PROJECTS = load('projects'); BY_ID = {p['id']: p for p in PROJECTS}
CASES = load('case-studies'); EXPERIENCES=load('experiences'); LINKS=load('links')
CERTS=load('certifications'); EXPERTISE=load('expertise'); RESUME=load('resume')
E=lambda s: escape(str(s),quote=True)
DOMAIN='https://pranilshrestha.com.np'
FEATURED=['vigile-ai','netgap','neurox','newsbyte']
PERSON_ID=DOMAIN+'/#person'
SITE_ID=DOMAIN+'/#website'
HOME_TITLE='Pranil Shrestha | Backend Engineer in Nepal'
HOME_DESCRIPTION='Pranil Shrestha is a backend engineer in Kathmandu, Nepal, building reliable APIs, data systems and production infrastructure with Python and JavaScript.'
# Unique page topics and copy, based on the portfolio's existing project descriptions.
PROJECT_SEO={
    'vigile-ai': ('Vigile AI: Security SaaS Backend Architecture', 'Explore Pranil Shrestha’s backend engineering case study for Vigile AI: TypeScript APIs, load-balanced services, PostgreSQL, Redis and production security.', 'Vigile AI breach-monitoring platform and security dashboard'),
    'netgap': ('Netgap: Rust Network Security Scanner', 'Netgap is a Rust network discovery and security assessment tool by Pranil Shrestha. Read about Tokio, host fingerprinting, SQLite and scan reporting.', 'Netgap desktop dashboard displaying network health and findings with illustrative demo data'),
    'neurox': ('Neurox: Classical NLP & Job Queue Architecture', 'Neurox turns study materials into draft flashcards and quizzes with Next.js, NestJS, Redis, BullMQ and Python NLP without an LLM dependency.', 'Neurox successful draft card generation and review interface'),
    'newsbyte': ('NewsByte: News Aggregation & Data Pipeline', 'NewsByte is a bilingual Nepali and English news aggregation platform using RabbitMQ, Scrapy, TF-IDF, TextRank, NestJS and PostgreSQL.', 'NewsByte automated news collection and summarization pipeline'),
    'artours': ('ArtOurs: Django Art E-commerce Platform', 'ArtOurs is a Django and Python e-commerce project by Pranil Shrestha featuring an artwork marketplace, user roles, listings and administration.', 'ArtOurs artwork marketplace interface'),
    'scrape-data': ('Share Sansar: Automated NEPSE Data Pipeline', 'A Python and Scrapy data pipeline collecting daily NEPSE share prices from Share Sansar and automating CSV snapshots with GitHub Actions.', 'Share Sansar daily NEPSE share price data collection'),
    'clarity': ('Clarity: Nutrition Platform Backend', 'Clarity is a hackathon project with a NestJS and PostgreSQL backend for scanned nutrition data and a mobile app, built by Team Clarity.', 'Clarity mobile food nutrition analysis project preview')
}
def png_size(img):
    data=(ROOT/img.removeprefix('./')).read_bytes()[:24]
    return unpack('>II',data[16:24]) if data.startswith(b'\x89PNG') else (1200,630)
def breadcrumb(items):
    return {'@type':'BreadcrumbList','itemListElement':[
        {'@type':'ListItem','position':i,'name':name,'item':DOMAIN+path}
        for i,(name,path) in enumerate(items,1)]}
def profile_schema():
    return [
        {'@type':'WebSite','@id':SITE_ID,'name':'Pranil Shrestha','url':DOMAIN+'/','inLanguage':'en','publisher':{'@id':PERSON_ID}},
        {'@type':'ProfilePage','@id':DOMAIN+'/#profile','name':HOME_TITLE,'description':HOME_DESCRIPTION,'url':DOMAIN+'/','isPartOf':{'@id':SITE_ID},'mainEntity':{'@id':PERSON_ID},'inLanguage':'en'},
        {'@type':'Person','@id':PERSON_ID,'name':'Pranil Shrestha','jobTitle':'Backend Engineer','url':DOMAIN+'/','description':HOME_DESCRIPTION,
         'address':{'@type':'PostalAddress','addressLocality':'Kathmandu','addressCountry':'NP'},
         'sameAs':['https://github.com/fuunshi','https://www.linkedin.com/in/pranil-shrestha'],
         'knowsAbout':['Backend engineering','Python','JavaScript','TypeScript','API development','Node.js','PostgreSQL','Redis','Docker','AWS','Application security','Distributed systems','NestJS','Go','Rust','Infrastructure automation']}
    ]

def a(url,text,cls='',other=''):
    return f'<a href="{E(url)}"'+(f' class="{E(cls)}"' if cls else '')+(f' {other}' if other else '')+f'>{text}</a>'
def asset(path,prefix): return prefix + path.removeprefix('./')
def tags(tags,limit=None): return '<ul class="tag-list" aria-label="Technologies">'+''.join(f'<li>{E(t)}</li>' for t in tags[:limit])+'</ul>'
def description(text): return E(text.lstrip('→ ▹• '))
def link_for(p,prefix): return prefix+'projects/'+p['id']+'/'
def ext(url,text,cls='small-link'): return a(url,text,cls,'target="_blank" rel="noopener noreferrer"')
def project_links(p,prefix,case=True,screenshots=False):
    links=[a(link_for(p,prefix),E(p['title'])+' case study →' if p['id'] in CASES else E(p['title'])+' details →','small-link')] if case else []
    if screenshots:links.append(a('#screenshots','View screenshots ↓','small-link'))
    for key,label in [('codeLink','GitHub ↗'),('demoLink','Live site ↗')]:
        if p.get(key):links.append(ext(p[key],label,'muted-link'))
    return '<div class="card-links">'+''.join(links)+'</div>'
def photo(p,prefix,cls='',lazy=True,index=0):
    img=p['images'][index]
    # preserve the actual project screenshots, provide intrinsic dimensions
    w,h=png_size(img)
    optimized=str(Path(img.removeprefix("./")).with_suffix(".webp"))
    display=optimized if (ROOT/optimized).exists() else img
    alt=p.get("imageMeta",{}).get(img,{}).get("alt") or PROJECT_SEO.get(p["id"], ("", "", p["title"]+" project preview"))[2]
    return f'<img src="{E(asset(display,prefix))}" alt="{E(alt)}" width="{w}" height="{h}"'+(' loading="lazy"' if lazy else '')+' decoding="async"'+(f' class="{cls}"' if cls else '')+'>'
def screenshot_gallery(p,prefix):
    figures=[]
    for i,img in enumerate(p['images']):
        caption=p.get('imageMeta',{}).get(img,{}).get('caption',p['title']+' — project preview')
        figures.append(f'<figure class="figure">{photo(p,prefix,index=i)}<figcaption>{E(caption)}</figcaption></figure>')
    label="Product screenshots" if len(figures)>1 else "Product screenshot"
    return f'<section id="screenshots" class="screenshot-gallery" aria-label="{label}"><h3>{label}</h3>'+''.join(figures)+'</section>'
def card_note(p):
    return f'<span class="card-media-note">{E(p["cardImageNote"])}</span>' if p.get('cardImageNote') else ''
def header(prefix,path="/"):
    home=prefix or './'
    return f'''<a class="skip-link" href="#main">Skip to content</a><header class="header"><nav class="wrap nav" aria-label="Main navigation">
    {a(home,'<span class="monogram" aria-hidden="true">PS</span><span>Pranil Shrestha</span>','brand')}
    <button class="nav-toggle" aria-expanded="false" aria-controls="navigation" type="button">Menu</button>
    <div class="nav-links" id="navigation">
      {a(home+'#projects','Work')}{a(home+'#experiences','Experience')}{a(prefix+'expertise/','Expertise',other='aria-current="page"' if path=='/expertise/' else '')}{ext('https://blog.pranilshrestha.com.np/','Blog ↗','')}{a(home+'#contact','Contact')}{a(prefix+'resume/','Résumé','nav-resume','aria-current="page"' if path=='/resume/' else '')}
    </div></nav></header>'''
def footer(prefix):
    social=''.join(ext(l['url'],E(l['name'])+(' ↗' if l['url'].startswith('http') else ''),'') for l in LINKS)
    return f'<footer class="footer"><div class="wrap footer-grid"><span>© {date.today().year} Pranil Shrestha</span><div class="social-links" aria-label="Social links">{social}</div></div></footer>'
def document(title,desc,path,prefix,main,*,image='assets/og-image.png',image_alt='Pranil Shrestha — Backend Engineer in Nepal',schema=None):
    canonical=DOMAIN+path
    image_path=image.removeprefix('./')
    social_image=DOMAIN+'/'+image_path
    w,h=png_size(image_path)
    graph=json.dumps({'@context':'https://schema.org','@graph':schema},ensure_ascii=False).replace('<','\\u003c') if schema else ''
    structured=f'<script type="application/ld+json">{graph}</script>' if graph else ''
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#101417">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><meta name="robots" content="index, follow, max-image-preview:large"><link rel="canonical" href="{E(canonical)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Pranil Shrestha"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{E(canonical)}"><meta property="og:image" content="{E(social_image)}"><meta property="og:image:width" content="{w}"><meta property="og:image:height" content="{h}"><meta property="og:image:alt" content="{E(image_alt)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{E(social_image)}"><meta name="twitter:image:alt" content="{E(image_alt)}">
<link rel="icon" href="{prefix}favicon.ico"><link rel="stylesheet" href="{prefix}css/style.css"><script src="{prefix}library/navigation.js" defer></script>
{structured}
<noscript><style>.print-button{{display:none}}@media(max-width:760px){{.header{{position:static}}.nav{{height:auto;padding:12px 0}}.nav-toggle{{display:none}}.nav-links{{display:flex;position:static;flex-flow:row wrap;box-shadow:none;border:0;padding:0;width:100%;background:none;gap:9px}}.nav-links a{{padding:4px 6px}}}}</style></noscript>
</head><body>{header(prefix,path)}{main}{footer(prefix)}</body></html>'''
def experience(x,primary=False):
    company=ext(x['href'],E(x['compName']),'company') if x.get('href') else f'<span class="company">{E(x["compName"])}</span>'
    logo=''
    if x.get('logo'):
        w,h=png_size(x['logo'])
        logo=ext(x['href'],f'<span class="logo-badge"><img src="{E(asset(x["logo"],""))}" alt="{E(x["compName"])} logo" width="{w}" height="{h}" loading="lazy" decoding="async"></span>','') if x.get('href') else ''
    return f'<article class="experience{" primary" if primary else ""}"><div class="experience-meta"><span class="date">{E(x["from"])} — {E(x["to"])}</span>{logo}</div><div><h3>{E(x["title"])}</h3>{company}<ul>{"".join("<li>"+description(v)+"</li>" for v in x["description"])}</ul></div></article>'
def section_head(title,subtitle='',right=''):
    return f'<div class="section-heading"><div><h2>{title}</h2>'+ (f'<p>{subtitle}</p>' if subtitle else '')+f'</div>{right}</div>'
def hero():
    return '''<section class="hero" id="hero"><div class="wrap hero-grid">
<div><h1 class="hero-identity eyebrow">Pranil Shrestha · Backend engineer in Nepal</h1><p class="hero-headline hero-tagline">I build backend systems that <em>hold up.</em></p>
<p class="hero-copy">Based in Kathmandu, Nepal. I design, build and operate reliable APIs, data systems and production infrastructure. My main languages are Python and JavaScript/TypeScript.</p>
<div class="actions"><a class="btn btn-primary" href="#projects">Explore my work &rarr;</a><a class="btn btn-secondary" href="#contact">Get in touch</a><a class="btn btn-secondary" href="resume/">View résumé &rarr;</a></div></div>
<figure class="hero-panel architecture-panel" aria-labelledby="architecture-figure-caption">
<figcaption class="panel-top" id="architecture-figure-caption"><span>How I approach backend systems</span><span class="diagram-label">Illustrative architecture</span></figcaption>
<div class="architecture-grid">
<div class="arch-node arch-entry"><strong>Client requests</strong><small>Web apps &amp; integrations</small></div>
<div class="arch-wire" aria-hidden="true"></div>
<div class="arch-node"><strong>Load balancer</strong><small>Traffic routing &amp; distribution</small></div>
<div class="arch-wire" aria-hidden="true"></div>
<div class="arch-node arch-api"><strong>Application services</strong><small>API contracts · Business logic · Authentication</small></div>
<div class="arch-fork" aria-hidden="true"></div>
<div class="arch-branch"><div class="arch-node arch-dependency"><strong>Database</strong><small>Persistent data</small></div></div>
<div class="arch-branch"><div class="arch-node arch-dependency"><strong>Cache</strong><small>Redis · fast reads</small></div></div>
<div class="arch-branch"><div class="arch-node arch-dependency"><strong>Message broker</strong><small>Events &amp; jobs</small></div><div class="arch-wire" aria-hidden="true"></div><div class="arch-node arch-worker"><strong>Background workers</strong><small>Async processing</small></div></div>
</div>
<div class="arch-footer"><strong>Cross-cutting practices</strong><div class="arch-practices"><span><b>Security</b><small>Auth · remediation</small></span><span><b>Reliability</b><small>Failure handling</small></span><span><b>Deployment</b><small>Repeatable releases</small></span></div><p>An example of separating request handling, storage, caching and background processing; components vary by system.</p></div>
</figure>
</div><div class="proof-strip"><div class="wrap proof-grid">
<div class="proof-item"><strong>Production ownership</strong><p>Architecture, releases and live-system operations.</p></div>
<div class="proof-item"><strong>Scalable system design</strong><p>Load balancing, asynchronous workloads and data infrastructure.</p></div>
<div class="proof-item"><strong>Security-conscious delivery</strong><p>Authentication, secure coding and VAPT remediation.</p></div>
</div></div></section>'''
def homepage():
    p=BY_ID['vigile-ai']
    featured=f'''<article class="featured-card"><div class="featured-copy"><p class="project-kicker">{E(CASES[p["id"]]["category"])}</p><h3>{E(p["title"])}</h3><p>Primary backend engineering and production operations for a breach-data monitoring platform. Designing the application tier, background processing, authentication and infrastructure.</p>{tags(p['tags'])}{project_links(p,'')}</div><a href="{link_for(p,'')}" class="featured-visual" aria-label="Read Vigile AI case study">{photo(p,'',lazy=False)}</a></article>'''
    small=[]
    for id in FEATURED[1:]:
        p=BY_ID[id]
        media_label='Read '+p['title']+' case study'+(' — '+p['cardImageNote'] if p.get('cardImageNote') else '')
        small.append(f'''<article class="project-card"><a class="card-media" href="{link_for(p,'')}" aria-label="{E(media_label)}">{photo(p,'')}{card_note(p)}</a><div class="card-body"><p class="project-kicker">{E(CASES[id]['category'])}</p><h3>{E(p['title'])}</h3><p>{E(p['description'])}</p>{tags(p['tags'],5)}{project_links(p,'')}</div></article>''')
    exp=''.join(experience(x,i==0) for i,x in enumerate(EXPERIENCES[:4]))
    rest=''.join(experience(x) for x in EXPERIENCES[4:])
    caps=''.join(f'<article class="capability-card"><h3>{a("expertise/#"+c["id"],E(c["title"])+' <span aria-hidden="true">→</span>')}</h3><p>{E(c["summary"])}</p></article>' for c in EXPERTISE['capabilities'])
    core=tags(['Python','JavaScript / TypeScript','Go','Rust','PostgreSQL','Redis','Docker','AWS'])
    cert=CERTS[0]
    main=f'''<main id="main">{hero()}
<section class="section" id="projects"><div class="wrap">{section_head('Selected work','Backend engineering case studies covering API architecture, system security, data pipelines and production infrastructure.',a('archive/','All projects →','small-link'))}{featured}<div class="project-grid">{"".join(small)}</div></div></section>
<section class="section" id="experiences"><div class="wrap">{section_head('Professional experience','Building and operating software from development through production.',a('resume/','View full résumé →','small-link'))}<div class="experience-list">{exp}</div><details class="more-experience"><summary>Earlier experience</summary>{rest}</details></div></section>
<section class="section" id="skills"><div class="wrap">{section_head('What I can help with','From the first API design to deploying and maintaining a production application.',a('expertise/','Explore backend expertise →','small-link'))}<div class="capability-grid">{caps}</div><div class="stack-summary"><div><h3>Core engineering toolkit</h3><p>Primary languages and selected systems tools. Explore my technical expertise for frameworks and the broader toolkit.</p></div>{core}{a('expertise/#toolkit','Full tools & skills →','small-link')}</div></div></section>
<section class="section" id="about"><div class="wrap about-grid"><div class="about-copy"><h2>About me</h2><p>I'm a software engineer from Nepal specializing in backend development. Based in Kathmandu, my work combines server-side engineering and production operations. I like systems that are boring to operate: predictable deploys, clear failure modes and data you can trust.</p><p>Working close to security shapes my approach. I tend to ask how a system fails before I ask how it ships, and I write for the engineer who reads the code next.</p><p>Outside client work, I build tools from end to end, explore systems programming, and experiment with classical NLP and network security.</p><p><a class="small-link" href="https://github.com/fuunshi" target="_blank" rel="noopener noreferrer">Explore my GitHub ↗</a></p></div><aside class="aside"><div class="aside-block"><h3>Technical writing</h3><p>Engineering notes on secure software, data and backend systems.</p>{ext('https://blog.pranilshrestha.com.np/exploring-secure-hash-functions-a-guide-for-developers-and-security-enthusiasts','Exploring secure hash functions ↗')}<div class="aside-links">{ext('https://blog.pranilshrestha.com.np/','All articles ↗')}</div></div><div class="aside-block" id="certifications"><h3>Credentials</h3><p>Basic Problem Solving · HackerRank</p>{a(asset(cert['imgURL'],''),'View certificate ↗','small-link','target="_blank" rel="noopener"')}</div></aside></div></section>
<section class="contact" id="contact"><div class="wrap"><h2>Let's build something reliable.</h2><p>Interested in backend engineering, infrastructure, security-conscious systems or a technically challenging project? I'd love to hear from you.</p><div class="actions">{a('mailto:mail@pranilshrestha.com.np','Send an email &rarr;','btn btn-primary')}{ext('https://www.linkedin.com/in/pranil-shrestha','LinkedIn ↗','btn btn-secondary')}</div></div></section>
</main>'''
    return document(HOME_TITLE,HOME_DESCRIPTION,'/','',main,schema=profile_schema())
def archive():
    rows=[]
    for p in sorted(PROJECTS,key=lambda p:p['year'],reverse=True):
        rows.append(f'''<article class="archive-row"><span class="date">{E(p["year"])}</span><div><h3>{a(link_for(p,"../"),E(p["title"]))}</h3><p>{E(p["description"])}</p></div>{tags(p["tags"],6)}<div class="archive-links">{a(link_for(p,"../"),"Case study →" if p["id"] in CASES else "Details →","small-link")}{ext(p["codeLink"],"Code ↗","muted-link") if p.get("codeLink") else ""}{ext(p["demoLink"],"Live ↗","muted-link") if p.get("demoLink") else ""}</div></article>''')
    main=f'''<main id="main"><section class="page-hero"><div class="wrap"><nav class="breadcrumb" aria-label="Breadcrumb">{a('../','Home')} <span aria-hidden="true">/</span><span aria-current="page">Project archive</span></nav><h1 class="page-title">Project archive</h1><p class="page-deck">Professional projects, side projects, experiments and hackathons.</p></div></section><section class="section"><div class="wrap"><div class="archive-list">{"".join(rows)}</div></div></section></main>'''
    schema=[{'@type':'CollectionPage','url':DOMAIN+'/archive/','name':'Backend & software engineering projects','isPartOf':{'@id':SITE_ID},'about':{'@id':PERSON_ID},'inLanguage':'en','mainEntity':{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i,'name':p['title'],'url':DOMAIN+'/projects/'+p['id']+'/'} for i,p in enumerate(sorted(PROJECTS,key=lambda p:p['year'],reverse=True),1)]}},breadcrumb([('Home','/'),('Project archive','/archive/')])]
    return document('Backend & Software Engineering Projects | Pranil Shrestha','Explore backend, security, data pipeline and software engineering projects by Pranil Shrestha, a backend engineer in Kathmandu, Nepal.','/archive/','../',main,schema=schema)
def case_page(p):
    id=p['id']; c=CASES.get(id); prefix='../../'
    crumbs=f'<nav class="breadcrumb" aria-label="Breadcrumb">{a(prefix,"Home")} <span aria-hidden="true">/</span>{a(prefix+"archive/","Project archive")} <span aria-hidden="true">/</span><span aria-current="page">{E(p["title"])}</span></nav>'
    # preserve detailed original text for archive projects
    if not c:
        content=f'''<main id="main"><section class="page-hero"><div class="wrap">{crumbs}<p class="eyebrow">{E(p["subheader"])}</p><h1 class="page-title">{E(p["title"])}</h1><p class="page-deck">{E(p["description"])}</p>{project_links(p,prefix,False)}</div></section><section class="section"><div class="wrap case-shell case-main">{tags(p["tags"])}<figure class="figure">{photo(p,prefix,lazy=False)}</figure><section style="margin-top:30px"><h2>Project overview</h2><p>{E(p["fullDescription"])}</p></section></div></section></main>'''
    else:
        block=[]
        for idx,(label,details) in enumerate(c['architecture']):
            if idx:block.append('<span class="flow-arrow" aria-hidden="true">→</span>')
            block.append(f'<div class="flow-step"><strong>{E(label)}</strong><span>{E(details)}</span></div>')
        arch=f'<div class="case-architecture"><div class="flow" role="group" aria-label="Conceptual architecture">{"".join(block)}</div></div>'
        bullet=lambda arr:'<ul>'+''.join(f'<li>{E(v)}</li>' for v in arr)+'</ul>'
        metadata=[('Role',c['role'])]+([('Organization',p['madeAt'])] if p.get('madeAt') else [])+[('Year',p['year'])]
        hero_info=''.join(f'<div class="info-pair"><small>{E(k)}</small><strong>{E(v)}</strong></div>' for k,v in metadata)
        content=f'''<main id="main"><section class="page-hero"><div class="wrap">{crumbs}<p class="eyebrow">{E(c["category"])}</p><h1 class="page-title">{E(p["title"])}</h1><p class="page-deck">{E(c["headline"])}</p><div class="hero-info">{hero_info}</div>{project_links(p,prefix,False,screenshots=True)}</div></section>
<section class="section"><div class="wrap case-layout"><article class="case-main"><section id="context"><h2>Context</h2><p>{E(c["context"])}</p></section><section id="contributions"><h2>What I built</h2>{bullet(c["contributions"])}</section><section id="architecture"><h2>Architecture</h2>{arch}<p class="case-note">{E(c["note"])}</p></section><section id="tradeoffs"><h2>Engineering trade-offs</h2>{bullet(c["tradeoffs"])}</section><section id="outcome"><h2>Outcome</h2><p>{E(c["outcome"])}</p>{screenshot_gallery(p,prefix)}</section><div class="backlinks">{a(prefix+"#projects","← Back to selected work","small-link")}{a(prefix+"archive/","All projects →","small-link")}{a(prefix+"expertise/","Backend engineering expertise →","small-link")}</div></article><aside class="case-sidebar"><h3>In this case study</h3><nav aria-label="Case study sections">{''.join(a("#"+slug,label) for slug,label in [("context","Context"),("contributions","What I built"),("architecture","Architecture"),("tradeoffs","Trade-offs"),("outcome","Outcome"),("screenshots","Screenshots")])}</nav><h3>Technology</h3>{tags(p["tags"])}<div class="case-note">High-level engineering case study</div></aside></div></section></main>'''
    title,desc,alt=PROJECT_SEO.get(id,(p['title'],p['description'],p['title']+' project preview'))
    url='/projects/'+id+'/'
    schema=[{'@type':'WebPage','url':DOMAIN+url,'name':title,'description':desc,'isPartOf':{'@id':SITE_ID},'inLanguage':'en','about':{'@type':'CreativeWork','name':p['title'],'description':p['description'],'url':DOMAIN+url,'image':DOMAIN+'/'+p['images'][0].removeprefix('./')},'mentions':{'@id':PERSON_ID}},breadcrumb([('Home','/'),('Project archive','/archive/'),(p['title'],url)])]
    return document(title+' | Pranil Shrestha',desc,url,prefix,content,image=p['images'][0],image_alt=alt,schema=schema)
def secondary_schema(path,title,desc,crumb):
    return [{'@type':'WebPage','@id':DOMAIN+path+'#page','url':DOMAIN+path,'name':title,'description':desc,
             'isPartOf':{'@id':SITE_ID},'inLanguage':'en','about':{'@id':PERSON_ID}},
            breadcrumb([('Home','/'),(crumb,path)])]

def simple_crumb(label):
    return f'<nav class="breadcrumb" aria-label="Breadcrumb">{a("../","Home")} <span aria-hidden="true">/</span><span aria-current="page">{E(label)}</span></nav>'

def expertise_page():
    title='Backend Engineering Expertise in Nepal | Pranil Shrestha'
    desc='Explore Pranil Shrestha’s backend engineering expertise in API design, data systems, Python, JavaScript/TypeScript, infrastructure and application security.'
    prefix='../'
    cards=[]
    for c in EXPERTISE['capabilities']:
        refs=[a(link_for(BY_ID[i],prefix),E(BY_ID[i]['title'])+' →','small-link') for i in c['projects']]
        refs.extend(ext(r['url'],E(r['name'])+' ↗') for r in c.get('repos',[]))
        cards.append(f'''<article class="capability-detail" id="{E(c["id"])}">
          <h2>{E(c["title"])}</h2><p>{E(c["detail"])}</p>
          <ul>{''.join(f'<li>{E(x)}</li>' for x in c["work"])}</ul>
          {tags(c['stack'])}<div class="evidence-row"><span>Related work</span><div>{''.join(refs)}</div></div>
        </article>''')
    def toolkit(groups):
        return ''.join(f'<article class="toolkit-group"><h3>{E(g["title"])}</h3><p>{E(" · ".join(g["items"]))}</p></article>' for g in groups)
    repo_cards=[]
    for r in EXPERTISE['open_source']:
        project_id=r.get('project_id')
        detail=a(link_for(BY_ID[project_id],prefix),"Read case study →","small-link") if project_id else ''
        repo_cards.append(f'''<article class="repo-card"><div class="repo-card-content"><h3>{E(r["title"])}</h3><p>{E(r["description"])}</p>{tags(r['tags'])}</div><div class="repo-card-actions">{detail}{ext(r["url"],"View repository ↗","small-link")}</div></article>''')
    repos=''.join(repo_cards)
    main=f'''<main id="main" class="expertise-page">
      <section class="page-hero"><div class="wrap">{simple_crumb("Backend expertise")}<p class="eyebrow">Technical expertise</p><h1 class="page-title">Backend engineering expertise</h1><p class="page-deck">I'm a backend engineer based in Kathmandu, Nepal. I design and operate APIs, data workflows and production systems. Python and JavaScript/TypeScript are my main languages; I choose the tools that fit the system.</p><div class="actions">{a("#capabilities","Explore capabilities ↓","btn btn-primary")}{a("../resume/","View résumé →","btn btn-secondary")}{a("../#contact","Get in touch","btn btn-secondary")}</div></div></section>
      <section class="section" id="capabilities"><div class="wrap">{section_head("How I can help","Practical engineering capabilities, with links to the projects that demonstrate them.")}<div class="capability-details-grid">{''.join(cards)}</div></div></section>
      <section class="section" id="toolkit"><div class="wrap">{section_head("Tools & skills","My core backend stack and complementary tools, grouped by how I use them.")}<div class="toolkit-grid">{toolkit(EXPERTISE['core_toolkit'])}</div><div class="supporting-heading"><h3>Additional tools &amp; capabilities</h3><p>Supporting knowledge for projects that need a broader web stack or specialized tooling.</p></div><div class="toolkit-grid additional-toolkit">{toolkit(EXPERTISE['additional_toolkit'])}</div></div></section>
      <section class="section" id="open-source"><div class="wrap">{section_head("Open-source engineering","",ext("https://github.com/fuunshi","GitHub profile ↗"))}<div class="repo-grid">{repos}</div></div></section>
      <section class="contact"><div class="wrap"><h2>Have an engineering problem to solve?</h2><p>Let's discuss the system, the trade-offs and the right approach.</p><div class="actions">{a("mailto:mail@pranilshrestha.com.np","Send an email →","btn btn-primary")}{a("../#projects","View selected work","btn btn-secondary")}</div></div></section>
    </main>'''
    return document(title,desc,'/expertise/',prefix,main,schema=secondary_schema('/expertise/',title,desc,'Backend expertise'))

def resume_page():
    title='Pranil Shrestha CV | Backend Engineer in Nepal'
    desc='Read the résumé of Pranil Shrestha, backend engineer in Nepal: professional experience, production systems, technical skills, projects and education.'
    prefix='../'
    def employment(x):
        company=ext(x['href'],E(x['compName']),'') if x.get('href') else E(x['compName'])
        return f'''<article class="resume-job"><div class="resume-job-heading"><div><h3>{E(x['title'])}</h3><p>{company}</p></div><span class="resume-period">{E(x['from'])} – {E(x['to'])}</span></div><ul>{''.join('<li>'+description(v)+'</li>' for v in x['description'])}</ul></article>'''
    jobs=''.join(employment(x) for x in EXPERIENCES)
    skills=''.join(f'<div class="resume-skill-row"><strong>{E(g["title"])}</strong><p>{E(" · ".join(g["items"]))}</p></div>' for g in RESUME['core_skills'])
    projects=''.join(f'''<article class="resume-project"><div class="resume-job-heading"><h3>{a(link_for(BY_ID[r["id"]],prefix),E(BY_ID[r["id"]]["title"])+" →")}</h3><span class="resume-period">{E(BY_ID[r["id"]]["year"])}</span></div><p>{E(r["summary"])}</p>{ext(BY_ID[r["id"]]["codeLink"],"Source code ↗","small-link") if BY_ID[r["id"]].get("codeLink") else ""}</article>''' for r in RESUME['projects'])
    education=''.join(f'''<article class="resume-project"><div class="resume-job-heading"><h3>{E(r["degree"])}</h3><span class="resume-period">{E(r["period"])}</span></div><p>{E(r["institution"])}</p></article>''' for r in RESUME['education'])
    awards=''.join(f'''<article class="resume-project"><div class="resume-job-heading"><h3>{E(r["title"])}</h3><span class="resume-period">{E(r["period"])}</span></div><p>{E(r["institution"])}</p></article>''' for r in RESUME['awards'])
    langs=''.join(f'<li>{E(x)}</li>' for x in RESUME['languages'])
    main=f'''<main id="main" class="resume-page">
      <section class="page-hero resume-hero"><div class="wrap">{simple_crumb("Résumé")}<p class="eyebrow">Professional résumé</p><h1 class="page-title">{E(RESUME["name"])}</h1><p class="page-deck">{E(RESUME["headline"])}</p><p class="resume-location">{E(RESUME['location'])}</p><div class="resume-contact-links">{a("mailto:mail@pranilshrestha.com.np","Email")}{ext("https://github.com/fuunshi","GitHub ↗","")}{ext("https://www.linkedin.com/in/pranil-shrestha","LinkedIn ↗","")}{a("../","Portfolio")}</div><div class="actions resume-actions">{a("../img/cv/PranilShresthaCV.pdf","Download PDF ↓","btn btn-primary","download") }<button class="btn btn-secondary print-button" type="button" data-print>Print résumé</button>{a("../expertise/","Technical expertise →","btn btn-secondary")}</div></div></section>
      <section class="section resume-content"><div class="wrap resume-layout">
        <article class="resume-body">
          <section class="resume-section" id="summary"><h2>Profile</h2><p>{E(RESUME['summary'])}</p></section>
          <section class="resume-section" id="experience"><h2>Professional experience</h2><div class="resume-jobs">{jobs}</div></section>
          <section class="resume-section" id="projects"><h2>Selected projects</h2>{projects}{a("../archive/","Full project archive →","small-link")}</section>
          <section class="resume-section" id="education"><h2>Education</h2>{education}</section>
        </article>
        <aside class="resume-sidebar">
          <section class="resume-side-section" id="skills"><h2>Technical skills</h2>{skills}{a("../expertise/#toolkit","Complete toolkit →","small-link")}</section>
          <section class="resume-side-section" id="awards"><h2>Awards</h2>{awards}</section>
          <section class="resume-side-section" id="languages"><h2>Languages</h2><ul>{langs}</ul></section>
        </aside>
      </div></section></main>'''
    return document(title,desc,'/resume/',prefix,main,schema=secondary_schema('/resume/',title,desc,'Résumé'))

def not_found():
    main=f'''<main id="main"><section class="page-hero not-found"><div class="wrap"><p class="eyebrow">Page not found · 404</p><h1 class="page-title">This page has moved or doesn't exist.</h1><p class="page-deck">Return to the portfolio or explore the project archive.</p><div class="actions">{a('/', 'Back to homepage →', 'btn btn-primary')}{a('/archive/', 'Browse projects', 'btn btn-secondary')}</div></div></section></main>'''
    # Exclude 404s from indexing and avoid advertising an unrelated canonical.
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, follow"><title>Page not found | Pranil Shrestha</title><link rel="icon" href="/favicon.ico"><link rel="stylesheet" href="/css/style.css"><script src="/library/navigation.js" defer></script><noscript><style>@media(max-width:760px){{.nav-toggle{{display:none}}.nav-links{{display:flex;position:static;flex-flow:row wrap;width:100%;box-shadow:none;border:0}}.nav{{height:auto;flex-wrap:wrap}}}}</style></noscript></head><body>{header('/')}{main}{footer('/') }</body></html>'''

# Assets are read from the source tree. Rendered files are written to the chosen
# output directory, so CI never republishes stale pages already in the repository.
SITE_ROOT=ROOT
PUBLIC_DIRS=('assets','css','img','library')
PUBLIC_FILES=('CNAME','favicon.ico')

def validate_project_ids():
    ids=[p['id'] for p in PROJECTS]
    if len(ids)!=len(set(ids)):
        raise ValueError('Project IDs must be unique in json/projects.json')
    for project_id in ids:
        if not isinstance(project_id,str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',project_id):
            raise ValueError(f'Invalid project ID: {project_id!r}; use a lowercase URL slug')
    if set(FEATURED)-set(ids):
        raise ValueError(f'Missing featured projects: {sorted(set(FEATURED)-set(ids))}')

def prepare_output(output):
    output=Path(output).resolve()
    if output==ROOT:
        return output
    if any(output==ROOT/name or (ROOT/name) in output.parents for name in (*PUBLIC_DIRS,'json','projects','archive','expertise','resume','.github')):
        raise ValueError('Choose an output directory outside the site source folders')
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError(f'Output directory must be new or empty: {output}')
    output.mkdir(parents=True,exist_ok=True)
    for name in PUBLIC_DIRS:
        source=ROOT/name
        if source.is_symlink() or any(p.is_symlink() for p in source.rglob('*')):
            raise ValueError(f'Symbolic links are not supported in public assets: {name}')
        shutil.copytree(source,output/name,ignore=shutil.ignore_patterns('.*','__pycache__','*.pyc'))
    for name in PUBLIC_FILES:
        source=ROOT/name
        if source.is_symlink():
            raise ValueError(f'Symbolic links are not supported: {name}')
        shutil.copy2(source,output/name)
    return output

def write(path,data):
    p=SITE_ROOT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(data,encoding='utf-8')

def build_site(output):
    global SITE_ROOT
    validate_project_ids()
    SITE_ROOT=prepare_output(output)
    write('index.html',homepage());write('archive/index.html',archive());write('expertise/index.html',expertise_page());write('resume/index.html',resume_page())
    for p in PROJECTS:write('projects/'+p['id']+'/index.html',case_page(p))
    paths=['/','/archive/','/expertise/','/resume/']+['/projects/'+p['id']+'/' for p in PROJECTS]
    sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>'+xml_escape(DOMAIN+path)+'</loc></url>\n' for path in paths)+'</urlset>\n'
    write('404.html',not_found());write('.nojekyll','')
    write('sitemap.xml',sitemap)
    write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+DOMAIN+'/sitemap.xml\n')
    print(f'Built homepage, expertise, résumé, archive, {len(PROJECTS)} project pages and SEO discovery files in {SITE_ROOT}.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT,help='Directory to write the static site; a separate output must be new or empty')
    args=parser.parse_args()
    build_site(args.output)
