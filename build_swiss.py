#!/usr/bin/env python3
"""Swiss pages (1 Dec 2026): /schweiz (German), /suisse (French), /switzerland (English).

Built from Santosh's Swiss pages brief of 1 December 2026 (Federal Office of Justice letter of the same day:
advice outside the court monopoly needs no federal authorisation), with tax, structuring and corporate work
added at his instruction. Each page stands on its own and links to the other two by hreflang.

Rules carried in the copy: titles are Solicitor (England and Wales), Solicitor (Ireland), Advocate (India),
never a Swiss or French professional title and never the plain English word for one; Western Legal is a legal
services company; every figure is a published UK product price in GBP (prices.json), and a Swiss product with
no published price shows no figure. Swiss law points checked in Laude Europe on 1 Dec 2026: OR 777 and 629
(formation by public deed), OR 216 (land sale by public deed), MSchG 42 (Swiss service address), AIG 19
(admission of the self employed), BGG 40 (only civil and criminal matters are reserved at the Federal Supreme
Court). Run: python3 build_swiss.py"""
import importlib.util, json, re, html

spec = importlib.util.spec_from_file_location('ml', 'make_lang.py')
ml = importlib.util.module_from_spec(spec); spec.loader.exec_module(ml)

V_CSS, V_WL, MARK = ml.V_CSS, '20261201a', 'WL-2026-12-01'
HEAD_TRACK = re.sub(r'consent\.js\?v=\w+', 'consent.js?v=20261213a', ml.HEAD_TRACK)
SITE = 'https://westernlegal.co.uk'
PAGES = [('de-CH', 'schweiz'), ('fr-CH', 'suisse'), ('en-CH', 'switzerland')]
S5 = ml.S5
MAIL = ml.MAIL
SRA = ml.SRA
RULES = ml.RULES

EXTRA = """<style>
body.lx .lsw{font-size:13px;letter-spacing:.04em;margin-left:10px}
body.lx .lsw a{color:#FFFFFF;text-decoration:underline;display:inline}
body.lx .enblock{border:1px solid var(--gold);padding:26px 26px 22px;max-width:760px;background:rgba(217,222,230,.05)}
body.lx .enblock h2{margin-top:0}
body.lx .enblock p{font-size:17px;line-height:1.6;margin:0 0 16px}
body.lx .lede.creds{font-weight:600}
body.lx h1,body.lx h2,body.lx h3{hyphens:manual;-webkit-hyphens:manual}
body.lx footer .lsw{display:block;margin:0 0 10px}
</style>"""

def esc(x): return html.escape(x, quote=True)

def table(head, rows):
    h = f'<thead><tr><th>{head[0]}</th><th>{head[1]}</th><th style="text-align:right">{head[2]}</th></tr></thead>'
    b = ''.join(f'<tr><td><b>{a}</b></td><td style="color:var(--slate);font-size:14px">{c}</td>'
                f'<td class="fee" style="text-align:right;white-space:nowrap"><b>{f}</b></td></tr>' for a, c, f in rows)
    return f'<table>{h}<tbody>{b}</tbody></table>'

def offers(P):
    out = []
    for s in P['sections']:
        for name, desc, fee in s.get('rows', []):
            m = re.search(r'£([\d,]+)', fee)
            if m:
                out.append({'@type': 'Offer', 'name': re.sub(r'<[^>]+>', '', name), 'price': m.group(1).replace(',', ''), 'priceCurrency': 'GBP',
                            'description': re.sub(r'<[^>]+>', '', desc)})
    return out[:10]

def section(s, P):
    if s.get('block'):   # the advice in English block, on all three pages
        return (f'<section class="jsec" id="{s["id"]}"><div class="wrap"><div class="enblock"><span class="kicker">{s["kicker"]}</span>'
                f'<h2>{s["h2"]}</h2><p>{s["text"]}</p><a class="btn tape" href="#qq">{P["form"]["btn"]}</a></div></div></section>')
    return (f'<section class="jsec" id="{s["id"]}"><div class="wrap"><span class="kicker">{s["kicker"]}</span><h2>{s["h2"]}</h2>'
            f'<p class="sub">{s["sub"]}</p><div class="schedule">{table(P["thead"], s["rows"])}<p class="fee-confirm">{P["confirm"]}</p></div></div></section>')

