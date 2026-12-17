#!/usr/bin/env python3
"""Builds the German, French and Arabic versions of pages from the English source.
English text is looked up unit by unit in i18n/<lang>.json. A page is built in a language
only when every unit on it has a translation, so the language toggle never offers a half done page.
Run after the English pages are final:  python3 build_i18n.py"""
import json,os,re,sys,glob
sys.path.insert(0,'i18n')
from units import units,key,norm,has_letters,ATTRS
from bs4 import BeautifulSoup,NavigableString,Tag
BASE='https://westernlegal.co.uk'
LANGS={'de':('Deutsch','ltr'),'fr':('Français','ltr'),'ar':('العربية','rtl')}
NOTE={'de':'Diese Seite ist eine Übersetzung. Maßgeblich ist die englische Fassung.','fr':'Cette page est une traduction. La version anglaise fait foi.','ar':'هذه الصفحة ترجمة، والنص الإنجليزي هو المعتمد.'}
HOME={'de':'/de','ar':'/ar','fr':'/'}                      # language home pages that already exist
JS_TR={'de':{"'Show fewer'":"'Weniger anzeigen'","'Show all '+rows.length+' areas'":"'Alle '+rows.length+' Bereiche anzeigen'","' area'":"' Bereich'","' areas'":"' Bereiche'","' found'":"' gefunden'"},
 'fr':{"'Show fewer'":"'Afficher moins'","'Show all '+rows.length+' areas'":"'Afficher les '+rows.length+' domaines'","' area'":"' domaine'","' areas'":"' domaines'","' found'":"' trouvé(s)'"},
 'ar':{"'Show fewer'":"'عرض أقل'","'Show all '+rows.length+' areas'":"'اعرضوا المجالات كلها ('+rows.length+')'","' area'":"' مجال'","' areas'":"' مجالات'","' found'":"' نتيجة'"}}
KEEP=re.compile(r'^(Leave this empty|sp@westernlegal\.co\.uk|WhatsApp \+44 7822 014 066|Western Legal(<span class="fg-n">\d+</span>)?|Law Society Find a Solicitor|WhatsApp|Email)$')
REVIEW=re.compile(r'^<i aria-label="5 stars">★★★★★</i> "')   # client reviews stay in the client's own words
PAGES=json.load(open('i18n/pages.json'))                    # slugs offered for translation
D={l:json.load(open(f'i18n/{l}.json')) for l in LANGS}
OUT=lambda slug:'home' if slug=='index' else slug          # the homepage is /de/home, since /de already exists
ENP=lambda slug:'' if slug=='index' else slug
def strip_markers(s):
    s=re.sub(r'<!--i18n-->.*?<!--/i18n-->','',s,flags=re.S)
    return s
def missing(soup,lang):
    m=[]
    for u in units(soup):
        k=key(u)
        if not has_letters(k) or KEEP.match(k) or REVIEW.match(k): continue
        if k not in D[lang]: m.append(k)
    return m
def toggle(slug,cur,have):
    items=[]
    for l,(name,_) in [('en',('English','ltr'))]+list(LANGS.items()):
        if l!='en' and l not in have: continue
        href=('/'+ENP(slug)) if l=='en' else f'/{l}/{OUT(slug)}'
        short={'en':'EN','de':'DE','fr':'FR','ar':'ع'}[l]; lab=f'<span class="lf">{name}</span><span class="ls">{short}</span>'
        items.append(f'<b lang="{l}">{lab}</b>' if l==cur else f'<a href="{href}" hreflang="{l}" lang="{l}" aria-label="{name}">{lab}</a>')
    return '<!--i18n--><div class="langsw" data-i18n="skip">'+''.join(items)+'</div><!--/i18n-->'
def alternates(slug,have):
    out=[f'<link rel="alternate" hreflang="en" href="{BASE}/{ENP(slug)}">',f'<link rel="alternate" hreflang="x-default" href="{BASE}/{ENP(slug)}">']
    out+=[f'<link rel="alternate" hreflang="{l}" href="{BASE}/{l}/{OUT(slug)}">' for l in have]
    return '<!--i18n-->'+''.join(out)+'<!--/i18n-->'
def place(s,slug,cur,have):
    s=s.replace('</head>',alternates(slug,have)+'</head>',1)
    return re.sub(r'(<a class="brand"[^>]*>.*?</a>)',lambda m:m.group(1)+toggle(slug,cur,have),s,count=1,flags=re.S)
