#!/usr/bin/env python3
"""Light design renderer (17 Dec 2026). For every service page whose old-design source sits in _held/src/<slug>.html,
writes the live <slug>.html in the light design. The old page stays the source for fees, FAQ, schema, the long text
and the translations. Run through build_all.sh, never on its own after editing a source."""
import re, glob, json, os, html as H
from bs4 import BeautifulSoup, Tag
BUILT = set(json.load(open('i18n/built.json'))) if os.path.exists('i18n/built.json') else set()
GEN_IMGS = ['/img/hero-city.jpg', '/img/band-night-offices-windows.jpg']
LEASE = 'commercial' + '-lease-solicitor'
def _clean(el):
    for t in [el] + el.find_all(True):
        for a in list(t.attrs):
            if a not in ('href', 'target', 'rel', 'lang', 'dir', 'colspan'): del t[a]
    return el
def extract(slug, src, soup):
    X = {}
    hero = soup.select_one('section.hero')
    cr = soup.select_one('.crumbs'); X['crumb'] = cr.decode_contents().strip() if cr else '<a href="/">Western Legal</a>'
    h1 = hero.select_one('h1 .h1s') or hero.select_one('h1')
    parts = [p.strip() for p in re.split(r'(?<=[.?!])\s+', h1.get_text(' ', strip=True)) if p.strip()]
    X['h1'] = ' '.join(f'<span class="ln1"><span>{H.escape(p, quote=False)}</span></span>' for p in parts)
    lede = hero.select_one('.lede'); lt = lede.get_text(' ', strip=True) if lede else ''
    sent = re.split(r'(?<=[.?!])\s+', lt); first = sent[0] if sent else ''
    if len(first) < 60 and len(sent) > 1 and len(first) + len(sent[1]) < 190: first += ' ' + sent[1]
    fees = [d for d in hero.select('.qq .qq-fee') if 'qq-prov' not in (d.get('class') or [])]
    fee = fees[0].get_text(' ', strip=True).replace(' · ', ', ') if fees else ''
    if len(first) > 170 and ':' in first[:170]: first = first[:first.index(':')].rstrip() + '.'
    X['lede'] = H.escape(first, quote=False) + (f' <b>{H.escape(fee, quote=False)}.</b>' if fee else '')
    if slug == LEASE:
        X['h1'] = '<span class="ln1"><span>Commercial lease solicitor.</span></span> <span class="ln1"><span>Fixed fee.</span></span>'
        X['lede'] = 'Your lease reviewed, negotiated or renewed in writing by a solicitor of England and Wales. <b>From £750, no VAT.</b>'
    X['vat'] = ' · No VAT' if 'no vat' in fee.lower() else ''
    prov = [d.get_text(' ', strip=True) for d in hero.select('.qq .qq-fee')[1:]]
    X['prov'] = ''.join(f'<p class="micro prov">{H.escape(p, quote=False)}</p>' for p in prov)
    form = hero.select_one('form.qqform')
    X['hidden'] = '\n'.join(f'<input type="hidden" name="{i["name"]}" value="{H.escape(i.get("value", ""))}">' for i in form.select('input[type=hidden]')) if form else ''
    wa = hero.select_one('a.wa1-btn')
    X['wa'] = H.escape(wa['href']) if wa else 'https://wa.me/447822014066'
    X['walabel'] = wa.get_text(' ', strip=True) if wa else 'Message us on WhatsApp'
    t1 = hero.select_one('.trust1'); X['trust'] = t1.get_text(' ', strip=True) if t1 else 'Solicitor of England and Wales, SRA 641612'
    im = hero.select_one('.art img')
    srcs = ([im['src']] if im else []) + [g for g in GEN_IMGS if not im or g != im['src']]
    X['imgs'] = ''.join(f'<img src="{s}" alt=""' + (f' fetchpriority="high" width="{im.get("width", "")}" height="{im.get("height", "")}"' if i == 0 and im else ' decoding="async"') + '>' for i, s in enumerate(srcs[:3]))
    sv = []
    tb = soup.select_one('#fees table') or soup.select_one('table')
    if tb:
        for tr in tb.select('tbody tr'):
            td = tr.find_all('td')
            if len(td) >= 3: sv.append((td[0].get_text(' ', strip=True), '', td[-1].get_text(' ', strip=True), td[1].get_text(' ', strip=True)))
    X['sv'] = sv[:6]
    st = [(s.find('h3').get_text(' ', strip=True), s.find('p').get_text(' ', strip=True)) for s in soup.select('section.tint .steps .step') if s.find('h3') and s.find('p')][:3]
    if len(st) < 3: st = [('Send the details', 'Through the form or WhatsApp.'), ('Get a fixed fee in writing', 'Usually within the hour in business hours.'), ('The work is done in writing', 'Delivered by email on the date agreed.')]
    X['steps'] = ''.join(f'<li class="reveal"><b>{H.escape(a, quote=False)}</b><span>{H.escape(b, quote=False)}</span></li>' for a, b in st)
    langs = [l for l in ('de', 'fr', 'ar') if f'{l}/{slug}' in BUILT]
    lab = {'de': 'DE', 'fr': 'FR', 'ar': 'ع'}
    X['lang'] = ('<span class="lang"><b>EN</b>' + ''.join(f'<a href="/{l}/{slug}" lang="{l}">{lab[l]}</a>' for l in langs) + '</span>') if langs else ''
    about = []
    mf = soup.select_one('.mfold')
    if mf:
        for sec in mf.find_all('section', recursive=False):
            if sec.get('id') == 'contact' or sec.select_one('.faq') or sec.select_one('form'): continue
            for el in sec.find_all(['h2', 'h3', 'h4', 'p', 'ul', 'ol', 'table']):
                if el.find_parent(['p', 'ul', 'ol', 'table', 'h2', 'h3', 'h4']) or el.find_parent(class_='readnext'): continue
                if not el.get_text(strip=True): continue
                el = _clean(BeautifulSoup(str(el), 'html.parser').find(True))
                if el.name == 'h2': el.name = 'h3'
                elif el.name == 'h3': el.name = 'h4'
                about.append(str(el))
    X['about'] = ''.join(about)
    X['close'] = 'Send your lease. Get a fixed fee in writing.' if slug == LEASE else 'Tell us what you need. Get a fixed fee in writing.'
    return X

