"""python3 i18n/todo.py <slug>  -> writes /tmp/todo_<slug>.json (ordered list of untranslated units, attrs and head strings) and prints them numbered."""
import json,sys,re,os
sys.path.insert(0,'.'); sys.path.insert(0,'i18n')
import build_i18n as B
from units import *
from bs4 import BeautifulSoup
def todo(slug,lang='ar'):
    s=B.strip_markers(open(slug+'.html',encoding='utf-8').read()); soup=BeautifulSoup(s,'html.parser')
    d=B.D[lang]; m=list(dict.fromkeys(B.missing(soup,lang)))
    for el in soup.find_all(True):
        for a in ATTRS:
            v=el.get(a)
            if v and has_letters(v) and norm(v) not in d and norm(v) not in m: m.append(norm(v))
    for o in soup.find_all('option'):
        k=norm(o.get_text())
        if k and has_letters(k) and k not in d and k not in m: m.append(k)
    hd=[soup.title.get_text()]+[x.get('content') for x in soup.find_all('meta') if x.get('name') in('description',) or x.get('property') in('og:title','og:description') or x.get('name') in('twitter:title','twitter:description')]
    for h in hd:
        if h and norm(h) not in d and norm(h) not in m: m.append(norm(h))
    return m
if __name__=='__main__':
    slug=sys.argv[1]; m=todo(slug); json.dump(m,open(f'/tmp/todo_{slug.replace("/","_")}.json','w'),ensure_ascii=False)
    for i,k in enumerate(m): print(i,'|',k)
