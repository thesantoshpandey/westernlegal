#!/usr/bin/env python3
"""Ad landing pages under /a/<slug>. One page per search term cluster, built from LANES below.
Not indexed, not in the sitemap, not in llms.txt: these exist for paid clicks only.
Prices are read from prices.json (run build_prices.py first) so a landing page can never quote a stale fee.
Variant B (?v=b) hides the price line in the first screen; the analytics events carry the variant."""
import json, html as H, os, re

PRICES = json.load(open('prices.json'))
def price(page, startswith):
    rows = [r for r in PRICES['rows'] if r.get('page') == page and r['product'].lower().startswith(startswith.lower())] if 'rows' in PRICES else []
    if not rows: raise SystemExit(f'price not found: {page} {startswith}')
    return rows[0]

WA = '447822014066'
LANES = {
 'commercial-lease-solicitor': dict(
   title='Commercial lease solicitor, fixed fee in writing',
   term='commercial lease solicitor',
   h1='Need a commercial lease solicitor?',
   sub='Fixed fee, in writing, fast. A solicitor of England and Wales reviews or negotiates your lease remotely, with the fee agreed before anything starts.',
   matter='Commercial lease, reviewing before signing',
   page='/commercial-lease-solicitor',
   lead=('Lease review & risk report', 'Lease review & risk report (tenant or landlord)'),
   fees=[('Lease review & risk report','Lease review & risk report (tenant or landlord)'),('New lease or renewal','New lease or renewal, settled to agreed form'),('Completion handled by us, rent up to £30,000','Completion handled by us, annual rent up to £30,000'),('Licence to assign, underlet or alter','Licence to assign, underlet or alter, advised and negotiated'),('Variation or surrender','Variation or surrender, advised and negotiated'),('Heads of terms','Heads of terms, drafted or reviewed')],
   steps=[('Send the lease','Attach the draft lease or heads of terms with the form, or on WhatsApp. One line on what you need is enough.'),('Fixed fee in writing','You receive the fee and the scope by email, usually within the hour in business hours. Nothing starts until you accept it.'),('Advice in writing','Marked up lease and a plain English report on repair, rent review, break, alienation and guarantee. Most work done the same day.')],
   faqs=[('Do I need a solicitor for a commercial lease?','A lease is often a five to ten year liability worth many multiples of the fee. Repair clauses, rent review, break conditions and personal guarantees are negotiable before signature and almost never after.'),('Is the fee really fixed?','Yes. It is agreed in writing before any work begins and does not change after you accept it. No VAT is charged.'),('Do we need to meet or speak?','No. The work is handled entirely in writing, by email and WhatsApp, anywhere in England and Wales.')],
   wa_text='Hi, I need a commercial lease solicitor. I saw your ad.',
   img=('/img/hero-commercial-lease-2609.jpg','A commercial office building under fit out'),
 ),
}