def extract_home(src, soup):
    X = {}
    hero = soup.select_one('.hb-hero')
    X['crumb'] = 'Solicitor of England and Wales. Written advice, fixed fees.'
    X['h1'] = ' '.join(f'<span class="ln1"><span>{p}</span></span>' for p in ('Everything in writing.', 'Delivered on time,', 'every time.'))
    X['lede'] = 'Leases, contracts, trademarks, company deals and disputes for businesses. <b>Your fee is fixed in writing before any work starts.</b>'
    X['vat'] = ''; X['prov'] = ''
    form = hero.select_one('form.qqform')
    X['hidden'] = '\n'.join(f'<input type="hidden" name="{i["name"]}" value="{H.escape(i.get("value", ""))}">' for i in form.select('input[type=hidden]'))
    X['need'] = '\n<textarea name="need" rows="1" maxlength="600" placeholder="What do you need? One line is enough" aria-label="What do you need (optional)"></textarea>'
    X['wa'] = 'https://wa.me/447822014066'; X['walabel'] = 'Message us on WhatsApp'
    X['trust'] = 'Solicitor of England and Wales, SRA 641612'
    X['imgs'] = '<img src="/img/hero-city.jpg" alt="" fetchpriority="high"><img src="/img/hero-commercial-lease-2609.jpg" alt="" decoding="async"><img src="/img/band-night-offices-windows.jpg" alt="" decoding="async">'
    AREAS = [
        ('Leases and property', ['commercial-lease-solicitor', 'commercial-lease-renewal', 'heads-of-terms-commercial-lease', 'licence-to-assign-alter-underlet', 'dilapidations-solicitor', 'landlord-solicitor', 'a/property-dispute-solicitor']),
        ('Companies and deals', ['mergers-acquisitions', 'a/buying-or-selling-a-business-solicitor', 'a/venture-capital-solicitor', 'shareholders-agreement', 'corporate-company', 'companies-act-governance', 'shareholder-disputes', 'business-solicitor']),
        ('Tax and private client', ['a/tax-solicitor', 'a/estate-planning-solicitor', 'swiss-tax']),
        ('Contracts, data and people', ['commercial-contracts', 'creator-media-contracts', 'gdpr-website-legal', 'uk-gdpr-representative', 'eu-gdpr-compliance', 'employment-advisory', 'settlement-agreements']),
        ('Trademarks and brand', ['trademarks', 'us-trademark-filing', 'international-trademarks', 'trademark-opposition-defence', 'ukipo-tribunal', 'cease-and-desist', 'domain-disputes']),
        ('Disputes', ['disputes-debt-recovery', 'letter-before-action', 'arbitration-mediation', 'construction-adjudication', 'reputation-defamation', 'healthcare-regulatory-defence', 'ombudsman-complaints']),
        ('International', ['uk-market-entry', 'eu-market-entry', 'germany', 'france', 'netherlands', 'nordics', 'southern-europe', 'ireland', 'united-states', 'gulf', 'latin-america', 'swiss-law', 'swiss-financial-regulation', 'dutch-law', 'finnish-law', 'swedish-law']),
        ('International courts', ['difc-courts', 'adgm-courts', 'qfc-court', 'bahrain-commercial-court', 'aifc-court', 'sicc'])]
    AD_T = {'a/property-dispute-solicitor': 'Property disputes', 'a/buying-or-selling-a-business-solicitor': 'Buying or selling a business', 'a/venture-capital-solicitor': 'Venture capital', 'a/tax-solicitor': 'Tax', 'a/estate-planning-solicitor': 'Estate planning'}
    TITLES = {'us-trademark-filing': 'US trademark filing', 'international-trademarks': 'International trademarks', 'trademark-opposition-defence': 'Trademark opposition defence',
              'ukipo-tribunal': 'UKIPO Tribunal', 'trademarks': 'Trademarks, UK and EU', 'disputes-debt-recovery': 'Disputes and debt recovery', 'arbitration-mediation': 'Arbitration and mediation',
              'construction-adjudication': 'Construction adjudication', 'reputation-defamation': 'Reputation and defamation', 'healthcare-regulatory-defence': 'Regulatory defence for professionals',
              'ombudsman-complaints': 'Ombudsman complaints', 'germany': 'Germany', 'france': 'France', 'netherlands': 'Netherlands', 'nordics': 'Nordics', 'southern-europe': 'Italy, Spain and Portugal',
              'ireland': 'Ireland', 'united-states': 'United States', 'gulf': 'Gulf', 'latin-america': 'Latin America', 'corporate-company': 'Corporate and company law', 'creator-media-contracts': 'Creator and media contracts',
              'gdpr-website-legal': 'GDPR and website legal', 'heads-of-terms-commercial-lease': 'Heads of terms', 'landlord-solicitor': 'Landlords', 'commercial-lease-renewal': 'Lease renewal and section 25 notices',
              'bahrain-commercial-court': 'Bahrain International Commercial Court'}
    def area(sl):
        f = sl + '.html' if sl.startswith('a/') else f'_held/src/{sl}.html'
        if not os.path.exists(f): return None
        b = BeautifulSoup(open(f).read(), 'html.parser')
        cr = b.select_one('.crumbs'); t = AD_T.get(sl) or TITLES.get(sl) or (cr.get_text(' ', strip=True).split('/')[-1].strip() if cr else sl)
        fees = [d for d in b.select('.qq-fee') if 'qq-prov' not in (d.get('class') or []) and 'carried out by' not in d.get_text()]
        fee = fees[0].get_text(' ', strip=True).split(' · ')[0] if fees else 'Fixed fee, quoted in writing'
        if ':' in fee: fee = fee.split(':', 1)[1].strip()
        if not re.search(r'[1-9]', fee) and 'per' not in fee: fee = 'Fixed fee, quoted in writing'
        return ('/' + sl, t, fee[:1].upper() + fee[1:])
    groups = {}; order = []; seen = set()
    for g, sl in AREAS:
        rows_ = [r for r in (area(s) for s in sl) if r]
        seen.update(sl)
        if rows_: groups[g] = rows_; order.append(g)
    rest = [area(s) for s in SLUGS if s != 'index' and s not in seen]
    if rest: groups['More'] = [r for r in rest if r]; order.append('More')
    groups['For professionals'] = [('/for-law-firms', 'For law firms', 'Fixed fee, quoted in writing')]; order.append('For professionals')
    names = {}
    tiles = []
    for g in order + [k for k in groups if k not in order]:
        if g not in groups: continue
        rows = ''.join(f'<li><a href="{h}">{H.escape(t, quote=False)}</a><span>{H.escape(f, quote=False)}</span></li>' for h, t, f in groups[g])
        tiles.append(f'<details class="svc reveal" name="svc"><summary><span class="st">{H.escape(names.get(g, g), quote=False)}</span><span class="ss">{len(groups[g])} {"area" if len(groups[g]) == 1 else "areas"}</span><i aria-hidden="true"></i></summary><div class="sv-b"><ul class="arealist">{rows}</ul><a class="btn" href="#qq">Get a fixed fee quote</a></div></details>')
    X['svc_html'] = ''.join(tiles); X['svc_h'] = 'Expertise'; X['svc_sub'] = 'Choose an area to see the work and the starting fees.'
    st = [('Send the details', 'Through the form or WhatsApp. One line is enough.'), ('Get a fixed fee in writing', 'Usually within the hour in business hours.'), ('The work is done in writing', 'Delivered by email on the date agreed.')]
    X['steps'] = ''.join(f'<li class="reveal"><b>{a}</b><span>{b}</span></li>' for a, b in st)
    langs = [l for l in ('de', 'fr', 'ar') if f'{l}/home' in BUILT]
    lab = {'de': 'DE', 'fr': 'FR', 'ar': 'ع'}
    X['lang'] = ('<span class="lang"><b>EN</b>' + ''.join(f'<a href="/{l}/home" lang="{l}">{lab[l]}</a>' for l in langs) + '</span>') if langs else ''
    def prose(sel):
        out = []
        e = soup.select_one(sel)
        for el in (e.find_all(['h3', 'p']) if e else []):
            if not el.get_text(strip=True): continue
            el = _clean(BeautifulSoup(str(el), 'html.parser').find(True))
            if el.name == 'h3': el.name = 'h4'
            out.append(str(el))
        return ''.join(out)
    guides = ''.join(f'<a href="{a["href"]}">{H.escape(a.get_text(" ", strip=True), quote=False)}</a>' for s in soup.select('section.hb-tint') if 'guides' in s.get_text().lower() for a in s.select('a[href^="/insights"]'))
    X['folds_html'] = ''.join(f'<details class="fold reveal"><summary>{t}</summary><div class="fold-b {c}">{b}</div></details>' for t, c, b in (
        ('Matters behind the fees', 'about', prose('.hi-record')), ('Why Western Legal', 'about', prose('.hb-why')), ('Guides', 'rel', guides)) if b)
    X['about'] = ''; X['sv'] = []
    X['close'] = 'Tell us what you need. Get a fixed fee in writing.'
    return X

