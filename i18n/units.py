"""Translation units for a page: the inner HTML of every leaf block that carries text."""
import re
from bs4 import BeautifulSoup, NavigableString, Tag, Comment
INLINE={'a','b','i','em','strong','span','br','small','sup','sub','u','abbr','cite','q','wbr','bdi','time','code'}
SKIP={'script','style','svg','noscript','template','option'}
ATTRS=('placeholder','alt','aria-label','title')
def norm(s): return re.sub(r'\s+',' ',s).strip()
def is_unit(el):
    if el.name in SKIP: return False
    has=False
    for c in el.children:
        if isinstance(c,Comment): continue
        if isinstance(c,NavigableString):
            if c.strip(): has=True
        elif isinstance(c,Tag):
            if c.name not in INLINE: return False
            if c.find(lambda t: t.name not in INLINE) is not None: return False
    return has
def has_letters(s): return re.search(r'[A-Za-z]{2}',re.sub(r'<[^>]+>','',s)) is not None
def units(soup):
    out=[]
    def walk(el):
        if el.name in SKIP: return
        if is_unit(el):
            out.append(el); return
        for c in el.children:
            if isinstance(c,Tag): walk(c)
            elif isinstance(c,NavigableString) and not isinstance(c,Comment) and c.strip():
                out.append(c)          # loose text beside block children
    walk(soup.body)
    return out
def key(u):
    return norm(u.decode_contents() if isinstance(u,Tag) else str(u))