def page_html(slug, L):
    lead = price(L['page'], L['lead'][1])
    fee_rows = ''.join(f'<div class="fee-row"><span>{H.escape(name)}</span><b>{H.escape(price(L["page"], prod)["fee"])}</b></div>' for name, prod in L['fees'])
    steps = ''.join(f'<div class="step"><span class="n">{i+1}</span><b>{H.escape(a)}</b><p>{H.escape(b)}</p></div>' for i,(a,b) in enumerate(L['steps']))
    faqs = ''.join(f'<details><summary>{H.escape(q)}</summary><p>{H.escape(a)}</p></details>' for q,a in L['faqs'])
    wa = f'https://wa.me/{WA}?text=' + re.sub(r'[^A-Za-z0-9%]', lambda m: '%%%02X' % ord(m.group()), L['wa_text'])
    canonical = f'https://westernlegal.co.uk{L["page"]}'
    return f'''<!doctype html><html lang="en-GB"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{H.escape(L['title'])} | Western Legal</title>
<meta name="description" content="{H.escape(L['sub'])}">
<meta name="robots" content="noindex,nofollow,noarchive">
<link rel="canonical" href="{canonical}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/wl.css?v=20261204a">
<style>
.lp header.site .wrap{{min-height:64px}}
.lp .wa-top{{display:inline-flex;align-items:center;gap:8px;color:var(--gold);font-weight:600;font-size:15px;text-decoration:none;white-space:nowrap}}
.lp .wa-top svg{{width:20px;height:20px;fill:var(--gold)}}
.lp .hero{{padding:44px 0 40px}}
.lp .hero .wrap{{grid-template-columns:1.1fr .9fr;gap:48px;align-items:start}}
.lp h1{{font-size:clamp(30px,4.2vw,48px);line-height:1.08}}
.lp .hero p.lede{{margin-top:16px;font-size:17.5px;text-align:justify}}
.lp .promises{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:26px}}
.lp .promises div{{border:1px solid rgba(232,181,74,.35);border-radius:4px;padding:14px 14px 12px}}
.lp .promises b{{display:block;color:var(--gold);font-size:15px;margin-bottom:4px}}
.lp .promises span{{font-size:13px;color:#C3D0E2;line-height:1.45;display:block}}
.lp .proofrow{{margin-top:22px;font-family:var(--mono);font-size:12.5px;color:#C3D0E2;line-height:1.7}}
.lp .proofrow a{{color:var(--gold);text-decoration:none}}
.lp .lp-art{{margin-top:24px;border:1px solid rgba(232,181,74,.35);border-radius:6px;overflow:hidden}}
.lp .lp-art img{{display:block;width:100%;height:230px;object-fit:cover}}
.lp .qq{{display:block;order:0;margin:0;border:1px solid rgba(232,181,74,.45);border-radius:6px;padding:22px 22px 18px;background:rgba(255,255,255,.03)}}
.lp .qq-head{{font-size:21px;font-weight:600;color:#fff;margin-bottom:4px}}
.lp .qq-sub{{font-size:13.5px;color:#C3D0E2;margin-bottom:14px}}
.lp .qq-fee{{color:var(--gold);font-weight:700;font-size:18px;margin-bottom:4px}}
.lp .qq-scope{{font-size:13px;color:#C3D0E2;margin-bottom:12px;line-height:1.5}}
.lp .qq-proof{{color:#A9B7CC;font-size:12px;line-height:1.5;margin-bottom:12px}}
.lp .qqform{{display:flex;flex-direction:column;gap:9px;margin:0}}
.lp .qqform input[type=text],.lp .qqform textarea{{width:100%;padding:13px 14px;font-size:16px;border-radius:2px;background:rgba(255,255,255,.06);border:1px solid rgba(232,181,74,.3);color:#F5F3EE;box-sizing:border-box;font-family:inherit;margin:0}}
.lp .qqform input::placeholder,.lp .qqform textarea::placeholder{{color:#8FA3C0}}
.lp .qqform input:focus,.lp .qqform textarea:focus{{border-color:#E8B54A;outline:none}}
.lp .qq-btn{{width:100%;padding:15px 14px;font-size:16px;font-weight:600;margin:2px 0 0}}
.lp .qq-micro{{color:#A9B7CC;font-size:12.5px;margin:8px 0 0;text-align:center}}
.lp .qq-wa{{display:block;margin:10px 0 0;font-size:13.5px;color:#C3D0E2;text-align:center}}
.lp .qq-wa a{{color:var(--gold);text-decoration:underline;text-underline-offset:2px}}
.lp .qq-ok{{color:#E8B54A;font-size:14.5px;line-height:1.55;padding:14px 0}}
.lp .qq-err{{color:#E8B54A;font-size:13px;margin:6px 0 0}}
html.vb .lp .qq-fee,html.vb .lp .qq-scope{{display:none}}
.lp .qq-fixed{{display:none;color:var(--gold);font-weight:700;font-size:16px;margin-bottom:12px}}
html.vb .lp .qq-fixed{{display:block}}
.lp section{{padding:48px 0}}
.lp .fee-table{{max-width:760px;margin:22px auto 0;border:1px solid var(--rule);border-radius:6px;overflow:hidden}}
.lp .fee-row{{display:flex;justify-content:space-between;gap:20px;padding:14px 18px;border-top:1px solid var(--rule);font-size:15.5px}}
.lp .fee-row:first-child{{border-top:0}}
.lp .fee-row b{{color:var(--gold);white-space:nowrap}}
.lp .steps{{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:26px}}
.lp .step .n{{display:inline-block;width:30px;height:30px;line-height:30px;text-align:center;border:1px solid var(--gold);color:var(--gold);border-radius:50%;font-family:var(--mono);font-size:13px;margin-bottom:10px}}
.lp .step b{{display:block;margin-bottom:6px}}
.lp .step p{{font-size:15px;text-align:justify}}
.lp details{{border-top:1px solid var(--rule);padding:14px 0}}
.lp details:last-child{{border-bottom:1px solid var(--rule)}}
.lp summary{{cursor:pointer;font-weight:600;font-size:16px}}
.lp details p{{margin-top:10px;font-size:15px;text-align:justify}}
.lp footer.site{{padding:30px 0}}
.lp footer.site .cols{{grid-template-columns:1fr}}
.lp .legal-line{{font-size:12.5px;line-height:1.6;color:#B7C4D6;max-width:820px}}
@media(max-width:860px){{.lp .hero{{padding:22px 0 30px}}.lp .hero .wrap{{display:flex;flex-direction:column;gap:0}}.lp .hero .wrap>div:first-child{{display:contents}}.lp .eyebrow{{order:0;display:block;margin-bottom:10px}}.lp h1{{order:1;font-size:30px}}.lp .hero p.lede{{order:2;margin-top:10px}}.lp .qq{{order:3;margin-top:16px}}.lp .promises{{order:4;margin-top:18px}}.lp .proofrow{{order:5;margin-top:14px}}.lp .lp-art{{order:6;margin-top:18px}}.lp .lp-art img{{height:190px}}.lp .promises{{grid-template-columns:1fr 1fr 1fr;gap:8px}}.lp .promises div{{padding:10px}}.lp .promises b{{font-size:13.5px}}.lp .promises span{{font-size:12px}}.lp .steps{{grid-template-columns:1fr}}.lp .hero p.lede{{font-size:16px}}.lp .qq{{padding:18px 16px 14px}}.lp .wa-top span{{display:none}}}}
</style>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}(function(){{var c=null;try{{c=localStorage.getItem('wl_consent')}}catch(e){{}}if(!c)document.documentElement.classList.add('cpending');var g=(c==='accepted')?'granted':'denied';gtag('consent','default',{{ad_storage:g,analytics_storage:g,ad_user_data:g,ad_personalization:g,functionality_storage:'granted',security_storage:'granted',wait_for_update:500}});window.uetq=window.uetq||[];window.uetq.push('consent','default',{{ad_storage:g}});}})();</script><script async src="https://www.googletagmanager.com/gtag/js?id=AW-17980143249"></script><script>gtag('js',new Date());gtag('config','AW-17980143249');</script>
<script>(function(w,d,t,u,o){{w[u]=w[u]||[],o.ts=(new Date).getTime();var n=d.createElement(t);n.src="https://bat.bing.net/bat.js?ti="+o.ti+("uetq"!=u?"&q="+u:""),n.async=1,n.onload=n.onreadystatechange=function(){{var s=this.readyState;s&&"loaded"!==s&&"complete"!==s||(o.q=w[u],w[u]=new UET(o),w[u].push("pageLoad"),n.onload=n.onreadystatechange=null)}};var i=d.getElementsByTagName(t)[0];i.parentNode.insertBefore(n,i);}})(window,document,"script","uetq",{{ti:"343268376",enableAutoSpaTracking:true}});</script>
<script src="/js/consent.js?v=20261117a" defer></script><script src="/js/tracking.js?v=20261204a" defer></script>
<script>window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};(function(){{try{{var v=new URLSearchParams(location.search).get('v');if(v==='b')document.documentElement.classList.add('vb');window.va('beforeSend',function(e){{if(e&&e.url){{e.url+=(e.url.indexOf('?')>-1?'&':'?')+'variant='+(v==='b'?'b':'a');}}return e;}});}}catch(e){{}}}})();</script><script defer src="/_vercel/insights/script.js"></script>
</head><body class="lp">
<header class="site"><div class="wrap">
<a class="brand" href="/" aria-label="Western Legal"><img class="brandmark" src="/logo-wordmark-cream.svg" alt="Western Legal" width="1092" height="78" decoding="async"><small>Solicitors · England &amp; Wales · Ireland</small></a>
<a class="wa-top" href="{wa}" target="_blank" rel="noopener"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3C9.4 3 4 8.4 4 15c0 2.1.6 4.2 1.6 6L4 29l8.2-1.5c1.2.5 2.5.8 3.8.8 6.6 0 12-5.4 12-12S22.6 3 16 3zm0 21.8c-1.2 0-2.4-.3-3.5-.8l-.6-.3-4.9.9 1-4.7-.3-.6c-.9-1.6-1.4-3.4-1.4-5.3 0-5.4 4.4-9.8 9.8-9.8s9.8 4.4 9.8 9.8-4.5 10.8-9.9 10.8zm5.4-7.3c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.5-.5c.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5 0-.1-.7-1.7-1-2.3-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.3 5.2 4.6.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.3-.7.3-1.3.2-1.4-.1-.2-.3-.2-.6-.4z"/></svg><span>WhatsApp +44 7822 014 066</span></a>
</div></header>
<section class="hero"><div class="wrap">
<div>
<div class="eyebrow">{H.escape(L['term'])} · fixed fee</div>
<h1>{H.escape(L['h1'])}</h1>
<p class="lede">{H.escape(L['sub'])}</p>
<div class="promises">
<div><b>Fixed fee</b><span>Agreed in writing before work starts. The fee quoted is the fee paid. No VAT.</span></div>
<div><b>In writing</b><span>Advice by email, documents in days. No meetings, no calls, no attendance.</span></div>
<div><b>Fast</b><span>Replies within the hour in business hours. Most work done the same day.</span></div>
</div>
<div class="proofrow"><a href="https://uk.trustpilot.com/review/westernlegal.co.uk" target="_blank" rel="noopener">Rated ★★★★★ on Trustpilot</a> · Solicitor of England &amp; Wales, SRA 641612 · Solicitor (Ireland), S28750 · Remote across England and Wales</div>
<div class="lp-art"><img src="{L['img'][0]}" alt="{H.escape(L['img'][1])}" loading="eager" decoding="async"></div>
</div>
<div class="qq" id="qq">
<div class="qq-head">Get your fixed fee in writing</div>
<div class="qq-sub">One line on what you need. The fee and scope come back by email, usually within the hour.</div>
<div class="qq-fee">{H.escape(lead['product'])}: {H.escape(lead['fee'])} · No VAT</div><div class="qq-scope">{H.escape(lead['scope'])}</div>
<div class="qq-fixed">Fixed fee, quoted in writing within the hour · No VAT</div>
<form class="qqform" id="qqform" novalidate onsubmit="return false" data-mode="short:true" data-endpoint="/api/lead">
<div style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden" aria-hidden="true"><label>Leave this empty<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
<input type="text" name="name" placeholder="Your name" autocomplete="name" aria-label="Your name">
<input type="text" name="contact" placeholder="Email or WhatsApp number" autocomplete="email" aria-label="Email or WhatsApp number">
<textarea name="need" rows="2" maxlength="600" placeholder="What do you need? One line is enough (optional)" aria-label="What do you need (optional)"></textarea>
<input type="hidden" name="matter" value="{H.escape(L['matter'])}">
<input type="hidden" name="short" value="true">
<button type="submit" class="btn qq-btn">Get my fixed fee &rarr;</button>
<p class="qq-micro">No obligation. Nothing starts until you accept the written fee.</p>
</form>
<p class="qq-wa">Prefer WhatsApp? <a href="{wa}" target="_blank" rel="noopener">Message us now</a></p>
</div>
</div></section>
<section id="fees" class="tint"><div class="wrap">
<span class="kicker">Fees</span>
<h2>Fixed fees, no VAT.</h2>
<div class="fee-table">{fee_rows}</div>
<p style="font-size:13px;color:var(--slate);text-align:center;margin-top:12px">"From" is the base tier. Anything beyond the stated scope is quoted in writing before work.</p>
</div></section>
<section><div class="wrap">
<span class="kicker">How it works</span>
<h2>Three steps, all in writing.</h2>
<div class="steps">{steps}</div>
</div></section>
<section class="tint"><div class="wrap">
<span class="kicker">Questions</span>
<h2>Before you send the form.</h2>
<div style="max-width:760px;margin-top:18px">{faqs}</div>
</div></section>
<footer class="site"><div class="wrap"><div class="cols"><div>
<p class="legal-line">Western Legal is the trading name of Western Legal Corporation Limited, company number 10453250, 19 The Circle, Queen Elizabeth Street, London SE1 2JE. Work is carried out by Santosh Pandey, Solicitor of England and Wales (SRA 641612) and Solicitor (Ireland, S28750). <a href="/privacy">Privacy</a> · <a href="/terms">Terms</a> · <a href="/complaints">Complaints</a></p>
</div></div></div></footer>
<script src="/js/wl.js?v=20261204a" defer></script>
<a class="wa-float" href="{wa}" target="_blank" rel="noopener" aria-label="WhatsApp us now"><svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><path d="M16 3C9.4 3 4 8.4 4 15c0 2.1.6 4.2 1.6 6L4 29l8.2-1.5c1.2.5 2.5.8 3.8.8 6.6 0 12-5.4 12-12S22.6 3 16 3zm0 21.8c-1.2 0-2.4-.3-3.5-.8l-.6-.3-4.9.9 1-4.7-.3-.6c-.9-1.6-1.4-3.4-1.4-5.3 0-5.4 4.4-9.8 9.8-9.8s9.8 4.4 9.8 9.8-4.5 10.8-9.9 10.8zm5.4-7.3c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.5-.5c.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5 0-.1-.7-1.7-1-2.3-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.3 5.2 4.6.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.3-.7.3-1.3.2-1.4-.1-.2-.3-.2-.6-.4z"/></svg></a>
</body></html>'''

if __name__ == '__main__':
    os.makedirs('a', exist_ok=True)
    for slug, L in LANES.items():
        open(f'a/{slug}.html', 'w', encoding='utf-8').write(page_html(slug, L))
        print('built a/' + slug)