def build(P):
    lang, slug = P['lang'], P['slug']; url = f'{SITE}/{slug}'
    schema = {'@context': 'https://schema.org', '@type': 'ProfessionalService', 'name': 'Western Legal', 'url': url, 'inLanguage': lang,
              'description': P['desc'],
              'address': {'@type': 'PostalAddress', 'streetAddress': '19 The Circle, Queen Elizabeth Street', 'addressLocality': 'London', 'postalCode': 'SE1 2JE', 'addressCountry': 'GB'},
              'areaServed': {'@type': 'Country', 'name': 'Switzerland'}, 'availableLanguage': ['de', 'fr', 'en'], 'makesOffer': offers(P)}
    crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Western Legal', 'item': SITE + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': P['crumb'], 'item': url}]}
    alts = ''.join(f'<link rel="alternate" hreflang="{h}" href="{SITE}/{s}">' for h, s in PAGES) + f'<link rel="alternate" hreflang="x-default" href="{SITE}/switzerland">'
    lsw = ' · '.join(f'<a href="/{s}" hreflang="{h}" lang="{h[:2]}">{P["langnames"][h[:2]]}</a>' for h, s in PAGES if s != slug)
    F = P['form']
    secs = ''.join(section(s, P) for s in P['sections'])
    steps = ''.join(f'<div><b>{t}</b>{d}</div>' for t, d in P['how']['steps'])
    imp = P['imp']
    imp_html = f'<div class="imp"><h3>{imp["h"]}</h3><p>' + '<br>'.join(f'{k}: {v}' for k, v in imp['rows']) + '</p></div>'
    footer = (f'<footer class="site"><div class="wrap"><p class="lsw">{lsw}</p><p class="reg">{P["footer"]} '
              f'<a style="display:inline" href="/privacy">{P["links"][0]}</a> · <a style="display:inline" href="/terms">{P["links"][1]}</a> · '
              f'<a style="display:inline" href="/complaints">{P["links"][2]}</a>. 真 {MARK}</p></div></footer>')
    page = f'''<!doctype html><html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(P["title"])}</title><meta name="description" content="{esc(P["desc"])}">
<meta name="robots" content="index,follow">
<link rel="canonical" href="{url}">{alts}
<meta property="og:title" content="{esc(P["title"])}"><meta property="og:description" content="{esc(P["desc"])}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:locale" content="{P["locale"]}">
<meta property="og:site_name" content="Western Legal">
<meta property="og:image" content="{SITE}/img/hero-city.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="content-version" content="真 {MARK}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
<link rel="preload" as="image" href="/img/hero-city.jpg" fetchpriority="high">
<link rel="stylesheet" href="/css/wl.css?v=20261217b{V_CSS}"><script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script><script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script><link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2"><meta name="theme-color" content="#13294B">{HEAD_TRACK}{ml.STYLE}{EXTRA}</head>
<body class="lx">
<header class="site"><div class="wrap">
<a class="brand" href="/{slug}"><img class="brandmark" src="/logo-wordmark-cream.svg" alt="Western Legal" width="1092" height="78" decoding="async"><small>{P["brandsmall"]}</small></a>
<nav class="main"><a class="btn" href="#qq"><span class="bl">{P["navbtn"]}</span><span class="bs">{P["navbtn_s"]}</span></a></nav>
</div></header>
<section class="hero"><div class="wrap">
<div>
<div class="eyebrow">{P["eyebrow"]}<span class="lsw">{lsw}</span></div>
<h1><span class="h1l">{P["h1"]}</span><span class="h1s">{P["h1"]}</span></h1>{ml.tpline(lang)}
<p class="lede creds" style="order:2;margin-top:12px">{P["creds"]}</p>
<p class="ennote">{P["note"]}</p>
<div class="qq" id="qq">
<div class="qq-fee">{F["fee"]}</div>
<div class="qq-proof">{F["proof"]}</div>
<form class="qqform" id="qqform" novalidate onsubmit="return false" data-mode="short:true" data-endpoint="/api/lead">
<div style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden" aria-hidden="true"><label>Leave this empty<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
<input type="text" name="name" placeholder="{esc(F["name"])}" autocomplete="name" aria-label="{esc(F["name"])}">
<input type="text" name="contact" placeholder="{esc(F["contact"])}" autocomplete="email" aria-label="{esc(F["contact"])}">
<textarea name="need" rows="2" maxlength="600" placeholder="{esc(F["need"])}" aria-label="{esc(F["need_label"])}"></textarea>
<input type="hidden" name="matter" value="{P["matter"]}">
<input type="hidden" name="lang" value="{lang[:2]}">
<input type="hidden" name="short" value="true">
<button type="submit" class="btn qq-btn">{F["btn"]} &rarr;</button>
<p class="qq-micro">{F["micro"]}</p>
</form>
<p class="qq-wa">{F["wa"]} <a href="https://wa.me/447822014066" target="_blank" rel="noopener">{F["wa_link"]}</a></p>
</div>
</div>
<div class="art"><img class="photo" src="/img/hero-city.jpg" alt="{esc(P["img_alt"])}" fetchpriority="high" loading="eager" width="1400" height="933"></div>
</div></section>
{secs}
<section class="jsec" id="how"><div class="wrap"><span class="kicker">{P["how"]["kicker"]}</span><h2>{P["how"]["h2"]}</h2>
<div class="steps3">{steps}</div>
<p class="scope" style="margin-top:28px">{P["company"]}</p>
{imp_html}
<p style="margin-top:22px"><a class="btn tape" href="#qq">{F["btn"]}</a></p>
</div></section>
{footer}
<script src="/js/wl.js?v=20261217a{V_WL}" defer></script>
<a class="wa-float" href="https://wa.me/447822014066" target="_blank" rel="noopener" aria-label="WhatsApp"><svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><path d="M16 3C9.4 3 4 8.4 4 15c0 2.1.6 4.2 1.6 6L4 29l8.2-1.5c1.2.5 2.5.8 3.8.8 6.6 0 12-5.4 12-12S22.6 3 16 3zm0 21.8c-1.2 0-2.4-.3-3.5-.8l-.6-.3-4.9.9 1-4.7-.3-.6c-.9-1.6-1.4-3.4-1.4-5.3 0-5.4 4.4-9.8 9.8-9.8s9.8 4.4 9.8 9.8-4.5 9.8-9.8 9.8zm5.4-7.3c-.3-.1-1.7-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.2-.5-2.3-1.4-.9-.8-1.4-1.7-1.6-2-.2-.3 0-.5.1-.6l.4-.5c.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.4s1 2.8 1.2 3c.1.2 2 3.1 4.9 4.3.7.3 1.2.5 1.6.6.7.2 1.3.2 1.8.1.6-.1 1.7-.7 1.9-1.4.2-.7.2-1.2.2-1.4-.1-.1-.3-.2-.6-.3z" fill="#fff"/></svg></a>
</body></html>
'''
    open(f'{slug}.html', 'w', encoding='utf-8').write(page)
    return page


NAMES = {'de': 'Deutsch', 'fr': 'Français', 'en': 'English'}
LP = '<a href="https://uk.trustpilot.com/review/westernlegal.co.uk" target="_blank" rel="noopener">Trustpilot</a>'