def translate(src,slug,lang,have,built):
    d=D[lang]; swiss=slug.startswith('swiss')
    fix=(lambda t:t.replace('ß','ss').replace('keine MwSt.','keine MWST').replace('Keine MwSt.','Keine MWST')) if (lang=='de' and swiss) else (lambda t:t)
    soup=BeautifulSoup(src,'html.parser')
    for u in units(soup):
        k=key(u)
        if k in d:
            new=BeautifulSoup(fix(d[k]),'html.parser')
            if isinstance(u,Tag): u.clear(); u.append(new)
            else: u.replace_with(new)
    for el in soup.find_all(True):
        for a in ATTRS:
            v=el.get(a)
            if v and norm(v) in d: el[a]=fix(d[norm(v)])
    for o in soup.find_all('option'):
        k=norm(o.get_text())
        if k in d: o.string=fix(d[k])
    h=soup.head
    if soup.title and norm(soup.title.get_text()) in d: soup.title.string=fix(d[norm(soup.title.get_text())])
    for m in h.find_all('meta'):
        c=m.get('content')
        if c and norm(c) in d and (m.get('name') in('description','twitter:title','twitter:description') or m.get('property') in('og:title','og:description')): m['content']=fix(d[norm(c)])
    url=f'{BASE}/{lang}/{OUT(slug)}'
    for l in h.find_all('link',rel='canonical'): l['href']=url
    for m in h.find_all('meta',property='og:url'): m['content']=url
    soup.html['lang']='de-CH' if (lang=='de' and swiss) else lang
    soup.html['dir']=LANGS[lang][1]
    soup.body['class']=(soup.body.get('class') or [])+['tr',lang]
    if lang=='ar':
        h.append(BeautifulSoup('<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@300;400;500;600&display=swap" rel="stylesheet">','html.parser'))
    for a in soup.find_all('a',href=True):
        hr=a['href']
        if a.find_parent(class_='langsw'): continue
        m=re.match(r'^/([a-z0-9\-/]*)(#.*)?$',hr)
        if not m: continue
        p,frag=m.group(1),m.group(2) or ''
        if p=='' : a['href']=(f'/{lang}/home{frag}' if (lang,'index') in built else ((HOME[lang]+frag) if not frag else hr))
        elif (lang,p) in built: a['href']=f'/{lang}/{p}{frag}'
    f=soup.find('footer',class_='site')
    if f: f.insert_before(BeautifulSoup(f'<p class="trnote">{fix(NOTE[lang])}</p>','html.parser'))
    for sc in soup.find_all('script'):
        if sc.string and "'Show fewer'" in sc.string:
            t=sc.string
            for en,tr in JS_TR[lang].items(): t=t.replace(en,tr)
            sc.string=t
    out=str(soup)
    if lang=='ar':   # keep prices reading left to right inside right to left text
        parts=re.split(r'(<script.*?</script>|<style.*?</style>)',out,flags=re.S)
        out=''.join(p if p.startswith(('<script','<style')) else re.sub(r'>([^<]+)<',lambda m:'>'+re.sub(r'((?:£|CHF |EUR |USD )\d[\d,]*(?:\.\d+)?)',r'<bdi dir="ltr">\1</bdi>',m.group(1))+'<',p) for p in parts)
    if lang=='ar':   # keep the phone number reading left to right inside right to left text
        parts=re.split(r'(<script.*?</script>)',out,flags=re.S)
        out=''.join(p if p.startswith('<script') else re.sub(r'(>[^<]*?)(\+44 7822 014 066)',r'\1<bdi dir="ltr">\2</bdi>',p) for p in parts)
    return place(out,slug,lang,have)
# English pages rebuilt in the light design keep their old source here; translations are still made from it
SRC={'commercial-lease-solicitor':'_held/commercial-lease-solicitor.src.html'}
def main():
    report={}; built=set()
    srcs={}
    for slug in PAGES:
        s=strip_markers(open(SRC.get(slug,slug+'.html'),encoding='utf-8').read()); srcs[slug]=s
        soup=BeautifulSoup(s,'html.parser')
        for lang in LANGS:
            m=missing(soup,lang)
            if m: report[(slug,lang)]=m
            else: built.add((lang,slug))
    for slug,s in srcs.items():
        have=[l for l in LANGS if (l,slug) in built]
        for lang in have:
            os.makedirs(os.path.dirname(f'{lang}/{OUT(slug)}.html') or '.',exist_ok=True)
            open(f'{lang}/{OUT(slug)}.html','w',encoding='utf-8').write(translate(s,slug,lang,have,built))
        open(SRC.get(slug,slug+'.html'),'w',encoding='utf-8').write(place(s,slug,'en',have) if have else s)
    json.dump(sorted(f'{l}/{OUT(p)}' for l,p in built),open('i18n/built.json','w'))
    sm=open('sitemap.xml',encoding='utf-8').read()
    sm=re.sub(r'\s*<url><loc>%s/(?:de|fr|ar)/[^<]*</loc>.*?</url>'%re.escape(BASE),'',sm,flags=re.S)
    lm=re.search(r'<lastmod>([^<]*)</lastmod>',sm); lm=lm.group(1) if lm else ''
    add=''.join(f'\n<url><loc>{BASE}/{l}/{OUT(p)}</loc>'+(f'<lastmod>{lm}</lastmod>' if lm else '')+'</url>' for l,p in sorted(built))
    open('sitemap.xml','w',encoding='utf-8').write(sm.replace('</urlset>',add.lstrip('\n')+'\n</urlset>') if add else sm)
    print('built',len(built),'pages:',', '.join(sorted(f'{l}/{p}' for l,p in built)))
    for (slug,lang),m in report.items(): print(f'NOT BUILT {lang}/{slug}: {len(m)} units untranslated, e.g. {m[0][:70]!r}')
    return report
if __name__=='__main__': main()