def extract_lp(src, soup):
    X = {}
    hero = soup.select_one('section.hero')
    eb = hero.select_one('.eyebrow'); t = eb.get_text(' ', strip=True).split(' · ')[0] if eb else ''
    X['crumb'] = H.escape(t[:1].upper() + t[1:], quote=False)
    X['h1'] = f'<span class="ln1"><span>{H.escape(hero.h1.get_text(" ", strip=True), quote=False)}</span></span>'
    lede = hero.select_one('.lede').get_text(' ', strip=True)
    allfee = hero.select('.qq .qq-fee')
    fees = [d.get_text(' ', strip=True) for d in allfee if 'carried out by' not in d.get_text()]
    prov = [d.get_text(' ', strip=True) for d in allfee if 'carried out by' in d.get_text()]
    X['lede'] = H.escape(lede, quote=False) + (f' <b>{H.escape(fees[0].replace(" · ", ", "), quote=False)}.</b>' if fees else '')
    X['vat'] = ''
    X['prov'] = ''.join(f'<p class="micro prov">{H.escape(p, quote=False)}</p>' for p in prov)
    form = hero.select_one('form.qqform')
    X['hidden'] = '\n'.join(f'<input type="hidden" name="{i["name"]}" value="{H.escape(i.get("value", ""))}">' for i in form.select('input[type=hidden]'))
    wa = hero.select_one('a.wa1-btn')
    X['wa'] = H.escape(wa['href']) if wa else 'https://wa.me/447822014066'
    X['walabel'] = wa.get_text(' ', strip=True) if wa else 'Message us on WhatsApp'
    X['trust'] = 'Solicitor of England and Wales, SRA 641612'
    im = hero.select_one('.lp-art img')
    srcs = ([im['src']] if im else []) + [g for g in GEN_IMGS if not im or g != im['src']]
    X['imgs'] = ''.join(f'<img src="{s}" alt=""' + (' fetchpriority="high"' if i == 0 else ' decoding="async"') + '>' for i, s in enumerate(srcs[:3]))
    scope = hero.select_one('.qq-scope'); scope = scope.get_text(' ', strip=True) if scope else ''
    lead = fees[0].split(':')[0].strip() if fees else ''
    X['sv'] = [(r.span.get_text(' ', strip=True), '', r.b.get_text(' ', strip=True), scope if lead and r.span.get_text(' ', strip=True).startswith(lead[:18]) else 'Scope and fee confirmed in writing before any work starts.') for r in soup.select('#fees .fee-row') if r.span and r.b][:6]
    st = [(s.b.get_text(' ', strip=True), s.p.get_text(' ', strip=True)) for s in soup.select('.steps .step') if s.b and s.p][:3]
    X['steps'] = ''.join(f'<li class="reveal"><b>{H.escape(a, quote=False)}</b><span>{H.escape(b, quote=False)}</span></li>' for a, b in st)
    X['lang'] = ''
    faq = ''.join(str(_clean(BeautifulSoup(str(d), 'html.parser').find(True))) for d in soup.select('.mfold details'))
    extra = ''.join(f'<p>{H.escape(p.get_text(" ", strip=True), quote=False)}</p>' for p in soup.select('.mfold p[style]'))
    prom = ''.join(f'<h4>{H.escape(d.b.get_text(" ", strip=True), quote=False)}</h4><p>{H.escape(d.span.get_text(" ", strip=True), quote=False)}</p>' for d in hero.select('.promises > div') if d.b and d.span)
    X['folds_html'] = ''.join(f'<details class="fold reveal"><summary>{t}</summary><div class="fold-b {c}">{b}</div></details>' for t, c, b in (
        ('Common questions', 'faq', faq), ('How we work', 'about', prom + extra)) if b)
    ll = soup.select_one('footer .legal-line')
    X['legal'] = '<p class="fsm legal-line">%s</p>' % (ll.decode_contents().strip() if ll else '')
    X['scripts'] = ''.join(str(s) for s in soup.body.find_all('script') if 'wl.js' not in (s.get('src') or '')).replace('></script>', '></script>\n')
    X['about'] = ''
    X['close'] = 'Tell us what you need. Get a fixed fee in writing.'
    return X