# ---------------------------------------------------------------------------------------------- German
DE = dict(
    lang='de-CH', slug='schweiz', locale='de_CH', crumb='Schweiz', langnames=NAMES,
    title='Schriftliche Rechtsberatung für Unternehmen in der Schweiz',
    desc='GmbH oder AG gründen, Aktionärbindungsvertrag, Verträge, Geschäftsmiete, Bewilligungen, Marken und Steuern. Schriftlich, Bericht innert 24 Stunden.',
    brandsmall='Solicitor (England und Wales) · London', navbtn='Festpreis anfragen', navbtn_s='Angebot',
    eyebrow='Schweiz', h1='Schriftliche Rechtsberatung für Unternehmen in der Schweiz.',
    creds='Solicitor (England und Wales), Solicitor (Irland), Advocate (Indien). Bericht innert 24 Stunden, keine Termine.',
    note='Anfragen und Unterlagen auf Deutsch, Französisch oder Englisch. Schriftliche Beratung auf Deutsch oder Englisch; massgeblich ist die englische Fassung.',
    img_alt='Die City of London von oben', matter='Switzerland desk enquiry (de)',
    thead=['Leistung', 'Umfang', 'Preis'],
    confirm=('Ihr Festpreis wird schriftlich bestätigt, sobald wir Ihre Unterlagen gesehen haben. '
             'Bei Zahlung innerhalb von 24 Stunden nach dieser Bestätigung gilt der ermässigte Preis.'),
    form=dict(fee='Aktionärbindungsvertrag ab £1,650 · ohne MWST',
              proof='Solicitor (England und Wales) · SRA 641612 · Solicitor (Irland) · S28750 · Advocate (Indien)',
              name='Ihr Name (Firma)', contact='Mailadresse oder WhatsApp Nummer',
              need='Worum geht es? Ein Satz genügt (optional)', need_label='Worum geht es (optional)',
              btn='Festpreisangebot anfordern', micro='Antwort innerhalb einer Stunde während der britischen Geschäftszeiten.',
              wa='Lieber per WhatsApp?', wa_link='Hier schreiben'),
    sections=[
        dict(id='gesellschaft', kicker='Gesellschaften, Aktionäre, Struktur', h2='GmbH oder AG gründen, strukturieren und absichern.',
             sub=('Die meisten Anfragen aus der Schweiz betreffen die eigene Gesellschaft. Wir beraten zur Wahl zwischen GmbH und AG und zur Struktur der Gruppe, '
                  'entwerfen Statuten und Aktionärbindungsvertrag und bereiten die Anmeldung beim Handelsregister vor. Der Errichtungsakt selbst wird vor einem Schweizer Notar '
                  'öffentlich beurkundet (Art. 777 und 629 OR); wir bereiten alles vor, was zum Notar geht. Beratung zu M&amp;A und Due Diligence gehört ebenfalls dazu.'),
             rows=[('Aktionärbindungsvertrag', 'Unter den Aktionären einer AG oder den Gesellschaftern einer GmbH: Stimmbindung, Vorkaufsrechte, Mitverkaufsrecht und Mitnahmepflicht (Tag along, Drag along), Pattsituationen, Bewertung beim Ausstieg.', 'ab £1,650'),
                   ('Statuten einer GmbH oder AG', 'Entwurf oder Prüfung der Statuten, abgestimmt auf den Aktionärbindungsvertrag.', 'Festpreis schriftlich'),
                   ('Struktur: GmbH oder AG, Holding, Tochter oder Zweigniederlassung', 'Schriftliche Empfehlung zur Rechtsform und zur Struktur der Gruppe, auch für Gründer aus dem Ausland.', 'Festpreis schriftlich'),
                   ('Gründung vorbereitet bis zum Handelsregister', 'Statuten, Unterlagen für den Notar und Anmeldung beim Handelsregister. Den Errichtungsakt beurkundet ein Schweizer Notar.', 'Festpreis schriftlich'),
                   ('Beschlüsse und Protokolle', 'Beschlüsse und Protokolle von Verwaltungsrat, Geschäftsführung, Generalversammlung oder Gesellschafterversammlung.', 'ab £295'),
                   ('Term Sheet oder Absichtserklärung', 'Entworfen oder geprüft, bevor die Verhandlung über den Vertrag beginnt.', 'ab £650'),
                   ('M&amp;A und Due Diligence', 'Beratung beim Kauf oder Verkauf von Anteilen oder eines Unternehmens, Due Diligence mit schriftlichem Bericht.', 'Festpreis schriftlich')]),
        dict(id='englisch', block=True, kicker='Auf Englisch', h2='Rechtsberatung auf Englisch',
             text=('Ein Solicitor (England und Wales) berät Sie auf Englisch zu Verträgen, Gesellschaften und Bewilligungen, '
                   'nach schweizerischem und nach englischem Recht. Schriftlich, innert 24 Stunden.')),
        dict(id='vertraege', kicker='Verträge und Geschäftsmiete', h2='Handelsverträge und Geschäftsmietverträge.',
             sub=('Prüfung und Entwurf von Handelsverträgen und von Mietverträgen für Geschäftsräume, nach schweizerischem oder nach englischem Recht. '
                  'Das schweizerische Mietrecht ist eingeschlossen.'),
             rows=[('Vertragsprüfung mit Änderungen', 'Vertriebsvertrag, Liefervertrag, Lizenzvertrag oder Dienstleistungsvertrag, mit schriftlichem Risikobericht und Änderungen.', 'ab £595'),
                   ('Individueller Handelsvertrag', 'Nach Ihren kaufmännischen Bedingungen entworfen.', 'ab £1,250'),
                   ('Allgemeine Geschäftsbedingungen', 'AGB für Kunden oder Lieferanten.', 'ab £650'),
                   ('Geheimhaltungsvereinbarung (NDA)', 'Entwurf oder Prüfung.', 'ab £245'),
                   ('Geschäftsmietvertrag geprüft', 'Mietvertrag für Geschäftsräume geprüft, mit schriftlichem Bericht zu Mietzins, Dauer, Optionen, Unterhalt und Rückgabe.', 'ab £750'),
                   ('Geschäftsmietvertrag verhandelt', 'Neuer Mietvertrag oder Verlängerung, verhandelt bis zur vereinbarten Fassung.', 'ab £1,450')]),
        dict(id='bewilligungen', kicker='Bewilligungen für Unternehmen', h2='Arbeitsbewilligungen und Aufenthaltsbewilligungen für Arbeitgeber und Selbständige.',
             sub=('Für Arbeitgeber, die jemanden aus dem Ausland anstellen, und für Selbständige und Gründer: Bewilligungsgesuche, Businesspläne für die Zulassung '
                  'zur selbständigen Erwerbstätigkeit (Art. 19 AIG) und Beratung zu den Bewilligungen B und L. Vertretung vor dem SEM und, in Verfahren des öffentlichen Rechts, '
                  'vor den eidgenössischen Gerichten. Dieses Angebot richtet sich an Unternehmen und Selbständige, nicht an Privatpersonen.'),
             rows=[('Bewilligungsgesuch für eine Anstellung', 'Gesuch und Unterlagen für eine Fachkraft aus dem Ausland, für den Arbeitgeber vorbereitet.', 'Festpreis schriftlich'),
                   ('Businessplan nach Art. 19 AIG', 'Für Gründer und Selbständige, die eine Zulassung zur selbständigen Erwerbstätigkeit beantragen.', 'Festpreis schriftlich'),
                   ('Beratung zur Bewilligung B oder L', 'Welche Bewilligung für eine Anstellung oder für einen Gründer in Frage kommt, schriftlich.', 'Festpreis schriftlich'),
                   ('Vertretung vor dem SEM', 'Schriftliche Eingaben an das Staatssekretariat für Migration; in Verfahren des öffentlichen Rechts auch vor den eidgenössischen Gerichten.', 'Festpreis schriftlich')]),
        dict(id='marken', kicker='Marken', h2='Schweizer Marken anmelden und verteidigen.',
             sub=('Markenanmeldung in der Schweiz und Verfahren vor dem Eidgenössischen Institut für Geistiges Eigentum (IGE). Wer in der Schweiz keinen Wohnsitz oder Sitz hat, '
                  'muss ein Zustellungsdomizil in der Schweiz bezeichnen (Art. 42 MSchG); wir organisieren es.'),
             rows=[('Schweizer Markenanmeldung', 'Anmeldung beim IGE mit dem Verzeichnis der Waren und Dienstleistungen.', 'Festpreis schriftlich'),
                   ('Verfahren vor dem IGE', 'Beanstandungen, Widerspruchsverfahren und Eintragung von Änderungen.', 'Festpreis schriftlich'),
                   ('Zustellungsdomizil in der Schweiz', 'Für Inhaber ohne Wohnsitz oder Sitz in der Schweiz organisiert.', 'Festpreis schriftlich')]),
        dict(id='datenschutz', kicker='Datenschutz', h2='DSG und DSGVO für Schweizer Unternehmen.',
             sub=('Beratung nach dem Bundesgesetz über den Datenschutz (DSG) und, wenn Sie Kunden in der EU oder im Vereinigten Königreich haben, '
                  'nach der DSGVO und dem UK GDPR.'),
             rows=[('Datenschutzberatung', 'Schriftliche Antwort zu DSG und DSGVO für Ihr Unternehmen.', 'ab £395'),
                   ('Datenschutzerklärung', 'Datenschutzerklärung und Verzeichnis der Bearbeitungstätigkeiten nach DSG und DSGVO.', 'ab £595'),
                   ('Vertrag über die Auftragsbearbeitung', 'Mit Dienstleistern und Kunden, nach DSG und DSGVO.', 'ab £550'),
                   ('Datenbekanntgabe ins Ausland', 'Übermittlung in die EU, ins Vereinigte Königreich oder in Drittstaaten, mit den nötigen Garantien.', 'ab £750')]),
        dict(id='immobilien', kicker='Immobilien', h2='Immobilien in der Schweiz kaufen.',
             sub=('Beratung beim Kauf, Due Diligence und Fragen zur Lex Koller (Erwerb von Grundstücken durch Personen im Ausland). Der Kaufvertrag über ein Grundstück '
                  'bedarf der öffentlichen Beurkundung (Art. 216 OR) und wird vor einem Notar abgeschlossen; wir beraten und prüfen vorher.'),
             rows=[('Beratung beim Kauf', 'Kaufvertrag, Bedingungen und Risiken, schriftlich, bevor Sie beim Notar unterzeichnen.', 'Festpreis schriftlich'),
                   ('Due Diligence einer Liegenschaft', 'Grundbuch, Dienstbarkeiten, Mietverträge und Unterlagen geprüft, mit schriftlichem Bericht.', 'Festpreis schriftlich'),
                   ('Lex Koller', 'Ob für Ihren Erwerb eine Bewilligung nötig ist, schriftlich beantwortet.', 'Festpreis schriftlich')]),
        dict(id='steuern', kicker='Steuern und Strukturierung', h2='Steuerliche Beratung und Strukturierung.',
             sub=('Schriftliche Stellungnahmen zu Steuerfragen von Gesellschaften und Gruppen: Struktur und Holding, Verrechnungspreise, Doppelbesteuerungsabkommen, '
                  'die steuerlichen Folgen einer Gründung, eines Kaufs oder eines Wegzugs. Wir erstellen Stellungnahmen, keine Steuererklärungen.'),
             rows=[('Steuerliche Stellungnahme, eine Frage', 'Eine Frage, schriftlich beantwortet, mit den massgeblichen Bestimmungen.', 'Festpreis schriftlich'),
                   ('Verrechnungspreise oder Konzernstruktur', 'Stellungnahme zur Struktur, zu konzerninternen Verträgen und Preisen.', 'Festpreis schriftlich'),
                   ('Doppelbesteuerung', 'Schweiz und Vereinigtes Königreich oder ein anderer Staat: welches Abkommen gilt und was daraus folgt.', 'Festpreis schriftlich')]),
    ],
    how=dict(kicker='So läuft es ab', h2='Alles schriftlich. Keine Termine.', steps=[
        ('1. Anfrage senden', 'Name, Kontakt und ein Satz zu Ihrem Anliegen über das Formular oben.'),
        ('2. Festpreis schriftlich', 'Umfang und Festpreis erhalten Sie schriftlich. Das Angebot gilt 30 Tage.'),
        ('3. Bericht innert 24 Stunden', 'Nach Zahlung erhalten Sie den schriftlichen Bericht innert 24 Stunden nach Beauftragung. Keine Termine, keine Besprechungen.')]),
    company=('Western Legal Corporation Limited ist ein Rechtsdienstleistungsunternehmen mit Sitz in London (eingetragen in England und Wales, Nummer 10453250, '
             '19 The Circle, Queen Elizabeth Street, London SE1 2JE). Die Arbeit übernimmt Santosh Pandey, Solicitor (England und Wales), Solicitor (Irland), Advocate (Indien). '
             'Die Western Legal Corporation Limited ist selbst nicht von der Solicitors Regulation Authority zugelassen; die berufsrechtliche Aufsicht betrifft den Solicitor persönlich.'),
    imp=dict(h='Anbieterkennzeichnung', rows=[
        ('Anbieter', 'Western Legal Corporation Limited, 19 The Circle, Queen Elizabeth Street, London SE1 2JE, Vereinigtes Königreich'),
        ('Rechtsform und Register', 'Private company limited by shares, eingetragen beim Companies House (England und Wales) unter der Nummer 10453250'),
        ('Vertretungsberechtigt', 'Santosh Pandey, Director'),
        ('Kontakt', f'{MAIL}, WhatsApp +44 7822 014 066'),
        ('Berufsbezeichnungen', 'Solicitor (England und Wales), SRA Nr. 641612; Solicitor (Irland), Law Society of Ireland Nr. S28750, derzeit ohne irisches Practising Certificate; Advocate (Indien), Nr. D/625/2013'),
        ('Aufsichtsbehörde für den Solicitor (England und Wales)', SRA),
        ('Berufsrechtliche Regelungen', RULES),
        ('Berufshaftpflichtversicherung', 'Versicherungssumme £2,000,000 je Schadensfall'),
        ('Mehrwertsteuer', 'Es wird keine Mehrwertsteuer berechnet.')]),
    footer='© 2026 Western Legal Corporation Limited, London.', links=['Datenschutz', 'Bedingungen', 'Beschwerden'],
)

