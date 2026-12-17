#!/usr/bin/env python3
"""Light trial of one service page (17 Dec 2026). Builds preview-light.html from commercial-lease-solicitor.html.
Preview only: noindex, not in the sitemap, never copied to main."""
import re, html as H
src = open('commercial-lease-solicitor.html').read()
def grab(pat, s=src, fl=re.S):
    m = re.search(pat, s, fl); return m.group(1) if m else ''
ld = ''.join(re.findall(r'<script type="application/ld\+json">.*?</script>', src, re.S))
fees_table = grab(r'(<table><thead>.*?</table>)')
fee_notes = ''.join(re.findall(r'<p class="fee-confirm">.*?</p>', src, re.S)) + grab(r'(<div class="note">.*?</div>)')
anchor = grab(r'(<p class="anchor-rate">.*?</p>)')
faq = grab(r'<div class="faq reveal">(.*?)</div>\s*<div class="readnext')
rn = re.findall(r'<a href="([^"]+)"><img[^>]*><span>([^<]+)</span></a>', grab(r'<div class="readnext rn-cards reveal">(.*?)</div></div></section>'))
reg = grab(r'<div class="reg">(.*?)<p class="truemark"')
truemark = grab(r'(<span class="tm-note">.*?</span>)</p>')
cols = re.findall(r'<div class="dmcol"><b>([^<]+)</b>(.*?)</div>', grab(r'<div class="dropmenu">(.*?)</div></div>\s*</div>\s*<a|<div class="dropmenu">(.*?)</nav>') or grab(r'<div class="dropmenu">(.*?)</nav>'), re.S)
WA = 'https://wa.me/447822014066?text=Hi%2C%20I%20need%20help%20with%3A%20Commercial%20lease%2C%20reviewing%20before%20signing.'
WAI = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3C8.8 3 3 8.8 3 16c0 2.3.6 4.5 1.7 6.400000000000001L3 29l6.800000000000001-1.8c1.9 1 4 1.6 6.2 1.6 7.2 0 13-5.8 13-13S23.2 3 16 3zm0 23.6c-2 0-3.9-.5-5.6-1.5l-.4-.2-4 1.1 1.1-3.9-.3-.4c-1.1-1.7-1.6-3.7-1.6-5.7C5.2 10 10 5.2 16 5.2S26.8 10 26.8 16 22 26.6 16 26.6zm5.9-7.9c-.3-.2-1.9-.9-2.2-1-.3-.1-.5-.2-.7.2-.2.3-.8 1-1 1.2-.2.2-.4.2-.7.1-.3-.2-1.4-.5-2.6-1.6-1-.9-1.6-1.9-1.8-2.300000000000001-.2-.3 0-.5.1-.7.1-.1.3-.4.5-.6.2-.2.2-.3.3-.5.1-.2.1-.4 0-.6-.1-.2-.7-1.7-1-2.300000000000001-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4-.3.3-1.2 1.1-1.2 2.8 0 1.6 1.2 3.2 1.4 3.5.2.2 2.4 3.6 5.7 5 .8.3 1.4.5 1.9.7.8.3 1.5.2 2.1.1.6-.1 1.9-.8 2.2-1.5.3-.8.3-1.4.2-1.5-.1-.2-.3-.3-.6-.4z"/></svg>'
menu = ''.join('<div class="xg"><b>%s</b>%s</div>' % (t, re.sub(r'<a href="/commercial-lease-solicitor"', '<a aria-current="page" href="/commercial-lease-solicitor"', links)) for t, links in cols)
SV = [("Review a lease before you sign", "A marked up lease and a plain English risk report.", "From £750", "Repair, rent review, break, assignment and guarantee risk, with the amendments to ask for. Back in 3 working days."),
      ("Negotiate a new lease or renewal", "Terms agreed with the other side, start to finish.", "From £1,450", "Heads of terms to agreed final form. An authorised solicitor is instructed for the deed and Land Registry where the law requires."),
      ("Licence to assign, underlet or alter", "The landlord's consent, negotiated.", "From £850", "Consent terms advised and negotiated with the landlord or tenant to agreed form."),
      ("Section 25 notice", "Your deadline and your options, in writing.", "£495", "Notice and lease read, validity checked, termination date and court deadline identified."),
      ("Variation or surrender", "Change the lease or end it early.", "From £850", "The commercial terms advised and negotiated to agreed form."),
      ("Heads of terms", "Get the deal right before the lease is drafted.", "From £450", "Drafted or reviewed. The cheapest point to win every later argument.")]