def render(slug, lp=False):
    src = open(f'_held/lp/{slug}.html' if lp else f'_held/src/{slug}.html').read()
    soup = BeautifulSoup(src, 'html.parser')
    def grab(pat, s=None, fl=re.S):
        s = src if s is None else s
        m = re.search(pat, s, fl); return m.group(1) if m else ''
    ld = ''.join(re.findall(r'<script type="application/ld\+json">.*?</script>', src, re.S))
    fees_table = grab(r'(<table><thead>.*?</table>)')
    fee_notes = ''.join(re.findall(r'<p class="fee-confirm">.*?</p>', src, re.S)) + grab(r'(<div class="note">.*?</div>)')
    anchor = grab(r'(<p class="anchor-rate">.*?</p>)')
    fq = soup.select_one('.faq'); faq = fq.decode_contents() if fq else ''
    rn = [(a['href'], a.get_text(' ', strip=True)) for a in soup.select('.readnext a[href]')]
    reg = grab(r'<div class="reg">(.*?)<p class="truemark"')
    truemark = grab(r'(<span class="tm-note">.*?</span>)</p>')
    cols = re.findall(r'<div class="dmcol"><b>([^<]+)</b>(.*?)</div>', grab(r'<div class="dropmenu">(.*?)</div></div>\s*</div>\s*<a|<div class="dropmenu">(.*?)</nav>') or grab(r'<div class="dropmenu">(.*?)</nav>'), re.S)
    WAI = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3C8.8 3 3 8.8 3 16c0 2.3.6 4.5 1.7 6.400000000000001L3 29l6.800000000000001-1.8c1.9 1 4 1.6 6.2 1.6 7.2 0 13-5.8 13-13S23.2 3 16 3zm0 23.6c-2 0-3.9-.5-5.6-1.5l-.4-.2-4 1.1 1.1-3.9-.3-.4c-1.1-1.7-1.6-3.7-1.6-5.7C5.2 10 10 5.2 16 5.2S26.8 10 26.8 16 22 26.6 16 26.6zm5.9-7.9c-.3-.2-1.9-.9-2.2-1-.3-.1-.5-.2-.7.2-.2.3-.8 1-1 1.2-.2.2-.4.2-.7.1-.3-.2-1.4-.5-2.6-1.6-1-.9-1.6-1.9-1.8-2.300000000000001-.2-.3 0-.5.1-.7.1-.1.3-.4.5-.6.2-.2.2-.3.3-.5.1-.2.1-.4 0-.6-.1-.2-.7-1.7-1-2.300000000000001-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4-.3.3-1.2 1.1-1.2 2.8 0 1.6 1.2 3.2 1.4 3.5.2.2 2.4 3.6 5.7 5 .8.3 1.4.5 1.9.7.8.3 1.5.2 2.1.1.6-.1 1.9-.8 2.2-1.5.3-.8.3-1.4.2-1.5-.1-.2-.3-.3-.6-.4z"/></svg>'
    EXTRA = {'Property': [('/commercial-lease-renewal', 'Lease renewal'), ('/heads-of-terms-commercial-lease', 'Heads of terms'), ('/licence-to-assign-alter-underlet', 'Licence to assign or alter'), ('/dilapidations-solicitor', 'Dilapidations')],
             'Company': [('/mergers-acquisitions', 'Mergers and acquisitions'), ('/a/buying-or-selling-a-business-solicitor', 'Buying or selling a business'), ('/a/venture-capital-solicitor', 'Venture capital')],
             'Brand & IP': [('/us-trademark-filing', 'US trademark filing')]}
    allm = ''.join(l for _, l in cols)
    cols = [(t, l + ''.join(f'<a href="{h}">{x}</a>' for h, x in EXTRA.get(H.unescape(t), []) if f'href="{h}"' not in allm)) for t, l in cols]
    if cols and '/a/tax-solicitor' not in allm: cols.insert(4, ('Tax & private client', '<a href="/a/tax-solicitor">Tax</a><a href="/a/estate-planning-solicitor">Estate planning</a><a href="/swiss-tax">Swiss tax opinions</a>'))
    menu = ''.join('<div class="xg"><b>%s</b>%s</div>' % (t, re.sub(r'<a href="/%s"' % slug, '<a aria-current="page" href="/%s"' % slug, links)) for t, links in cols)
    SV_LEASE = [("Review a lease before you sign", "A marked up lease and a plain English risk report.", "From £750", "Repair, rent review, break, assignment and guarantee risk, with the amendments to ask for. Back in 3 working days."),
          ("Negotiate a new lease or renewal", "Terms agreed with the other side, start to finish.", "From £1,450", "Heads of terms to agreed final form. An authorised solicitor is instructed for the deed and Land Registry where the law requires."),
          ("Licence to assign, underlet or alter", "The landlord's consent, negotiated.", "From £850", "Consent terms advised and negotiated with the landlord or tenant to agreed form."),
          ("Section 25 notice", "Your deadline and your options, in writing.", "£495", "Notice and lease read, validity checked, termination date and court deadline identified."),
          ("Variation or surrender", "Change the lease or end it early.", "From £850", "The commercial terms advised and negotiated to agreed form."),
          ("Heads of terms", "Get the deal right before the lease is drafted.", "From £450", "Drafted or reviewed. The cheapest point to win every later argument.")]
    X = extract_lp(src, soup) if lp else extract_home(src, soup) if slug == 'index' else extract(slug, src, soup)
    SV = SV_LEASE if slug == LEASE else X['sv']
    svc = X.get('svc_html') or ''.join(f'<details class="svc reveal" name="svc"><summary><span class="st">{t}</span>{("<span class=ss>" + s + "</span>") if s else ""}<i aria-hidden="true"></i></summary><div class="sv-b"><p class="sv-p">{p}{X["vat"]}</p><p>{d}</p><a class="btn" href="#qq">Get this fixed fee quote</a></div></details>' for t, s, p, d in SV)
    RV = [("All queries were answered within minutes and they were using WhatsApp which made communication very easy.", "Bal Sidhu"),
          ("The pricing structure was completely transparent, clear, and provided upfront.", "S Watkin"),
          ("Professional, straightforward and really easy to deal with.", "Karen B"),
          ("His research was thorough, his advice was sound, and his response times were truly impressive.", "Paul Peters"),
          ("Worth every penny and would use again.", "Andrew Wheddon"),
          ("Santosh is incredibly efficient.", "Cici Collins")]
    def rcards(hidden=False):
        return ''.join(f'<figure{" aria-hidden=\"true\"" if hidden else ""}><div class="stars" role="img" aria-label="5 stars">★★★★★</div><blockquote>"{H.escape(q, quote=False)}"</blockquote><figcaption>{n}</figcaption></figure>' for q, n in RV)

    def strip(cls, d, fill, extra=''):
        full = f"{d} L1440,200 L0,200 Z"
        return f'<svg class="wv {cls}" viewBox="0 0 2880 200" preserveAspectRatio="none" aria-hidden="true" focusable="false"{extra}><path fill="{fill}" d="{full}"/><path fill="{fill}" transform="translate(1440 0)" d="{full}"/></svg>'
    WA1 = "M0,70 C110,26 250,18 380,58 C500,95 590,108 720,74 C850,40 980,8 1110,40 C1230,70 1330,104 1440,70"
    WA2 = "M0,84 C150,112 260,40 420,52 C560,62 640,118 800,96 C950,76 1020,30 1180,44 C1300,54 1360,70 1440,84"
    WA3 = "M0,96 C90,70 210,60 330,88 C470,120 560,128 700,104 C830,82 930,58 1070,80 C1210,102 1330,122 1440,96"
    import math, random
    def _silk():
        T = 1440
        def curve(base, amps, ph):
            return [(x, base + sum(a*math.sin(2*math.pi*k*x/T + p) for (k, a), p in zip(amps, ph))) for x in range(0, T+1, 12)]
        R = [(' s1', 58, 30, [(1,26),(2,10),(3,4)], [0.0,1.3,2.1], [0.9,2.2,0.4], 'url(#sg1)', .7),
             (' s2', 82, 22, [(1,20),(2,12),(4,3)], [2.4,0.2,1.1], [3.3,1.0,2.0], 'url(#sg2)', .62),
             (' s3', 70, 14, [(2,18),(1,12),(3,5)], [4.0,2.6,0.3], [4.6,3.4,1.2], 'url(#sg3)', .8),
             (' s4', 104, 26, [(1,16),(3,8),(2,6)], [1.2,3.0,5.0], [2.0,3.6,5.5], 'url(#sg1)', .45)]
        out = ['<div class="silk" aria-hidden="true"><svg width="0" height="0" style="position:absolute"><defs>'
               '<linearGradient id="sg1" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#C9D3E0"/><stop offset=".3" stop-color="#2B5FA8"/><stop offset=".55" stop-color="#EEF2F7"/><stop offset=".8" stop-color="#5E86C2"/><stop offset="1" stop-color="#C9D3E0"/></linearGradient>'
               '<linearGradient id="sg2" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0A1B33"/><stop offset=".35" stop-color="#2B5FA8"/><stop offset=".65" stop-color="#C9D3E0"/><stop offset="1" stop-color="#0A1B33"/></linearGradient>'
               '<linearGradient id="sg3" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".4" stop-color="#9DB4D6"/><stop offset=".7" stop-color="#FFFFFF"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient>'
               '</defs></svg>']
        for cls, base, thick, amps, p1, p2, fill, op in R:
            top = curve(base, amps, p1)
            bot = curve(base + thick, [(k, a*0.8) for k, a in amps], p2)
            bot = [(x, max(y, t[1] + 3)) for (x, y), t in zip(bot, top)]
            d = 'M' + ' L'.join(f'{x},{y:.1f}' for x, y in top) + ' L' + ' L'.join(f'{x},{y:.1f}' for x, y in reversed(bot)) + ' Z'
            hl = 'M' + ' L'.join(f'{x},{y:.1f}' for x, y in top)
            g = f'<path fill="{fill}" fill-opacity="{op}" d="{d}"/><path fill="none" stroke="#FFFFFF" stroke-opacity=".7" stroke-width="1" vector-effect="non-scaling-stroke" d="{hl}"/>'
            out.append(f'<svg class="sk{cls}" viewBox="0 0 2880 170" preserveAspectRatio="none" focusable="false">{g}<g transform="translate(1440 0)">{g}</g></svg>')
        return ''.join(out) + '</div>'

    def _skyline():
        T, H = 2880, 260
        def P(x, pts): return ' '.join(f'{"M" if i == 0 else "L"}{x+dx:.1f},{H-h:.1f}' for i, (dx, h) in enumerate(pts)) + ' Z'
        def R(x, dx, h0, w, h): return f'M{x+dx},{H-h0} h{w} v{-h} h{-w} Z'
        def generic(seed, hmin, hmax, wmin, wmax, kinds, low=(), wins=None):
            rnd = random.Random(seed); x = 0; d = [f'M0,{H}']
            while x < T:
                w = min(rnd.randint(wmin, wmax), T - x)
                if T - x - w < wmin: w = T - x
                h = rnd.randint(hmin, hmax)
                if any(a <= x + w/2 <= b for a, b in low): h = rnd.randint(14, 24)
                y = H - h; k = rnd.choice(kinds) if h > 30 else 'flat'
                if k == 'flat': d.append(f'L{x},{y} L{x+w},{y}')
                elif k == 'step':
                    s = max(6, w//5); d.append(f'L{x},{y+22} L{x+s},{y+22} L{x+s},{y+9} L{x+2*s},{y+9} L{x+2*s},{y} L{x+w-2*s},{y} L{x+w-2*s},{y+9} L{x+w-s},{y+9} L{x+w-s},{y+22} L{x+w},{y+22}')
                elif k == 'slant': d.append(f'L{x},{y+int(w*.45)} L{x+w},{y}')
                elif k == 'plant': d.append(f'L{x},{y+8} L{x+w*.3:.0f},{y+8} L{x+w*.3:.0f},{y} L{x+w*.62:.0f},{y} L{x+w*.62:.0f},{y+8} L{x+w},{y+8}')
                elif k == 'mast': m = x + w*.7; d.append(f'L{x},{y} L{m-1:.0f},{y} L{m-1:.0f},{y-22} L{m+1:.0f},{y-22} L{m+1:.0f},{y} L{x+w},{y}')
                elif k == 'terrace':
                    m = x + w/2; c = x + w*.78
                    d.append(f'L{x},{y+12} L{m},{y} L{c-3:.0f},{y+7} L{c-3:.0f},{y-8} L{c+3:.0f},{y-8} L{c+3:.0f},{y+10} L{x+w},{y+12}')
                if wins is not None and w > 26 and h > 44:
                    for wy in range(y + 26, H - 12, 13):
                        for wx in range(x + 7, x + w - 8, 9):
                            if rnd.random() < .16: wins.append((wx, wy, rnd.random() < .22))
                x += w; d.append(f'L{x},{H}')
            return ' '.join(d) + ' Z'
        L = []; S = []
        # Tower Bridge
        x = 90
        for tx in (60, 190):
            L.append(P(x+tx, [(0,0),(0,104),(-3,104),(-3,112),(0,112),(0,124),(3,124),(3,112),(6,116),(17,150),(28,116),(31,112),(31,124),(34,124),(34,112),(37,112),(37,104),(34,104),(34,0)]))
            L.append(R(x+tx, 16.2, 150, 1.6, 14))
        L += [R(x, 94, 84, 96, 5), R(x, 94, 94, 96, 3), R(x, -10, 26, 304, 7), R(x, -2, 0, 16, 40), R(x, 270, 0, 16, 40), R(x, 4, 40, 4, 12), R(x, 276, 40, 4, 12)]
        S.append(f'M{x+6},{H-52} Q{x+34},{H-40} {x+60},{H-100} M{x+278},{H-52} Q{x+250},{H-40} {x+224},{H-100}')
        S.append(' '.join(f'M{x+k},{H-33} v-{v}' for k, v in ((16,14),(26,12),(36,16),(46,28),(268,14),(258,12),(248,16),(238,28))))
        # The Shard
        L.append(P(500, [(0,0),(27,196),(29,214),(32,201),(34,218),(37,204),(40,212),(43,196),(72,0)]))
        # Walkie Talkie
        x = 690; L.append(f'M{x+8},{H} C{x+5},{H-50} {x},{H-88} {x},{H-110} Q{x+33},{H-126} {x+66},{H-110} C{x+66},{H-88} {x+61},{H-50} {x+58},{H} Z')
        # Cheesegrater
        L.append(P(820, [(0,0),(0,158),(9,166),(13,166),(54,0)]))
        # Gherkin
        x = 935; L.append(f'M{x+3},{H} C{x-8},{H-58} {x+1},{H-112} {x+23},{H-134} C{x+45},{H-112} {x+54},{H-58} {x+43},{H} Z')
        # St Paul's
        x = 1180
        L += [R(x, 0, 0, 190, 44), P(x, [(60,44),(60,52),(130,52),(130,44)]), R(x, 70, 52, 50, 18), R(x, 66, 70, 58, 4)]
        L.append(f'M{x+70},{H-74} C{x+70},{H-104} {x+82},{H-116} {x+92},{H-118} L{x+92},{H-128} L{x+89},{H-128} L{x+89},{H-132} L{x+94},{H-132} L{x+94},{H-142} L{x+96},{H-142} L{x+96},{H-132} L{x+101},{H-132} L{x+101},{H-128} L{x+98},{H-128} L{x+98},{H-118} C{x+108},{H-116} {x+120},{H-104} {x+120},{H-74} Z')
        for tx in (4, 26):
            L.append(P(x+tx, [(0,44),(0,72),(2,72),(2,82),(5,82),(8,94),(11,82),(14,82),(14,72),(16,72),(16,44)]))
        S.append(' '.join(f'M{x+k},{H-53} v-16' for k in range(74, 118, 5)))
        # BT Tower
        x = 1560; L += [R(x, 6, 0, 10, 168), R(x, 0, 92, 22, 44), R(x, 2, 140, 18, 16), R(x, 10, 168, 2, 22)]
        S.append(' '.join(f'M{x-1},{H-k} h24' for k in (100, 108, 116, 124, 132)))
        # London Eye
        x = 1800; cx, cy, r = x + 70, H - 74, 62
        S.append(f'M{cx-r},{cy} a{r},{r} 0 1 0 {2*r},0 a{r},{r} 0 1 0 {-2*r},0')
        S.append(' '.join(f'M{cx},{cy} L{cx + r*math.cos(a):.1f},{cy + r*math.sin(a):.1f}' for a in [i*math.pi/8 for i in range(16)]))
        L.append(P(x, [(40,0),(68,74),(72,74),(46,0)])); L.append(P(x, [(100,0),(72,74),(68,74),(94,0)]))
        L += [f'M{cx + (r+3)*math.cos(a) - 2.6:.1f},{cy + (r+3)*math.sin(a) - 1.8:.1f} h5.2 v3.6 h-5.2 Z' for a in [i*math.pi/12 for i in range(24)]]
        # Parliament and the Elizabeth Tower
        x = 2140
        L.append(P(x, [(0,0),(0,112),(-2,112),(-2,126),(1,126),(1,116),(12,116),(12,128),(15,128),(15,116),(26,116),(26,126),(29,126),(29,112),(27,112),(27,0)]))
        L.append(R(x, 27, 0, 250, 46))
        L += [P(x+k, [(0,46),(0,56),(2,62),(4,56),(4,46)]) for k in range(36, 268, 13)]
        L.append(P(x+140, [(0,46),(0,70),(4,70),(7,98),(10,70),(14,70),(14,46)]))
        L.append(P(x+290, [(0,0),(0,150),(-2,150),(-2,172),(0,172),(3,180),(5,180),(5,192),(11,214),(12,214),(12,226),(13,226),(13,214),(14,214),(20,192),(20,180),(22,180),(25,172),(27,172),(27,150),(25,150),(25,0)]))
        clock = f'<circle cx="{x+302.5}" cy="{H-161}" r="7.5" fill="#E6ECF4"/>'
        low = [(60, 420), (1770, 1960)]
        back = generic(11, 70, 190, 22, 58, ['flat', 'flat', 'step', 'slant', 'plant', 'mast'])
        mid = generic(23, 34, 78, 30, 84, ['flat', 'flat', 'step', 'plant'], low=low)
        wins = []
        front = generic(37, 24, 74, 40, 110, ['flat', 'step', 'terrace', 'terrace', 'plant'], wins=wins)
        w = ''.join(f'<rect class="{"tw" if t else ""}" x="{x}" y="{y}" width="3.2" height="5" style="animation-delay:-{(x*7+y)%9}s"/>' for x, y, t in wins)
        def svg(cls, body):
            return f'<svg class="sl {cls}" viewBox="0 0 {2*T} {H}" focusable="false">{body}<g transform="translate({T} 0)">{body}</g></svg>'
        defs = ('<svg width="0" height="0" style="position:absolute"><defs>'
                '<linearGradient id="kg1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D3DCE9"/><stop offset="1" stop-color="#B4C4DB"/></linearGradient>'
                f'<linearGradient id="kg2" gradientUnits="userSpaceOnUse" x1="0" y1="40" x2="0" y2="{H}"><stop offset="0" stop-color="#5E86C2"/><stop offset=".55" stop-color="#2B5FA8"/><stop offset="1" stop-color="#17386B"/></linearGradient>'
                '</defs></svg>')
        midb = (f'<path fill="url(#kg2)" d="{mid}"/><path fill="url(#kg2)" d="{" ".join(L)}"/>'
                f'<path fill="none" stroke="#3D6DB3" stroke-width="1.6" stroke-linecap="round" d="{" ".join(S)}"/>{clock}')
        return ('<div class="sky" aria-hidden="true">' + defs + svg('l1', f'<path fill="url(#kg1)" d="{back}"/>') + svg('l2', midb)
                + svg('l3', f'<path fill="#0A1B33" d="{front}"/><g fill="#C9D3E0">{w}</g>') + '</div>')
    herowaves = _silk()
    skyline = _skyline()
    def edge(pos, fill):
        return '<div class="edge %s" aria-hidden="true">%s</div>' % (pos, strip('e1', WA2 if pos == 'top' else WA3, fill))
    related = ''.join(f'<a href="{u}">{t}</a>' for u, t in rn)
    head = src[src.index('<head>')+6:src.index('</head>')]
    head, n1 = re.subn(r'<link rel="stylesheet" href="/css/wl\.css[^>]*><script>document\.documentElement\.setAttribute\("data-qqv".*?</script>',
                       '<link rel="stylesheet" href="/css/light.css?v=20261217k"><script>document.documentElement.classList.add("js");document.documentElement.setAttribute("data-qqv","navy_light")</script>', head)
    head = re.sub(r'(<link rel="preload" as="image" href="[^"]+" fetchpriority="high") media="[^"]*">', r'\1>', head)
    head = head.replace('<meta name="theme-color" content="#13294B">', '<meta name="theme-color" content="#FFFFFF">')
    assert n1 == 1, 'stylesheet line not found in source head'
    head = re.sub(r'\n?<link rel="stylesheet" href="/css/home-i\.css[^>]*>', '', head)
    X['folds'] = X.get('folds_html') or ''.join(f'<details class="fold reveal"><summary>{t}</summary><div class="fold-b {c}">{b}</div></details>' for t, c, b in (
        ('See all fees', 'schedule', fees_table + fee_notes + anchor), ('Common questions', 'faq', faq),
        ('About this service', 'about', X['about']), ('Related pages and guides', 'rel', related)) if b.strip())
    page = f'''<!doctype html><html lang="en-GB"><head>{head}</head>
    <body class="lt">
    <header class="lh"><div class="w">
    <a class="brand" href="/"><img src="/logo-wordmark-navy.svg" alt="Western Legal" width="1092" height="78"></a>
    <nav class="ln" aria-label="Main">
    <button type="button" class="xbtn" aria-expanded="false" aria-controls="xmenu">Expertise <svg viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1.5l5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button>
    <a class="lnk" href="/insights">Insights</a>
    {X["lang"]}
    <a class="btn sm" href="#qq">Get a fixed fee quote</a>
    </nav></div>
    <i class="prog" aria-hidden="true"></i><div class="xmenu" id="xmenu" hidden><div class="w xgrid">{menu}</div></div>
    </header>
    <main>
    <section class="hero"><div class="w hgrid">
    <div class="hcopy">
    <p class="crumb">{X["crumb"]}</p>
    <h1>{X["h1"]}</h1>
    <p class="lede">{X["lede"]}</p>
    <div class="qq" id="qq">
    <form class="qqform" id="qqform" novalidate onsubmit="return false" data-mode="short:true" data-endpoint="/api/lead">
    <div style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden" aria-hidden="true"><label>Leave this empty<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
    <input type="text" name="name" placeholder="Your name" autocomplete="name" aria-label="Your name">
    <input type="text" name="contact" placeholder="WhatsApp or email" aria-label="WhatsApp or email">{X.get("need", "")}
    {X["hidden"]}
    <button type="submit" class="btn qq-btn">Get my fixed fee quote</button>
    </form>
    <a class="btn ghost wa" href="{X["wa"]}" target="_blank" rel="noopener">{WAI}<span>{X["walabel"]}</span></a>
    <p class="micro">Replies within the hour in business hours.</p>{X["prov"]}
    </div>
    <p class="trust"><a href="https://uk.trustpilot.com/review/westernlegal.co.uk" target="_blank" rel="noopener">Rated <span role="img" aria-label="5 stars">★★★★★</span> on Trustpilot</a><span>{X["trust"]}</span></p>
    </div>
    <div class="hart" aria-hidden="true">{X["imgs"]}</div>
    </div>{herowaves}</section>

    <section class="sec"><div class="w">
    <h2 class="reveal">{X.get("svc_h", "What we do")}</h2>
    <p class="sub">{X.get("svc_sub", "Choose one to see what it covers and the fee.")}</p>
    <div class="svcs">{svc}</div>
    </div></section>

    <section class="sec silver rv">{edge("top","#FFFFFF")}<div class="w"><h2 class="reveal">Rated five stars on Trustpilot</h2></div>
    <div class="marq" tabindex="0" aria-label="Client reviews"><div class="mtrack">{rcards()}{rcards(True)}</div></div>
    <div class="w"><p class="rvl"><a href="https://uk.trustpilot.com/review/westernlegal.co.uk" target="_blank" rel="noopener">Read every review on Trustpilot</a></p></div>{edge("bot","#FFFFFF")}
    </section>

    <section class="sec"><div class="w">
    <h2 class="reveal">How it works</h2>
    <ol class="steps draw">{X["steps"]}</ol>
    </div></section>

    <section class="sec silver" id="fees">{edge("top","#FFFFFF")}<div class="w narrow">
    <h2 class="reveal">More detail</h2>
    {X["folds"]}
    </div></section>

    <section class="sec close"><div class="w">
    <h2 class="reveal">{X["close"]}</h2>
    <div class="cta reveal"><a class="btn" href="#qq">Get my fixed fee quote</a><a class="btn ghost wa" href="{X["wa"]}" target="_blank" rel="noopener">{WAI}<span>WhatsApp</span></a></div>
    </div>
    {skyline}</section>
    </main>
    <footer class="lf"><div class="w">
    <img class="flogo" src="/logo-wordmark-cream.svg" alt="Western Legal" width="1092" height="78" loading="lazy">
    <details class="fold freg"><summary>Company and regulatory information</summary><div class="fold-b"><p>{reg}</p><p>{truemark}</p></div></details>
    <p class="flinks"><a href="/privacy">Privacy</a><a href="/terms">Terms</a><a href="/complaints">Complaints</a><a href="/about">About</a><a href="/contact">Contact</a></p>
    <p class="fsm">© 2026 Western Legal Corporation Limited. Legal services are provided by Santosh Pandey, Solicitor of England and Wales (SRA No. 641612). Western Legal Corporation Limited is not itself authorised by the Solicitors Regulation Authority; regulation is personal to the solicitor.</p>
    </div></footer>
    <nav class="abar" aria-label="Quick actions"><a href="{X["wa"]}" target="_blank" rel="noopener">WhatsApp</a><a class="p" href="#qq">Get a quote</a></nav>
    <script src="/js/wl.js?v=20261217a" defer></script>
    <script>
    (function(){{var b=document.querySelector('.xbtn'),m=document.getElementById('xmenu');if(!b||!m)return;
    function set(o){{m.hidden=!o;b.setAttribute('aria-expanded',o?'true':'false');document.documentElement.classList.toggle('x-open',o);}}
    b.addEventListener('click',function(e){{e.stopPropagation();set(m.hidden);}});
    document.addEventListener('click',function(e){{if(!m.hidden&&!m.contains(e.target))set(false);}});
    document.addEventListener('keydown',function(e){{if(e.key==='Escape')set(false);}});}})();
    (function(){{var q=document.querySelector('.marq');if(!q)return;var t;function p(){{q.classList.add('paused');clearTimeout(t);}}function r(){{clearTimeout(t);t=setTimeout(function(){{q.classList.remove('paused');}},2500);}}
    q.addEventListener('pointerdown',p);q.addEventListener('pointerup',r);q.addEventListener('pointercancel',r);q.addEventListener('pointerleave',r);}})();
    (function(){{var p=document.querySelector('.prog');if(!p)return;var t=false;function u(){{t=false;var h=document.documentElement,m=h.scrollHeight-h.clientHeight;p.style.transform='scaleX('+(m>0?Math.min(1,h.scrollTop/m):0)+')';}}
    addEventListener('scroll',function(){{if(!t){{t=true;requestAnimationFrame(u);}}}},{{passive:true}});u();}})();
    (function(){{if(matchMedia('(prefers-reduced-motion: reduce)').matches||!Element.prototype.animate)return;
    document.querySelectorAll('details.svc,details.fold').forEach(function(d){{var s=d.querySelector('summary'),b=s.nextElementSibling,an;if(!b)return;
    s.addEventListener('click',function(e){{e.preventDefault();if(an)an.cancel();
    if(!d.open){{d.open=true;var h=b.offsetHeight;an=b.animate([{{height:'0px',opacity:0}},{{height:h+'px',opacity:1}}],{{duration:320,easing:'cubic-bezier(.2,.7,.2,1)'}});b.style.overflow='hidden';an.onfinish=an.oncancel=function(){{b.style.overflow='';an=null;}};}}
    else{{var h2=b.offsetHeight;b.style.overflow='hidden';an=b.animate([{{height:h2+'px',opacity:1}},{{height:'0px',opacity:0}}],{{duration:240,easing:'ease'}});an.onfinish=function(){{d.open=false;b.style.overflow='';an=null;}};an.oncancel=function(){{b.style.overflow='';an=null;}};}}}});}});}})();
    (function(){{var g=document.querySelector('.svcs');if(!g||!matchMedia('(hover:hover)').matches)return;g.addEventListener('pointermove',function(e){{var c=e.target.closest&&e.target.closest('.svc');if(!c)return;var r=c.getBoundingClientRect();c.style.setProperty('--mx',(e.clientX-r.left)+'px');c.style.setProperty('--my',(e.clientY-r.top)+'px');}});}})();
    (function(){{var el=document.querySelector('.steps.draw');if(!el)return;if(!('IntersectionObserver' in window)){{el.classList.add('on');return;}}new IntersectionObserver(function(es,o){{es.forEach(function(e){{if(e.isIntersecting){{el.classList.add('on');o.disconnect();}}}});}},{{threshold:.35}}).observe(el);}})();
    </script>
    </body></html>'''
    page = re.sub(r'^    ', '', page, flags=re.M)
    if lp:
        page = re.sub(r'<nav class="ln" aria-label="Main">.*?</nav>', lambda _: '<nav class="ln" aria-label="Main"><a class="lnk" href="%s" target="_blank" rel="noopener">WhatsApp</a><a class="btn sm" href="#qq">Get a fixed fee quote</a></nav>' % X['wa'], page, count=1, flags=re.S)
        page = re.sub(r'<div class="xmenu" id="xmenu" hidden>.*?</div></div>\n', '', page, count=1, flags=re.S)
        page = re.sub(r'<details class="fold freg">.*?<p class="fsm">.*?</p>', lambda _: X['legal'], page, count=1, flags=re.S)
        page = page.replace('<body class="lt">', '<body class="lt adp">', 1)
        page = page.replace('<script src="/js/wl.js', X['scripts'] + '<script src="/js/wl.js', 1)
        page = re.sub(r'<style>\s*\.lp .*?</style>', '', page, count=1, flags=re.S)
        assert 'xmenu' not in page.split('<script>')[0] and 'legal-line' in page
    open(('a/' if lp else '') + slug + '.html', 'w').write(page)

SLUGS = sorted(os.path.basename(f)[:-5] for f in glob.glob('_held/src/*.html'))
if __name__ == '__main__':
    for s in SLUGS: render(s)
    LPS = sorted(os.path.basename(f)[:-5] for f in glob.glob('_held/lp/*.html'))
    for s in LPS: render(s, lp=True)
    print('light ad pages:', len(LPS))
    print('light pages:', len(SLUGS))