# ---------------------------------------------------------------------------------------------- French
FR = dict(
    lang='fr-CH', slug='suisse', locale='fr_CH', crumb='Suisse', langnames=NAMES,
    title='Conseil juridique écrit pour les entreprises en Suisse',
    desc='Créer une Sàrl ou une SA, convention d’actionnaires, contrats, bail commercial, autorisations, marques et fiscalité. Par écrit, rapport sous 24 heures.',
    brandsmall='Solicitor (Angleterre et pays de Galles) · Londres', navbtn='Demander un prix fixe', navbtn_s='Devis',
    eyebrow='Suisse', h1='Conseil juridique écrit pour les entreprises en Suisse.',
    creds='Solicitor (Angleterre et pays de Galles), Solicitor (Irlande), Advocate (Inde). Rapport sous 24 heures, sans rendez vous.',
    note='Demandes et documents en français, en allemand ou en anglais. Conseil écrit en français ou en anglais ; la version anglaise fait foi.',
    img_alt='La City de Londres vue du ciel', matter='Switzerland desk enquiry (fr)',
    thead=['Prestation', 'Contenu', 'Prix'],
    confirm=('Votre prix fixe est confirmé par écrit dès que nous avons vu vos documents. '
             'En cas de paiement dans les 24 heures suivant cette confirmation, le prix réduit s’applique.'),
    form=dict(fee='Convention d’actionnaires dès £1,650 · sans TVA',
              proof='Solicitor (Angleterre et pays de Galles) · SRA 641612 · Solicitor (Irlande) · S28750 · Advocate (Inde)',
              name='Votre nom (société)', contact='Courriel ou numéro WhatsApp',
              need='Votre demande en une phrase (facultatif)', need_label='Votre demande (facultatif)',
              btn='Recevoir un prix fixe', micro='Réponse dans l’heure pendant les heures de bureau britanniques.',
              wa='Plutôt WhatsApp ?', wa_link='Écrivez ici'),
    sections=[
        dict(id='societe', kicker='Sociétés, actionnaires, structure', h2='Créer, structurer et protéger votre Sàrl ou votre SA.',
             sub=('La plupart des demandes venant de Suisse portent sur la société. Nous conseillons sur le choix entre Sàrl et SA et sur la structure du groupe, '
                  'rédigeons les statuts et la convention d’actionnaires et préparons l’inscription au registre du commerce. L’acte constitutif est passé en la forme '
                  'authentique devant un notaire suisse (art. 777 et 629 CO) ; nous préparons tout ce qui va chez le notaire. Le conseil en fusions et acquisitions '
                  'et la due diligence en font aussi partie.'),
             rows=[('Convention d’actionnaires', 'Entre les actionnaires d’une SA ou les associés d’une Sàrl : droits de vote, droits de préemption, droit et obligation de sortie conjointe (tag along, drag along), blocage, évaluation à la sortie.', 'dès £1,650'),
                   ('Statuts d’une Sàrl ou d’une SA', 'Rédaction ou revue des statuts, coordonnés avec la convention d’actionnaires.', 'Prix fixe par écrit'),
                   ('Structure : Sàrl ou SA, holding, filiale ou succursale', 'Recommandation écrite sur la forme juridique et la structure du groupe, aussi pour les fondateurs établis à l’étranger.', 'Prix fixe par écrit'),
                   ('Constitution préparée jusqu’au registre du commerce', 'Statuts, documents pour le notaire et réquisition d’inscription au registre du commerce. L’acte constitutif est instrumenté par un notaire suisse.', 'Prix fixe par écrit'),
                   ('Décisions des organes', 'Décisions et comptes rendus du conseil d’administration, de la gérance, de l’assemblée générale ou de l’assemblée des associés.', 'dès £295'),
                   ('Term sheet ou lettre d’intention', 'Rédigé ou revu avant la négociation du contrat.', 'dès £650'),
                   ('Fusions, acquisitions et due diligence', 'Conseil lors de l’achat ou de la vente de parts ou d’une entreprise, due diligence avec rapport écrit.', 'Prix fixe par écrit')]),
        dict(id='anglais', block=True, kicker='En anglais', h2='Conseil juridique en anglais',
             text=('Un Solicitor (Angleterre et pays de Galles) vous conseille en anglais sur les contrats, les sociétés et les autorisations, '
                   'en droit suisse et en droit anglais. Par écrit, sous 24 heures.')),
        dict(id='contrats', kicker='Contrats et baux commerciaux', h2='Contrats commerciaux et baux commerciaux.',
             sub=('Revue et rédaction de contrats commerciaux et de baux pour locaux commerciaux, en droit suisse ou en droit anglais. '
                  'Le droit suisse du bail est inclus.'),
             rows=[('Revue de contrat avec modifications', 'Contrat de distribution, de fourniture, de licence ou de services, avec rapport écrit sur les risques et modifications.', 'dès £595'),
                   ('Contrat commercial sur mesure', 'Rédigé selon vos conditions commerciales.', 'dès £1,250'),
                   ('Conditions générales', 'Conditions générales pour clients ou fournisseurs.', 'dès £650'),
                   ('Accord de confidentialité (NDA)', 'Rédaction ou revue.', 'dès £245'),
                   ('Bail commercial revu', 'Bail pour locaux commerciaux revu, avec rapport écrit sur le loyer, la durée, les options, l’entretien et la restitution.', 'dès £750'),
                   ('Bail commercial négocié', 'Nouveau bail ou renouvellement, négocié jusqu’à la version convenue.', 'dès £1,450')]),
        dict(id='autorisations', kicker='Autorisations pour les entreprises', h2='Autorisations de travail et de séjour pour employeurs et indépendants.',
             sub=('Pour les employeurs qui engagent une personne venant de l’étranger et pour les indépendants et fondateurs : demandes d’autorisation, plans d’affaires pour '
                  'l’admission en vue d’une activité lucrative indépendante (art. 19 LEI) et conseil sur les autorisations B et L. Représentation devant le SEM et, dans les '
                  'procédures de droit public, devant les tribunaux fédéraux. Cette offre s’adresse aux entreprises et aux indépendants, non aux particuliers.'),
             rows=[('Demande d’autorisation pour un engagement', 'Demande et documents pour un spécialiste venant de l’étranger, préparés pour l’employeur.', 'Prix fixe par écrit'),
                   ('Plan d’affaires selon l’art. 19 LEI', 'Pour les fondateurs et indépendants qui demandent une admission en vue d’une activité lucrative indépendante.', 'Prix fixe par écrit'),
                   ('Conseil sur l’autorisation B ou L', 'Quelle autorisation convient à un engagement ou à un fondateur, par écrit.', 'Prix fixe par écrit'),
                   ('Représentation devant le SEM', 'Écritures adressées au Secrétariat d’État aux migrations ; dans les procédures de droit public, aussi devant les tribunaux fédéraux.', 'Prix fixe par écrit')]),
        dict(id='marques', kicker='Marques', h2='Déposer et défendre une marque suisse.',
             sub=('Dépôt de marque en Suisse et procédures devant l’Institut Fédéral de la Propriété Intellectuelle (IPI). La personne qui n’a ni domicile ni siège en Suisse '
                  'doit élire un domicile de notification en Suisse (art. 42 LPM) ; nous l’organisons.'),
             rows=[('Dépôt de marque suisse', 'Dépôt auprès de l’IPI avec la liste des produits et services.', 'Prix fixe par écrit'),
                   ('Procédures devant l’IPI', 'Notifications, oppositions et inscription de modifications.', 'Prix fixe par écrit'),
                   ('Domicile de notification en Suisse', 'Organisé pour les titulaires sans domicile ni siège en Suisse.', 'Prix fixe par écrit')]),
        dict(id='donnees', kicker='Protection des données', h2='LPD et RGPD pour les entreprises suisses.',
             sub=('Conseil selon la loi fédérale sur la protection des données (LPD) et, lorsque vous avez des clients dans l’Union européenne ou des clients britanniques, '
                  'selon le RGPD et le UK GDPR.'),
             rows=[('Conseil en protection des données', 'Réponse écrite sur la LPD et le RGPD pour votre entreprise.', 'dès £395'),
                   ('Déclaration de protection des données', 'Déclaration et registre des activités de traitement selon la LPD et le RGPD.', 'dès £595'),
                   ('Contrat de traitement des données', 'Avec vos prestataires et vos clients, selon la LPD et le RGPD.', 'dès £550'),
                   ('Communication de données à l’étranger', 'Transferts vers l’Union européenne ou vers des États tiers, avec les garanties nécessaires.', 'dès £750')]),
        dict(id='immobilier', kicker='Immobilier', h2='Acheter un bien immobilier en Suisse.',
             sub=('Conseil à l’achat, due diligence et questions de Lex Koller (acquisition d’immeubles par des personnes à l’étranger). Le contrat de vente d’un immeuble '
                  'doit être passé en la forme authentique (art. 216 CO) devant un notaire ; nous conseillons et vérifions avant.'),
             rows=[('Conseil à l’achat', 'Contrat, conditions et risques, par écrit, avant la signature chez le notaire.', 'Prix fixe par écrit'),
                   ('Due diligence d’un immeuble', 'Registre foncier, servitudes, baux et documents vérifiés, avec rapport écrit.', 'Prix fixe par écrit'),
                   ('Lex Koller', 'Réponse écrite sur la nécessité d’une autorisation pour votre acquisition.', 'Prix fixe par écrit')]),
        dict(id='fiscalite', kicker='Fiscalité et structuration', h2='Conseil fiscal et structuration.',
             sub=('Avis écrits sur les questions fiscales des sociétés et des groupes : structure et holding, prix de transfert, conventions de double imposition, '
                  'conséquences fiscales d’une constitution, d’une acquisition ou d’un départ. Nous rédigeons des avis, pas des déclarations d’impôt.'),
             rows=[('Avis fiscal, une question', 'Une question, avec réponse écrite et les dispositions applicables.', 'Prix fixe par écrit'),
                   ('Prix de transfert ou structure de groupe', 'Avis sur la structure, les contrats et les prix intragroupe.', 'Prix fixe par écrit'),
                   ('Double imposition', 'Entre la Suisse et un autre État : quelle convention s’applique et ce qui en découle.', 'Prix fixe par écrit')]),
    ],
    how=dict(kicker='Comment cela se passe', h2='Tout par écrit. Sans rendez vous.', steps=[
        ('1. Envoyer la demande', 'Nom, contact et une phrase sur votre demande, par le formulaire en haut de page.'),
        ('2. Prix fixe par écrit', 'Vous recevez le contenu et le prix fixe par écrit. L’offre est valable 30 jours.'),
        ('3. Rapport sous 24 heures', 'Après paiement, vous recevez le rapport écrit sous 24 heures après le mandat. Sans rendez vous, sans réunion.')]),
    company=('Western Legal Corporation Limited est une société de services juridiques établie à Londres (inscrite en Angleterre et au pays de Galles sous le numéro 10453250, '
             '19 The Circle, Queen Elizabeth Street, London SE1 2JE). Le travail est assuré par Santosh Pandey, Solicitor (Angleterre et pays de Galles), Solicitor (Irlande), Advocate (Inde). '
             'Western Legal Corporation Limited n’est pas agréée en tant que telle par la Solicitors Regulation Authority ; la surveillance professionnelle porte sur le solicitor personnellement.'),
    imp=dict(h='Informations sur le prestataire', rows=[
        ('Prestataire', 'Western Legal Corporation Limited, 19 The Circle, Queen Elizabeth Street, London SE1 2JE'),
        ('Forme juridique et registre', 'Private company limited by shares, inscrite au Companies House (Angleterre et pays de Galles) sous le numéro 10453250'),
        ('Représentant', 'Santosh Pandey, Director'),
        ('Contact', f'{MAIL}, WhatsApp +44 7822 014 066'),
        ('Titres professionnels', 'Solicitor (Angleterre et pays de Galles), SRA n° 641612 ; Solicitor (Irlande), Law Society of Ireland n° S28750, sans practising certificate irlandais à ce jour ; Advocate (Inde), n° D/625/2013'),
        ('Autorité de surveillance du Solicitor (Angleterre et pays de Galles)', SRA),
        ('Règles professionnelles', RULES),
        ('Assurance responsabilité civile professionnelle', 'Somme assurée £2,000,000 par sinistre'),
        ('TVA', 'Aucune TVA n’est facturée.')]),
    footer='© 2026 Western Legal Corporation Limited, Londres.', links=['Protection des données', 'Conditions', 'Réclamations'],
)