svc = ''.join(f'<details class="svc reveal" name="svc"><summary><span class="st">{t}</span><span class="ss">{s}</span><i aria-hidden="true"></i></summary><div class="sv-b"><p class="sv-p">{p} · No VAT</p><p>{d}</p><a class="btn" href="#qq">Get this fixed fee quote</a></div></details>' for t, s, p, d in SV)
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
    def layer(seed, hmin, hmax, wmin, wmax, gap, detail):
        rnd = random.Random(seed); x = 0; d = [f'M0,{H}']; wins = []
        while x < T:
            w = rnd.randint(wmin, wmax); w = min(w, T - x)
            if T - x - w < wmin: w = T - x
            h = rnd.randint(hmin, hmax); y = H - h; k = rnd.random()
            if not detail or k < .30:
                d.append(f'L{x},{y} L{x+w},{y}')
            elif k < .45:
                s = max(6, w//5); d.append(f'L{x},{y+26} L{x+s},{y+26} L{x+s},{y+10} L{x+2*s},{y+10} L{x+2*s},{y} L{x+w-2*s},{y} L{x+w-2*s},{y+10} L{x+w-s},{y+10} L{x+w-s},{y+26} L{x+w},{y+26}')
            elif k < .58:
                m = x + w/2; d.append(f'L{x},{y+18} L{m-3},{y+18} L{m-3},{y} L{m},{y-34} L{m+3},{y} L{m+3},{y+18} L{x+w},{y+18}')
            elif k < .70:
                r = w/2 - 4; m = x + w/2; d.append(f'L{x},{y+r+14} L{x+4},{y+r+14} A{r},{r} 0 0 1 {m-3},{y+14.5} L{m-3},{y+4} L{m},{y-10} L{m+3},{y+4} L{m+3},{y+14.5} A{r},{r} 0 0 1 {x+w-4},{y+r+14} L{x+w},{y+r+14}')
            elif k < .80:
                d.append(f'L{x},{y+int(w*.9)} L{x+w},{y}')
            elif k < .90:
                m = x + w/2; d.append(f'L{x},{y+16} L{m},{y} L{x+w},{y+16}')
            else:
                c = 10; d.append(f'L{x},{y+c} Q{x},{y} {x+c},{y} L{x+w-c},{y} Q{x+w},{y} {x+w},{y+c}')
            if detail == 2 and w > 26 and h > 60:
                for wy in range(y + 34, H - 14, 13):
                    for wx in range(x + 7, x + w - 8, 9):
                        if rnd.random() < .16: wins.append((wx, wy, rnd.random() < .22))
            x += w
            d.append(f'L{x},{H}')
            if gap and x < T - wmin and rnd.random() < .25:
                g = rnd.randint(4, gap); g = min(g, T - x - wmin)
                if g > 0: x += g; d.append(f'L{x},{H}')
        return ' '.join(d) + ' Z', wins
    back, _ = layer(11, 70, 215, 22, 58, 0, 1)
    mid, _ = layer(23, 50, 150, 30, 84, 10, 1)
    front, wins = layer(37, 26, 96, 44, 120, 0, 2)
    w = ''.join(f'<rect class="{"tw" if t else ""}" x="{x}" y="{y}" width="3.2" height="5" style="animation-delay:-{(x*7+y)%9}s"/>' for x, y, t in wins)
    def svg(cls, body):
        return f'<svg class="sl {cls}" viewBox="0 0 {2*T} {H}" focusable="false">{body}<g transform="translate({T} 0)">{body}</g></svg>'
    defs = ('<svg width="0" height="0" style="position:absolute"><defs>'
            '<linearGradient id="kg1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D3DCE9"/><stop offset="1" stop-color="#B4C4DB"/></linearGradient>'
            '<linearGradient id="kg2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5E86C2"/><stop offset=".55" stop-color="#2B5FA8"/><stop offset="1" stop-color="#17386B"/></linearGradient>'
            '</defs></svg>')
    return ('<div class="sky" aria-hidden="true">' + defs + svg('l1', f'<path fill="url(#kg1)" d="{back}"/>') + svg('l2', f'<path fill="url(#kg2)" d="{mid}"/>')
            + svg('l3', f'<path fill="#0A1B33" d="{front}"/><g fill="#C9D3E0">{w}</g>') + '</div>')
herowaves = _silk()
skyline = _skyline()
def edge(pos, fill):
    return ''
related = ''.join(f'<a href="{u}">{t}</a>' for u, t in rn)
page = f'''<!doctype html><html lang="en-GB"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Commercial Lease Solicitor | Fixed Fee from £750 (light trial)</title>
<meta name="description" content="Preview of the light version of the commercial lease page. Not the live page.">
<meta name="robots" content="noindex,nofollow">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link rel="preload" as="image" href="/img/hero-commercial-lease-2609.jpg" fetchpriority="high">
<link rel="stylesheet" href="/css/light.css?v=20261217d"><script>document.documentElement.classList.add("js")</script>
{ld}
<link rel="icon" href="/logo-favicon.svg" type="image/svg+xml"></head>
<body class="lt">
<header class="lh"><div class="w">
<a class="brand" href="/"><img src="/logo-wordmark-navy.svg" alt="Western Legal" width="1092" height="78"></a>
<nav class="ln" aria-label="Main">
<button type="button" class="xbtn" aria-expanded="false" aria-controls="xmenu">Expertise <svg viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1.5l5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button>
<a class="lnk" href="/track-record">Track record</a><a class="lnk" href="/insights">Insights</a>
<span class="lang"><b>EN</b><a href="/de/commercial-lease-solicitor" lang="de">DE</a><a href="/fr/commercial-lease-solicitor" lang="fr">FR</a><a href="/ar/commercial-lease-solicitor" lang="ar">ع</a></span>
<a class="btn sm" href="#qq">Get a fixed fee quote</a>
</nav></div>
<i class="prog" aria-hidden="true"></i><div class="xmenu" id="xmenu" hidden><div class="w xgrid">{menu}</div></div>
</header>
<main>
<section class="hero"><div class="w hgrid">
<div class="hcopy">
<p class="crumb"><a href="/">Western Legal</a> / Commercial leases</p>
<h1><span class="ln1"><span>Commercial lease solicitor.</span></span> <span class="ln1"><span>Fixed fee.</span></span></h1>
<p class="lede">Your lease reviewed, negotiated or renewed in writing by a solicitor of England and Wales. <b>From £750, no VAT.</b></p>
<div class="qq" id="qq">
<form class="qqform" id="qqform" novalidate onsubmit="return false" data-mode="short:true" data-endpoint="/api/lead">
<div style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden" aria-hidden="true"><label>Leave this empty<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
<input type="text" name="name" placeholder="Your name" autocomplete="name" aria-label="Your name">
<input type="text" name="contact" placeholder="WhatsApp or email" aria-label="WhatsApp or email">
<input type="hidden" name="matter" value="Commercial lease, reviewing before signing">
<input type="hidden" name="short" value="true">
<button type="submit" class="btn qq-btn">Get my fixed fee quote</button>
</form>
<a class="btn ghost wa" href="{WA}" target="_blank" rel="noopener">{WAI}<span>Send your lease on WhatsApp</span></a>
<p class="micro">Replies within the hour in business hours.</p>
</div>
<p class="trust"><a href="https://uk.trustpilot.com/review/westernlegal.co.uk" target="_blank" rel="noopener">Rated <span role="img" aria-label="5 stars">★★★★★</span> on Trustpilot</a><span>Solicitor of England and Wales, SRA 641612</span></p>
</div>
<div class="hart" aria-hidden="true"><img src="/img/hero-commercial-lease-2609.jpg" alt="" fetchpriority="high" width="2816" height="1536"><img src="/img/hero-city.jpg" alt="" loading="lazy" decoding="async"><img src="/img/band-night-offices-windows.jpg" alt="" loading="lazy" decoding="async"></div>
</div>{herowaves}</section>

<section class="sec"><div class="w">
<h2 class="reveal">What we do</h2>
<p class="sub">Choose one to see what it covers and the fee.</p>
<div class="svcs">{svc}</div>
</div></section>

<section class="sec silver rv">{edge("top","#FFFFFF")}<div class="w"><h2 class="reveal">Rated five stars on Trustpilot</h2></div>
<div class="marq" tabindex="0" aria-label="Client reviews"><div class="mtrack">{rcards()}{rcards(True)}</div></div>
<div class="w"><p class="rvl"><a href="https://uk.trustpilot.com/review/westernlegal.co.uk" target="_blank" rel="noopener">Read every review on Trustpilot</a></p></div>{edge("bot","#FFFFFF")}
</section>

<section class="sec"><div class="w">
<h2 class="reveal">How it works</h2>
<ol class="steps draw"><li class="reveal"><b>Send the lease</b><span>Through the form or WhatsApp.</span></li><li class="reveal"><b>Get a fixed fee in writing</b><span>Usually within the hour.</span></li><li class="reveal"><b>Report in 3 working days</b><span>A marked up lease and a plain English report.</span></li></ol>
</div></section>

<section class="sec silver" id="fees">{edge("top","#FFFFFF")}<div class="w narrow">
<h2 class="reveal">More detail</h2>
<details class="fold reveal"><summary>See all fees</summary><div class="fold-b schedule">{fees_table}{fee_notes}{anchor}</div></details>
<details class="fold reveal"><summary>Common questions</summary><div class="fold-b faq">{faq}</div></details>
<details class="fold reveal"><summary>Related pages and guides</summary><div class="fold-b rel">{related}</div></details>
</div></section>

<section class="sec close"><div class="w">
<h2 class="reveal">Send your lease. Get a fixed fee in writing.</h2>
<div class="cta reveal"><a class="btn" href="#qq">Get my fixed fee quote</a><a class="btn ghost wa" href="{WA}" target="_blank" rel="noopener">{WAI}<span>WhatsApp</span></a></div>
</div>
{skyline}</section>
</main>
<footer class="lf"><div class="w">
<img class="flogo" src="/logo-wordmark-cream.svg" alt="Western Legal" width="1092" height="78" loading="lazy">
<details class="fold freg"><summary>Company and regulatory information</summary><div class="fold-b"><p>{reg}</p><p>{truemark}</p></div></details>
<p class="flinks"><a href="/privacy">Privacy</a><a href="/terms">Terms</a><a href="/complaints">Complaints</a><a href="/about">About</a><a href="/contact">Contact</a></p>
<p class="fsm">© 2026 Western Legal Corporation Limited. Legal services are provided by Santosh Pandey, Solicitor of England and Wales (SRA No. 641612). Western Legal Corporation Limited is not itself authorised by the Solicitors Regulation Authority; regulation is personal to the solicitor.</p>
</div></footer>
<nav class="abar" aria-label="Quick actions"><a href="{WA}" target="_blank" rel="noopener">WhatsApp</a><a class="p" href="#qq">Get a quote</a></nav>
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
open('preview-light.html', 'w').write(page)
print('ok', len(page), len(cols), len(rn), len(faq), len(fees_table))