# ---------------------------------------------------------------------------------------------- English
EN = dict(
    lang='en-CH', slug='switzerland', locale='en_GB', crumb='Switzerland', langnames=NAMES,
    title='Written legal advice for businesses in Switzerland',
    desc='Setting up a GmbH or AG, shareholder agreements, contracts, commercial leases, permits, trade marks and tax. In writing, report within 24 hours.',
    brandsmall='Solicitor (England and Wales) · London', navbtn='Get a fixed fee', navbtn_s='Quote',
    eyebrow='Switzerland', h1='Written legal advice for businesses in Switzerland.',
    creds='Solicitor (England and Wales), Solicitor (Ireland), Advocate (India). Report within 24 hours, no meetings.',
    note='Enquiries and documents in English, German or French. Written advice in English.',
    img_alt='The City of London from above', matter='Switzerland desk enquiry (en)',
    thead=['Service', 'What it covers', 'Fee'],
    confirm=('Your fixed fee is confirmed in writing once we have seen your documents. '
             'Pay within 24 hours of that confirmation for the reduced fee.'),
    form=dict(fee='Shareholder agreement from £1,650 · No VAT',
              proof='Solicitor (England and Wales) · SRA 641612 · Solicitor (Ireland) · S28750 · Advocate (India)',
              name='Your name (company)', contact='Email or WhatsApp number',
              need='What do you need? One line is enough (optional)', need_label='What do you need (optional)',
              btn='Get my fixed quote', micro='Replies within the hour in business hours.',
              wa='Prefer WhatsApp?', wa_link='Message us'),
    sections=[
        dict(id='companies', kicker='Companies, shareholders and structure', h2='Set up, structure and protect your GmbH or AG.',
             sub=('Most enquiries from Switzerland concern the company itself. We advise on the choice between a GmbH and an AG and on the group structure, '
                  'draft the articles (Statuten) and the shareholder agreement (Aktionärbindungsvertrag) and prepare the commercial register filing. The formation deed itself '
                  'is executed as a public deed before a Swiss notary (Art. 777 and 629 CO); we prepare everything that goes to the notary. M&amp;A and due diligence advice '
                  'sit in the same practice.'),
             rows=[('Shareholder agreement (Aktionärbindungsvertrag)', 'Between the shareholders of an AG or the members of a GmbH: voting, rights of first refusal, tag along and drag along, deadlock, valuation on exit.', 'from £1,650'),
                   ('Articles (Statuten) for a GmbH or AG', 'Drafted or reviewed, aligned with the shareholder agreement.', 'Fixed fee in writing'),
                   ('Structure: GmbH or AG, holding company, subsidiary or branch', 'Written recommendation on the legal form and the group structure, including for founders based abroad.', 'Fixed fee in writing'),
                   ('Formation prepared up to the commercial register', 'Articles, documents for the notary and the commercial register filing. The formation deed is executed before a Swiss notary.', 'Fixed fee in writing'),
                   ('Board and shareholder resolutions', 'Resolutions and minutes of the board, the management, the general meeting or the members’ meeting.', 'from £295'),
                   ('Term sheet or letter of intent', 'Drafted or reviewed before negotiation of the main agreement begins.', 'from £650'),
                   ('M&amp;A and due diligence', 'Advice on buying or selling shares or a business, due diligence with a written report.', 'Fixed fee in writing')]),
        dict(id='english', block=True, kicker='In English', h2='Legal advice in English',
             text=('A Solicitor (England and Wales) advises in English on Swiss and English law contracts, companies and permits. '
                   'In writing, within 24 hours.')),
        dict(id='contracts', kicker='Contracts and commercial leases', h2='Commercial contracts and commercial leases.',
             sub=('Review and drafting of commercial contracts and of leases of business premises (Geschäftsmietvertrag, bail commercial), under Swiss or English law. '
                  'Swiss lease law is included.'),
             rows=[('Contract review and markup', 'Distribution, supply, licence or services agreement, with a written risk report and amendments.', 'from £595'),
                   ('Bespoke commercial agreement', 'Drafted from your commercial terms.', 'from £1,250'),
                   ('Terms and conditions', 'Customer or supplier terms.', 'from £650'),
                   ('NDA or confidentiality agreement', 'Drafted or reviewed.', 'from £245'),
                   ('Commercial lease review', 'Lease of business premises reviewed, with a written report on rent, term, options, maintenance and return of the premises.', 'from £750'),
                   ('Commercial lease negotiated', 'New lease or renewal, negotiated to agreed form.', 'from £1,450')]),
        dict(id='permits', kicker='Permits for businesses', h2='Work and residence permits for employers and the self employed.',
             sub=('For employers hiring from abroad and for the self employed and founders: permit applications, business plans for admission to self employment '
                  '(Art. 19 AIG) and advice on B and L permits. Representation before the SEM and, in public law matters, before the federal courts. '
                  'This service is for businesses and the self employed, not for individuals.'),
             rows=[('Permit application for a hire', 'Application and documents for a specialist from abroad, prepared for the employer.', 'Fixed fee in writing'),
                   ('Business plan under Art. 19 AIG', 'For founders and the self employed applying for admission to self employment.', 'Fixed fee in writing'),
                   ('Advice on a B or L permit', 'Which permit fits a hire or a founder, in writing.', 'Fixed fee in writing'),
                   ('Representation before the SEM', 'Written submissions to the State Secretariat for Migration; in public law matters, also before the federal courts.', 'Fixed fee in writing')]),
        dict(id='trademarks', kicker='Trade marks', h2='Swiss trade marks, filed and defended.',
             sub=('Swiss trade mark filing and proceedings before the Swiss Federal Institute of Intellectual Property (IPI). An owner with no domicile or registered office '
                  'in Switzerland must designate a Swiss service address (Art. 42 MSchG); we arrange it.'),
             rows=[('Swiss trade mark filing', 'Filed with the IPI with the list of goods and services.', 'Fixed fee in writing'),
                   ('Proceedings before the IPI', 'Objections, oppositions and recordals.', 'Fixed fee in writing'),
                   ('Swiss service address', 'Arranged for owners with no domicile or registered office in Switzerland.', 'Fixed fee in writing')]),
        dict(id='data', kicker='Data protection', h2='Swiss data protection and the GDPR.',
             sub=('Advice under the Swiss Federal Act on Data Protection (DSG, LPD) and, where you deal with the EU or the UK, under the GDPR and the UK GDPR.'),
             rows=[('Data protection advisory', 'A written answer on the DSG and the GDPR for your business.', 'from £395'),
                   ('Privacy notice and records', 'Privacy notice and record of processing activities under the DSG and the GDPR.', 'from £595'),
                   ('Data processing agreement', 'With your service providers and customers, under the DSG and the GDPR.', 'from £550'),
                   ('International transfers', 'Transfers to the EU, the UK or third countries, with the safeguards they need.', 'from £750')]),
        dict(id='realestate', kicker='Real estate', h2='Buying real estate in Switzerland.',
             sub=('Purchase advice, due diligence and Lex Koller questions (acquisition of real estate by persons abroad). A contract for the sale of land must be executed '
                  'as a public deed (Art. 216 CO) before a notary; we advise and review before that.'),
             rows=[('Purchase advice', 'The contract, its conditions and the risks, in writing, before you sign at the notary.', 'Fixed fee in writing'),
                   ('Property due diligence', 'Land register, easements, leases and documents checked, with a written report.', 'Fixed fee in writing'),
                   ('Lex Koller', 'Whether your acquisition needs a permit, answered in writing.', 'Fixed fee in writing')]),
        dict(id='tax', kicker='Tax and structuring', h2='Tax advice and structuring.',
             sub=('Written tax opinions for companies and groups: structure and holding companies, transfer pricing, double tax agreements, the tax effect of a formation, '
                  'an acquisition or a relocation. Opinions, not tax returns.'),
             rows=[('Tax opinion, one question', 'One question answered in writing, with the provisions that govern it.', 'Fixed fee in writing'),
                   ('Transfer pricing or group structure', 'Opinion on the structure, intragroup agreements and prices.', 'Fixed fee in writing'),
                   ('Double taxation', 'Switzerland and the UK or another state: which agreement applies and what follows.', 'Fixed fee in writing')]),
    ],
    how=dict(kicker='How it works', h2='Everything in writing. No meetings.', steps=[
        ('1. Send your matter', 'Name, contact and one line about your matter, through the form above.'),
        ('2. Fixed fee in writing', 'You receive the scope and the fixed fee in writing. The quote is valid for 30 days.'),
        ('3. Report within 24 hours', 'Once paid, you receive the written report within 24 hours of instruction. No meetings, no calls.')]),
    company=('Western Legal Corporation Limited is a legal services company based in London (registered in England and Wales, company number 10453250, '
             '19 The Circle, Queen Elizabeth Street, London SE1 2JE). The work is done by Santosh Pandey, Solicitor (England and Wales), Solicitor (Ireland), Advocate (India). '
             'Western Legal Corporation Limited is not itself authorised by the Solicitors Regulation Authority; regulation is personal to the solicitor.'),
    imp=dict(h='About the provider', rows=[
        ('Provider', 'Western Legal Corporation Limited, 19 The Circle, Queen Elizabeth Street, London SE1 2JE, United Kingdom'),
        ('Legal form and register', 'Private company limited by shares, registered at Companies House (England and Wales), number 10453250'),
        ('Director', 'Santosh Pandey'),
        ('Contact', f'{MAIL}, WhatsApp +44 7822 014 066'),
        ('Professional titles', 'Solicitor (England and Wales), SRA No. 641612; Solicitor (Ireland), Law Society of Ireland No. S28750, not yet holding an Irish practising certificate; Advocate (India), No. D/625/2013'),
        ('Regulator of the Solicitor (England and Wales)', SRA),
        ('Professional rules', RULES),
        ('Professional indemnity insurance', '£2,000,000 any one claim'),
        ('VAT', 'No VAT is charged.')]),
    footer='© 2026 Western Legal Corporation Limited, London.', links=['Privacy', 'Terms', 'Complaints'],
)

BANNED = [r'anwalt', r'anwält', r'advokat', r'avocat', r'kanzlei', r'lawyer', r'law firm', r'sra regulated', r'regulated firm', r'authorised firm', r'sra authorised']


def check(page, slug):
    """No banned title or firm word anywhere in the page, and no dash in the visible text."""
    low = page.lower()
    bad = [w for w in BANNED if re.search(w, low)]
    vis = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', page, flags=re.S)
    vis = html.unescape(re.sub(r'<[^>]+>', ' ', vis))
    dashes = sorted(set(re.findall(r'\S*[‐-―−-]\S*', vis)))
    assert not bad, (slug, bad)
    return dashes


if __name__ == '__main__':
    for P in (DE, FR, EN):
        page = build(P)
        print('built', P['slug'] + '.html', 'dashes in visible text:', check(page, P['slug']))
