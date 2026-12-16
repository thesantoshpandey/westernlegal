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
WA_PATH = "M16 3C9.4 3 4 8.4 4 15c0 2.1.6 4.2 1.6 6L4 29l8.2-1.5c1.2.5 2.5.8 3.8.8 6.6 0 12-5.4 12-12S22.6 3 16 3zm0 21.8c-1.2 0-2.4-.3-3.5-.8l-.6-.3-4.9.9 1-4.7-.3-.6c-.9-1.6-1.4-3.4-1.4-5.3 0-5.4 4.4-9.8 9.8-9.8s9.8 4.4 9.8 9.8-4.5 10.8-9.9 10.8zm5.4-7.3c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.5-.5c.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5 0-.1-.7-1.7-1-2.3-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.3 5.2 4.6.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.3-.7.3-1.3.2-1.4-.1-.2-.3-.2-.6-.4z"
LANES = {
 'commercial-lease-solicitor': dict(
   wa_noun='lease',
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
 'shareholders-agreement-solicitor': dict(
   wa_noun='agreement',
   title='Shareholders agreement solicitor, fixed fee in writing',
   term='shareholders agreement solicitor',
   h1='Need a shareholders agreement solicitor?',
   sub='Fixed fee, in writing, fast. A solicitor of England and Wales drafts or reviews your shareholders or partnership agreement remotely, with the fee agreed before anything starts.',
   matter='Shareholders agreement',
   page='/shareholders-agreement',
   lead=('Shareholder / partnership agreement', 'Shareholder / partnership agreement'),
   fees=[('Shareholder or partnership agreement','Shareholder / partnership agreement'),('Heads of terms','Heads of terms'),('Board and shareholder resolutions','Board and shareholder resolutions')],
   steps=[('Tell us the deal','Who holds what, who runs the company, and what you want to happen on exit, deadlock or a leaver. One line is enough to start.'),('Fixed fee in writing','The fee and scope come by email, usually within the hour in business hours. Nothing starts until you accept it.'),('Agreement in writing','Leaver provisions, drag and tag, reserved matters, deadlock and pre emption drafted to your deal, with matching articles where needed. Most work done the same day.')],
   faqs=[('Do we need a shareholders agreement if we have articles?','Articles are public and generic. The agreement is private and decides the things that cause real fallouts: leavers, deadlock, reserved matters, valuation on exit.'),('Is the fee really fixed?','Yes. It is agreed in writing before any work begins and does not change after you accept it. No VAT is charged.'),('Do we need to meet or speak?','No. The work is handled entirely in writing, by email and WhatsApp, anywhere in England and Wales.')],
   wa_text='Hi, I need a shareholders agreement solicitor. I saw your ad.',
   img=('/img/hero-corporate-room.jpg','A meeting room with a long table'),
 ),
 'debt-recovery-solicitor': dict(
   title='Debt recovery solicitor, fixed fee letter before action',
   term='debt recovery solicitor',
   h1='Need a debt recovery solicitor?',
   sub='Fixed fee, in writing, fast. A solicitor of England and Wales sends the letter before action, statutory demand or settlement correspondence on letterhead, with the fee agreed before anything starts.',
   matter='Debt recovery',
   page='/disputes-debt-recovery',
   lead=('Letter before action', 'Letter before action'),
   fees=[('Letter before action','Letter before action'),('Statutory demand','Statutory demand'),('Response to a letter of claim','Response to a letter of claim'),('Negotiated settlement','Negotiated settlement')],
   steps=[('Send the invoice or claim','The invoice, contract or letter you have received, with the form or on WhatsApp. One line on what is owed is enough.'),('Fixed fee in writing','The fee and scope come by email, usually within the hour in business hours. Nothing starts until you accept it.'),('Letter on letterhead','A protocol compliant letter before action or statutory demand, the debt particularised and a deadline set. Most work done the same day.')],
   faqs=[('What does a letter before action do?','It is the formal pre action step the court expects before a claim, on solicitor letterhead, with the debt set out and a deadline. Many debtors pay at this stage.'),('Is the fee really fixed?','Yes. It is agreed in writing before any work begins and does not change after you accept it. No VAT is charged.'),('Do we need to meet or speak?','No. The work is handled entirely in writing, by email and WhatsApp, anywhere in England and Wales.')],
   wa_text='Hi, I need a debt recovery solicitor. I saw your ad.',
   img=('/img/hero-debt-calculator.jpg','A calculator, coins and a notepad on a desk'),
 ),
 'defamation-solicitor': dict(
   title='Defamation solicitor, fixed fee takedown and pre action letters',
   term='defamation solicitor',
   h1='Need a defamation solicitor?',
   sub='Fixed fee, in writing, fast. A solicitor of England and Wales drafts the takedown letter, the defamation letter of claim or your response, with the fee agreed before anything starts.',
   matter='Defamation and online takedown',
   page='/reputation-defamation',
   lead=('Takedown / GDPR erasure letter', 'Takedown / GDPR erasure letter'),
   fees=[('Takedown or erasure letter','Takedown / GDPR erasure letter'),('Defamation pre action letter','Defamation pre-action letter'),('Response to a claim against you','Response to a claim against you')],
   steps=[('Send the post, review or letter','A link or screenshot of what was published, or the letter you have received, with the form or on WhatsApp.'),('Fixed fee in writing','The fee and scope come by email, usually within the hour in business hours. Nothing starts until you accept it.'),('Letter on letterhead','To the platform, publisher or author, with the legal basis set out properly, or a measured response to the claim against you. Most work done the same day.')],
   faqs=[('Can a review or post be taken down?','Often, where it is defamatory, breaches data protection or impersonates you. The letter sets out the basis the platform or publisher has to act on.'),('Is the fee really fixed?','Yes. It is agreed in writing before any work begins and does not change after you accept it. No VAT is charged.'),('Do we need to meet or speak?','No. The work is handled entirely in writing, by email and WhatsApp, anywhere in England and Wales.')],
   wa_text='Hi, I need a defamation solicitor. I saw your ad.',
   img=('/img/hero-reputation-tiles.jpg','Letter tiles spelling social media'),
 ),
 'gmc-solicitor': dict(
   title='GMC, NMC and GDC defence solicitor, fixed fee in writing',
   term='GMC, NMC or GDC solicitor',
   h1='Need a GMC, NMC or GDC defence solicitor?',
   sub='Fixed fee, in writing, fast. A solicitor of England and Wales prepares your response to the regulator, the written stage and interim order hearings, with the fee agreed before anything starts.',
   matter='Healthcare regulatory defence',
   page='/healthcare-regulatory-defence',
   lead=('Initial response to the regulator', 'Initial response to the regulator'),
   fees=[('Initial response to the regulator','Initial response to the regulator'),('Full written stage','Full written stage'),('Interim order hearing','Interim order hearing'),('Substantive hearing','Substantive hearing')],
   steps=[('Send the regulator letter','The letter or email from the GMC, NMC, GDC or HCPC, with the form or on WhatsApp. Nothing else is needed to start.'),('Fixed fee in writing','The fee and scope come by email, usually within the hour in business hours. Nothing starts until you accept it.'),('Your response, framed properly','Your account set out, insight demonstrated, escalation headed off where possible. The first letter is the most important document in the case. Most work done the same day.')],
   faqs=[('Should I reply to the regulator myself?','The first response frames the whole investigation. A response prepared with a solicitor sets out your account and insight in the way the regulator expects to see it.'),('Is the fee really fixed?','Yes. It is agreed in writing before any work begins and does not change after you accept it. No VAT is charged.'),('Do we need to meet or speak?','No. The written stages are handled entirely by email and WhatsApp. Hearings are prepared the same way, with remote representation where permitted.')],
   wa_text='Hi, I need a GMC defence solicitor. I saw your ad.',
   img=('/img/hero-healthcare-theatre.jpg','Gloved hands passing a surgical instrument'),
 ),
 'dispute-resolution-solicitor': dict(
   title='Dispute resolution solicitor, fixed fee in writing',
   term='dispute resolution solicitor',
   h1='Dispute Resolution Solicitor, Fixed Fee',
   sub='Commercial disputes settled by letter, negotiation, mediation or arbitration. Written advice, fixed fee agreed first.',
   matter='Dispute resolution (negotiation, mediation, arbitration)',
   page='/arbitration-mediation',
   lead=('Settlement and mediation', 'Negotiated settlement'), lead_page='/disputes-debt-recovery', lead_fmt='Settlement and mediation {fee}',
   mast='Solicitor led · England &amp; Wales · Ireland',
   insurance=True,
   fees=[('Letter of claim or response, protocol compliant','Letter before action','/disputes-debt-recovery'),('Settlement negotiation to agreed terms','Negotiated settlement','/disputes-debt-recovery'),('Mediation: position statement and representation on the day','=from £3,400'),('Arbitration or adjudication: written submissions','Arbitration pleadings and submissions'),('Arbitration or adjudication: full representation to award','Full representation, referring party','/construction-adjudication'),('Settlement agreement drafted','Settlement agreement drafting')],
   scope_note='Advice, negotiation, mediation and arbitration only. We do not issue or conduct court proceedings; where a matter needs to go to court we say so at the assessment stage.',
   steps=[('Send the contract and the correspondence','The contract and the letters or emails so far, with the form or on WhatsApp. One line on the dispute is enough.'),('Written assessment within one working day','Where you stand, the realistic range for settlement and the route that fits: letter, negotiation, mediation or arbitration.'),('Fixed fee agreed before anything starts','The fee and the scope in writing. Nothing begins until you accept them.')],
   faqs=[('Which disputes are taken?','Commercial disputes between businesses: unpaid invoices, contract breaches, supply and services, shareholder and partnership disagreements, construction payment disputes.'),('Is the fee really fixed?','Yes. It is agreed in writing before any work begins and does not change after you accept it. No VAT is charged.'),('Do we need to meet or speak?','No. The work is handled entirely in writing, by email and WhatsApp. Mediation days are attended remotely or in person by arrangement.')],
   wa_text='Hi, I need a dispute resolution solicitor. I saw your ad.',
   img=('/img/hero-mediation-armchairs.jpg','Two armchairs facing each other in a quiet room'),
 ),
 'construction-adjudication-solicitor': dict(
   title='Construction adjudication solicitor, fixed fee in writing',
   term='construction adjudication solicitor',
   h1='Need a construction adjudication solicitor?',
   sub='Fixed fee, in writing, fast. A solicitor of England and Wales reviews your payment notices, advises on the dispute to refer and runs the adjudication, with the fee agreed before anything starts.',
   matter='Construction adjudication',
   page='/construction-adjudication',
   lead=('Adjudication strategy and merits note', 'Adjudication strategy and merits note'),
   fees=[('Payment or pay less notice review','Payment / pay-less notice review'),('Adjudication strategy and merits note','Adjudication strategy and merits note'),('Notice of adjudication and referral','Notice of adjudication and referral'),('Full representation, referring party','Full representation, referring party'),('Responding party defence','Responding party defence'),('Enforcement and next steps','Enforcement and next steps')],
   steps=[('Send the contract and the notices','The contract, the payment application and any notices served, with the form or on WhatsApp. One line on the dispute is enough.'),('Fixed fee in writing','The fee and scope come by email, usually within the hour in business hours. Nothing starts until you accept it.'),('Written view, then the documents','Prospects, the right dispute to refer, timetable and cost in writing, then the notice and referral drafted and served. Most work done the same day.')],
   faqs=[('What is a smash and grab adjudication?','A claim for the sum applied for where no valid payment or pay less notice was served in time. The notices decide it, which is why they are checked first.'),('Is the fee really fixed?','Yes. It is agreed in writing before any work begins and does not change after you accept it. No VAT is charged.'),('Do we need to meet or speak?','No. Adjudication is a documents process on a 28 day timetable and is handled entirely in writing, by email and WhatsApp.')],
   wa_text='Hi, I need a construction adjudication solicitor. I saw your ad.',
   img=('/img/thumb-city-cranes.jpg','Tower cranes over a building site in the City of London'),
 ),
 'trade-mark-solicitor': dict(
   wa_noun='mark',
   title='Trademark solicitor, UK filing from £555 fixed fee',
   term='trademark solicitor',
   h1='Need a trademark solicitor?',
   sub='Fixed fee, in writing, fast. A solicitor of England and Wales searches, files and defends your UK and international trademarks, with the fee agreed before anything starts and the UKIPO fee included.',
   matter='UK trade mark',
   page='/trademarks',
   lead=('UK trademark, one class', 'UK trademark, one class'),
   fees=[('UK trademark, one class','UK trademark, one class'),('UK trademark, two classes','UK trademark, two classes'),('UK trademark, three classes','UK trademark, three classes'),('International filing, US and 100 countries','International / Madrid filing'),('Opposition defence','Opposition defence'),('Cease and desist letter','Cease & desist / enforcement letter')],
   steps=[('Tell us the mark','The name or logo and what you sell. One line is enough.'),('Fixed fee in writing','The fee, the classes and the scope come by email, usually within the hour in business hours. Nothing starts until you accept it.'),('Searched and filed','Conflict search, specification drafted, filed at the UKIPO within 48 hours of instruction, objections answered, certificate delivered.')],
   faqs=[('Does the fee include the UKIPO fee?','Yes. The one, two and three class fees include the official UKIPO class fees.'),('Is the fee really fixed?','Yes. It is agreed in writing before any work begins and does not change after you accept it. No VAT is charged.'),('Do we need to meet or speak?','No. The work is handled entirely in writing, by email and WhatsApp, from anywhere.')],
   wa_text='Hi, I need a trademark solicitor. I saw your ad.',
   img=('/img/band-neon-sign.jpg','A neon sign on a brick wall'),
 ),
 'property-dispute-solicitor': dict(
   title='Property dispute solicitor, commercial leases, fixed fee in writing',
   term='property dispute solicitor',
   h1='Need a property dispute solicitor?',
   sub='Fixed fee, in writing, fast. Commercial lease disputes, landlord and tenant, dilapidations, renewals and forfeiture, handled by a solicitor of England and Wales with the fee agreed before anything starts. Boundary and neighbour disputes are not taken.',
   matter='Property dispute (commercial lease, landlord and tenant)',
   page='/landlord-solicitor',
   lead=('Commercial: renewal, dilapidations, forfeiture advice', 'Commercial: renewal, dilapidations, forfeiture advice'),
   fees=[('Commercial lease dispute: renewal, dilapidations, forfeiture','Commercial: renewal, dilapidations, forfeiture advice'),('Section 25 notice assessment','Section 25 notice assessment','/commercial-lease-solicitor'),('Letter before action','Letter before action','/disputes-debt-recovery'),('Rent arrears letter','Rent arrears letter'),('Possession advice, ground and notice checked','Possession advice, ground and notice checked')],
   steps=[('Send the lease and the letters','The lease, the notice or the correspondence so far, with the form or on WhatsApp. One line on the dispute is enough.'),('Fixed fee in writing','The fee and scope come by email, usually within the hour in business hours. Nothing starts until you accept it.'),('Your position in writing','A written view on the lease and the law, then the letter, notice or response drafted on letterhead. Most work done the same day.')],
   faqs=[('Which property disputes are taken?','Commercial lease disputes between landlord and tenant: renewals, section 25 notices, dilapidations, forfeiture, rent arrears, possession. Boundary, neighbour, co owner and inheritance disputes are not taken.'),('Is the fee really fixed?','Yes. It is agreed in writing before any work begins and does not change after you accept it. No VAT is charged.'),('Do we need to meet or speak?','No. The work is handled entirely in writing, by email and WhatsApp, anywhere in England and Wales.')],
   wa_text='Hi, I need a property dispute solicitor for a commercial lease. I saw your ad.',
   img=('/img/band-corporate-2609.jpg','The glass and steel front of an office building'),
 ),
 'buying-or-selling-a-business-solicitor': dict(
   own=True,
   lead=('Share purchase agreement', 'Share purchase agreement'),
   title='Solicitor for buying or selling a business, fixed fee in writing',
   term='business sale and purchase solicitor',
   h1='Buying or selling a business?',
   sub='Fixed fee, in writing, fast. A solicitor of England and Wales acts for the buyer or the seller on share purchases and business and asset sales, with the fee agreed in writing before anything starts.',
   matter='Buying or selling a business (share or asset sale)',
   page='/corporate-company',
   fees=[('Heads of terms', 'Heads of terms'), ('Share purchase agreement, buyer or seller', 'Share purchase agreement'), ('Business or asset sale agreement', '=Quoted in writing'), ('Due diligence review and written report', '=Quoted in writing'), ('Agreement with disclosure letter and completion documents', 'Share sale package')],
   steps=[('Send what you have', 'The heads of terms, the offer or one line on the deal, with the form or on WhatsApp. Say whether you are buying or selling.'), ('Fixed fee in writing', 'The fee and scope come by email, usually within the hour in business hours. Nothing starts until you accept it.'), ('The deal on paper', 'The agreement drafted or reviewed, the drafts from the other side marked up, and each point explained in writing through to completion.')],
   faqs=[('Do you act for buyers and sellers?', 'Yes, for either side of a share purchase or a business and asset sale, from heads of terms to completion documents.'), ('Is the fee really fixed?', 'Yes. It is set for your matter once the documents are seen, agreed in writing before any work begins, and does not change after you accept it. No VAT is charged.'), ('Do we need to meet or speak?', 'No. The work is handled entirely in writing, by email and WhatsApp, anywhere in England and Wales.'), ('Do you hold the purchase money?', "No. The price moves straight from buyer to seller on completion, or through the other side's solicitors or an escrow agent if part of it is held back. This is agreed in your quote."), ('The company or business owns property. Is that a problem?', 'No. On a share purchase the property stays with the company. If premises transfer with the business, or a new charge or Land Registry filing is needed, an authorised firm handles that part, priced up front.')],
   wa_text='Hi, I need a solicitor for buying or selling a business. I saw your ad.',
   img=('/img/hero-contracts-handshake.jpg', 'Two people in suits shaking hands'),
 ),
 'mergers-and-acquisitions-solicitor': dict(
   own=True,
   lead=('Share purchase agreement', 'Share purchase agreement'),
   title='Mergers and acquisitions solicitor, fixed fee in writing',
   term='mergers and acquisitions solicitor',
   h1='Need a mergers and acquisitions solicitor?',
   sub='Fixed fee, in writing, fast. Share purchases, business and asset sales, due diligence and completion documents for buyers or sellers, handled by a solicitor of England and Wales with the fee agreed before anything starts.',
   matter='M&A (share purchase, business or asset sale)',
   page='/corporate-company',
   fees=[('Heads of terms', 'Heads of terms'), ('Share purchase agreement', 'Share purchase agreement'), ('Business or asset purchase agreement', '=Quoted in writing'), ('Due diligence review and written report', '=Quoted in writing'), ('Agreement with disclosure letter and completion documents', 'Share sale package')],
   steps=[('Send the deal', 'The heads of terms, the draft agreement or one line on the transaction, with the form or on WhatsApp.'), ('Fixed fee in writing', 'The fee and scope come by email, usually within the hour in business hours. Nothing starts until you accept it.'), ('Drafted, marked up, completed', 'Your agreement drafted or the draft from the other side marked up, due diligence reported in writing, and the completion documents prepared.')],
   faqs=[('Which deals are taken?', 'Share purchases and business and asset sales of private companies, acting for the buyer or the seller.'), ('Is the fee really fixed?', 'Yes. It is set for your matter once the documents are seen, agreed in writing before any work begins, and does not change after you accept it. No VAT is charged.'), ('Do we need to meet or speak?', 'No. The work is handled entirely in writing, by email and WhatsApp, anywhere in England and Wales.'), ('Do you hold the purchase money?', "No. The price moves straight from buyer to seller on completion, or through the other side's solicitors or an escrow agent if part of it is held back. This is agreed in your quote."), ('The company or business owns property. Is that a problem?', 'No. On a share purchase the property stays with the company. If premises transfer with the business, or a new charge or Land Registry filing is needed, an authorised firm handles that part, priced up front.')],
   wa_text='Hi, I need an M&A solicitor. I saw your ad.',
   img=('/img/hero-governance-boardroom.jpg', 'A row of chairs at a boardroom table'),
 ),
 'venture-capital-solicitor': dict(
   own=True,
   title='Venture capital solicitor, investment documents, fixed fee in writing',
   term='venture capital solicitor',
   h1='Need a venture capital solicitor?',
   sub='Fixed fee, in writing, fast. Investment rounds for founders or investors: term sheets, subscription and investment agreements, shareholders agreements, shareholder loans and convertible notes, drafted or reviewed by a solicitor of England and Wales with the fee agreed before anything starts.',
   matter='Investment into a company (subscription, investment or shareholder loan agreement)',
   page='/corporate-company',
   fees=[('Term sheet or heads of terms', 'Heads of terms'), ('Subscription or investment agreement', '=Quoted in writing'), ('Shareholder loan agreement or convertible note', '=Quoted in writing'), ('Shareholders agreement', 'Shareholder / partnership agreement'), ('Articles of association, amended for the round', '=Quoted in writing')],
   steps=[('Send the term sheet', 'The term sheet, the draft documents or one line on the round, with the form or on WhatsApp. Say whether you are the company or the investor.'), ('Fixed fee in writing', 'The fee and scope come by email, usually within the hour in business hours. Nothing starts until you accept it.'), ('The round on paper', 'The documents drafted or reviewed, the drafts from the other side marked up, and each point explained in writing.')],
   faqs=[('Do you find investors or raise the money?', 'No. This is the legal work on the round: the documents drafted, reviewed and negotiated in writing.'), ('Is the fee really fixed?', 'Yes. It is set for your matter once the documents are seen, agreed in writing before any work begins, and does not change after you accept it. No VAT is charged.'), ('Do we need to meet or speak?', 'No. The work is handled entirely in writing, by email and WhatsApp, anywhere in England and Wales.')],
   wa_text='Hi, I need a solicitor for an investment round. I saw your ad.',
   img=('/img/band-light-bulb.jpg', 'A lit filament bulb in a dark room'),
 ),
 'estate-planning-solicitor': dict(
   own=True,
   title='Estate planning solicitor, trusts and inheritance tax planning, fixed fee in writing',
   term='estate planning solicitor',
   h1='Need an estate planning solicitor?',
   sub='Fixed fee, in writing, fast. Trusts, inheritance tax planning, family investment companies, declarations of trust, succession and wealth structuring from a solicitor of England and Wales, with the fee agreed before anything starts. Simple wills and probate are not taken.',
   matter='Estate planning (trusts, inheritance tax planning, family investment company, succession)',
   page='/corporate-company',
   fees=[('Inheritance tax planning, written advice', '=from £1,050'), ('Trust deed: prepared by an authorised firm, quoted separately', '=Quoted in writing'), ('Family investment company, structure and documents. Company formation not included.', '=from £8,400'), ('Succession and wealth structuring, written advice', '=Quoted in writing'), ('Holding or group structure and restructuring, written advice', '=Quoted in writing')],
   steps=[('Send the outline', 'What you own, who it should pass to and what you want to achieve, with the form or on WhatsApp. One paragraph is enough.'), ('Fixed fee in writing', 'The fee and scope come by email, usually within the hour in business hours. Nothing starts until you accept it.'), ('The plan in writing', 'Written advice on the structure, then the trust deed, declaration or company documents drafted to put it in place.')],
   faqs=[('What is covered?', 'Trusts, inheritance tax planning, family investment companies, declarations of trust, succession planning, and holding and group structures for family businesses.'), ('Do you write wills or handle probate?', 'No. Simple wills, probate and disputes over an estate are not taken.'), ('Is the fee really fixed?', 'Yes. It is set for your matter once the documents are seen, agreed in writing before any work begins, and does not change after you accept it. No VAT is charged.'), ('Do we need to meet or speak?', 'No. The work is handled entirely in writing, by email and WhatsApp, anywhere in England and Wales.'), ('Can you draft the trust deed?', 'Trust deeds are prepared by an authorised firm Santosh works with and quoted separately. The planning, the structure and the tax advice are his.')],
   wa_text='Hi, I need an estate planning solicitor. I saw your ad.',
   img=('/img/hero-library.jpg', 'A long library hall lined with marble busts and old books'),
 ),
 'tax-solicitor': dict(
   own=True,
   no_from_note=True,
   title='Tax solicitor, written tax advice, fixed fee in writing',
   term='tax solicitor',
   h1='Need a tax solicitor?',
   sub='Fixed fee, in writing, fast. Written tax advice from a solicitor of England and Wales: corporate tax, capital gains tax on a sale, VAT, stamp duty land tax and international tax, on a deal, a structure or a single question, with the fee agreed before anything starts.',
   matter='Tax advice (deal, structure or single question)',
   page='/corporate-company',
   fees=[('Written tax advice, one question', '=Quoted in writing'), ('Capital gains tax on a share or business sale', '=Quoted in writing'), ('Corporate tax on a deal or group structure', '=Quoted in writing'), ('VAT or stamp duty land tax advice', '=Quoted in writing'), ('International tax advice', '=Quoted in writing')],
   steps=[('Send the question', 'The question, the deal or the structure in a few lines, with the form or on WhatsApp. Attach any document it turns on.'), ('Fixed fee in writing', 'The fee and scope come by email, usually within the hour in business hours. Nothing starts until you accept it.'), ('Your advice in writing', 'A written answer on your facts, by email.')],
   faqs=[('Is this advice or filing?', 'Advice, in writing. Tax returns are not prepared or filed, and HMRC investigations and tribunal appeals are not taken.'), ('Is the fee really fixed?', 'Yes. It is set for your matter once the documents are seen, agreed in writing before any work begins, and does not change after you accept it. No VAT is charged.'), ('Do we need to meet or speak?', 'No. The work is handled entirely in writing, by email and WhatsApp, anywhere in England and Wales.')],
   wa_text='Hi, I need a tax solicitor. I saw your ad.',
   img=('/img/hero-debt-calculator.jpg', 'A calculator, coins and a notepad on a desk'),
 ),
}


def page_html(slug, L):
    # A fee given as '=text' is shown as written (a lane with no published figure yet); anything else is looked up in prices.json
    def fee_of(f):
        return f[1][1:] if f[1].startswith('=') else price(f[2] if len(f)>2 else L["page"], f[1])["fee"]
    if L.get('lead'):
        lead = price(L.get('lead_page', L['page']), L['lead'][1])
        lead_line = (f'<div class="qq-fee">{H.escape(L["lead_fmt"].format(fee=lead["fee"]))} · No VAT</div>' if L.get('lead_fmt') else f'<div class="qq-fee">{H.escape(lead["product"])}: {H.escape(lead["fee"])} · No VAT</div><div class="qq-scope">{H.escape(lead["scope"])}</div>')
    else:
        lead_line = ''
    # data-own marks a figure that lives only on this landing page; build_prices.py reads those rows into prices.json
    fee_rows = ''.join(f'<div class="fee-row"{" data-own" if f[1].startswith("=") and "£" in f[1] else ""}><span>{H.escape(f[0])}</span><b>{H.escape(fee_of(f))}</b></div>' for f in L['fees'])
    steps = ''.join(f'<div class="step"><span class="n">{i+1}</span><b>{H.escape(a)}</b><p>{H.escape(b)}</p></div>' for i,(a,b) in enumerate(L['steps']))
    faqs = ''.join(f'<details><summary>{H.escape(q)}</summary><p>{H.escape(a)}</p></details>' for q,a in L['faqs'])
    wa = f'https://wa.me/{WA}?text=' + re.sub(r'[^A-Za-z0-9%]', lambda m: '%%%02X' % ord(m.group()), L['wa_text'])
    # phone first screen: green WhatsApp button and two named one line reviews, above the form (8 Dec 2026)
    noun = L.get('wa_noun', 'documents')
    REV = {'lease': [('The pricing structure was completely transparent, clear, and provided upfront.', 'S Watkin'), ('All queries were answered within minutes and they were using WhatsApp which made communication very easy.', 'Bal Sidhu')],
           'mark': [('His research was thorough, his advice was sound, and his response times were truly impressive.', 'Paul Peters'), ('Santosh is incredibly efficient.', 'Cici Collins')]}
    revs = REV.get(noun, [('All queries were answered within minutes and they were using WhatsApp which made communication very easy.', 'Bal Sidhu'), ('Professional, straightforward and really easy to deal with.', 'Karen B')])
    wa1 = (f'<div class="wa1"><a class="wa1-btn" href="{wa}" target="_blank" rel="noopener"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="{WA_PATH}"/></svg><span>Send your {noun} on WhatsApp</span></a>'
           + '</div>\n')
    rv_card = ('<div class="rv-card">' + ''.join(f'<p class="wa1-rev"><i aria-label="5 stars">★★★★★</i> "{H.escape(q, quote=False)}" <b>{n}</b></p>' for q, n in revs)
               + '<a class="rv-tp" href="https://uk.trustpilot.com/review/westernlegal.co.uk" target="_blank" rel="noopener">Rated <i aria-hidden="true">★★★★★</i> on Trustpilot</a></div>\n'
               + '<p class="trust1">Solicitor of England and Wales, SRA 641612' + ('' if L.get('own') else ', Law Society of Ireland S28750') + '</p>\n')
    canonical = f'https://westernlegal.co.uk{L["page"]}'
    # own=True: work provided by Santosh Pandey in his own name (SRA chat edits, 8 Dec 2026)
    own = L.get('own')
    mast = 'Solicitor led · England &amp; Wales' if own else 'Solicitors · England &amp; Wales · Ireland'
    mast = L.get('mast', mast)
    prov = '<div class="qq-fee qq-prov" style="margin-top:8px">This work is carried out by Santosh Pandey, Solicitor of England and Wales, SRA number 641612, in his own name. You engage him and pay him directly. Western Legal Corporation Limited is not a party to this work.</div>' if own else ''
    fastline = 'Replies within the hour in business hours.' if own else 'Replies within the hour in business hours. Most work done the same day.'
    byline = '<p class="byline">Handled personally by Santosh Pandey, Solicitor of England and Wales. You deal with him directly, start to finish.</p>' if own else ''
    ireland = '' if own else ' · Solicitor (Ireland), S28750'
    legal = 'Provided by Santosh Pandey, Solicitor of England and Wales (SRA 641612), in his own name, not by Western Legal Corporation Limited.' if own else 'Western Legal is the trading name of Western Legal Corporation Limited, company number 10453250, 19 The Circle, Queen Elizabeth Street, London SE1 2JE. Work is carried out by Santosh Pandey, Solicitor of England and Wales (SRA 641612) and Solicitor (Ireland, S28750).'
    if L.get('insurance'): legal += ' Western Legal carries professional indemnity insurance of £2,000,000 any one claim.'
    scope_note = f'<p style="font-size:14px;color:var(--slate);text-align:center;margin-top:14px;max-width:720px;margin-left:auto;margin-right:auto">{H.escape(L["scope_note"])}</p>' if L.get('scope_note') else ''
    feenote = '' if L.get('no_from_note') else '<p style="font-size:13px;color:var(--slate);text-align:center;margin-top:12px">"From" is the base tier. Anything beyond the stated scope is quoted in writing before work.</p>'
    return f'''<!doctype html><html lang="en-GB"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{H.escape(L['title'])} | Western Legal</title>
<meta name="description" content="{H.escape(L['sub'])}">
<meta name="robots" content="noindex,nofollow,noarchive">
<link rel="canonical" href="{canonical}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/wl.css?v=20261216c"><script>document.documentElement.setAttribute("data-qqv",Date.now()<Date.UTC(2026,11,27)?"xmas_red":"gold")</script>
<style>
.lp header.site .wrap{{min-height:64px}}
.lp .wa-top{{display:inline-flex;align-items:center;gap:8px;color:var(--gold);font-weight:600;font-size:15px;text-decoration:none;white-space:nowrap}}
.lp .wa-top svg{{width:20px;height:20px;fill:var(--gold)}}
.lp .hero{{padding:44px 0 40px}}
.lp .hero .wrap{{grid-template-columns:1.1fr .9fr;gap:48px;align-items:start}}
.lp h1{{font-size:clamp(30px,4.2vw,48px);line-height:1.08}}
.lp .hero p.lede{{margin-top:16px;font-size:17.5px;text-align:justify}}
.lp .byline{{margin-top:12px;font-size:15px;font-weight:500;color:#FFFFFF;line-height:1.5}}
.lp .promises{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:26px}}
.lp .promises div{{border:1px solid rgba(217,222,230,.35);border-radius:4px;padding:14px 14px 12px}}
.lp .promises b{{display:block;color:var(--gold);font-size:15px;margin-bottom:4px}}
.lp .promises span{{font-size:13px;color:#FFFFFF;line-height:1.45;display:block}}
.lp .proofrow{{margin-top:22px;font-family:var(--mono);font-size:12.5px;color:#FFFFFF;line-height:1.7}}
.lp .proofrow a{{color:var(--gold);text-decoration:none}}
.lp .lp-art{{margin-top:24px;border:1px solid rgba(217,222,230,.35);border-radius:6px;overflow:hidden}}
.lp .lp-art img{{display:block;width:100%;height:230px;object-fit:cover}}
.lp .qq{{display:block;order:0;margin:0;border:1px solid rgba(217,222,230,.45);border-radius:6px;padding:22px 22px 18px;background:rgba(255,255,255,.03)}}
.lp .qq-head{{font-size:21px;font-weight:600;color:#fff;margin-bottom:4px}}
.lp .qq-sub{{font-size:13.5px;color:#FFFFFF;margin-bottom:14px}}
.lp .qq-fee{{color:var(--gold);font-weight:700;font-size:18px;margin-bottom:4px}}
.lp .qq-scope{{font-size:13px;color:#FFFFFF;margin-bottom:12px;line-height:1.5}}
.lp .qq-proof{{color:#FFFFFF;font-size:12px;line-height:1.5;margin-bottom:12px}}
.lp .qqform{{display:flex;flex-direction:column;gap:9px;margin:0}}
.lp .qqform input[type=text],.lp .qqform textarea{{width:100%;padding:13px 14px;font-size:16px;border-radius:2px;background:rgba(255,255,255,.06);border:1px solid rgba(217,222,230,.3);color:#FFFFFF;box-sizing:border-box;font-family:inherit;margin:0}}
.lp .qqform input::placeholder,.lp .qqform textarea::placeholder{{color:#FFFFFF}}
.lp .qqform input:focus,.lp .qqform textarea:focus{{border-color:#D9DEE6;outline:none}}
.lp .qq-btn{{width:100%;padding:15px 14px;font-size:16px;font-weight:600;margin:2px 0 0}}
.lp .qq-micro{{color:#FFFFFF;font-size:12.5px;margin:8px 0 0;text-align:center}}
.lp .qq-wa{{display:block;margin:10px 0 0;font-size:13.5px;color:#FFFFFF;text-align:center}}
.lp .qq-wa a{{color:var(--gold);text-decoration:underline;text-underline-offset:2px}}
.lp .qq-ok{{color:#D9DEE6;font-size:14.5px;line-height:1.55;padding:14px 0}}
.lp .qq-err{{color:#D9DEE6;font-size:13px;margin:6px 0 0}}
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
.lp .consent-in{{padding:10px 24px;gap:14px;align-items:center}}
.lp .consent-copy b{{display:none}}
.lp .consent-copy .cc-long{{display:none}}
.lp .consent-copy .cc-short{{display:block !important;font-size:13px}}
.lp .consent-btns .btn{{padding:9px 16px;font-size:13.5px}}
.lp footer.site{{padding:30px 0}}
.lp footer.site .cols{{grid-template-columns:1fr}}
.lp .legal-line{{font-size:12.5px;line-height:1.6;color:#FFFFFF;max-width:820px}}
@media(max-width:860px){{.lp .hero{{padding:22px 0 30px}}.lp .hero .wrap{{display:flex;flex-direction:column;gap:0}}.lp .hero .wrap>div:first-child{{display:contents}}.lp .eyebrow{{order:0;display:block;margin-bottom:10px}}.lp h1{{order:1;font-size:30px}}.lp .byline{{order:1;margin-top:8px;font-size:14px}}.lp .qq{{order:2;margin-top:14px}}.lp .qq-head,.lp .qq-sub{{display:none}}.lp .hero p.lede{{order:3;margin-top:16px}}.lp .promises{{order:4;margin-top:18px}}.lp .proofrow{{order:5;margin-top:14px}}.lp .lp-art{{order:6;margin-top:18px}}.lp .lp-art img{{height:190px}}.lp .promises{{grid-template-columns:1fr 1fr 1fr;gap:8px}}.lp .promises div{{padding:10px}}.lp .promises b{{font-size:13.5px}}.lp .promises span{{font-size:12px}}.lp .steps{{grid-template-columns:1fr}}.lp .hero p.lede{{font-size:16px}}.lp .qq{{padding:18px 16px 14px}}.lp .wa-top span{{display:none}}}}
</style>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}(function(){{var c=null;try{{c=localStorage.getItem('wl_consent')}}catch(e){{}}if(!c)document.documentElement.classList.add('cpending');var g=(c==='accepted')?'granted':'denied';gtag('consent','default',{{ad_storage:g,analytics_storage:g,ad_user_data:g,ad_personalization:g,functionality_storage:'granted',security_storage:'granted',wait_for_update:500}});window.uetq=window.uetq||[];window.uetq.push('consent','default',{{ad_storage:g}});}})();</script><script async src="https://www.googletagmanager.com/gtag/js?id=AW-17980143249"></script><script>gtag('js',new Date());gtag('config','AW-17980143249');</script>
<script>(function(w,d,t,u,o){{w[u]=w[u]||[],o.ts=(new Date).getTime();var n=d.createElement(t);n.src="https://bat.bing.net/bat.js?ti="+o.ti+("uetq"!=u?"&q="+u:""),n.async=1,n.onload=n.onreadystatechange=function(){{var s=this.readyState;s&&"loaded"!==s&&"complete"!==s||(o.q=w[u],w[u]=new UET(o),w[u].push("pageLoad"),n.onload=n.onreadystatechange=null)}};var i=d.getElementsByTagName(t)[0];i.parentNode.insertBefore(n,i);}})(window,document,"script","uetq",{{ti:"343268376",enableAutoSpaTracking:true}});</script>
<script src="/js/consent.js?v=20261213a" defer></script><script src="/js/tracking.js?v=20261216a" defer></script>
<script>window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};(function(){{try{{var v=new URLSearchParams(location.search).get('v');if(v==='b')document.documentElement.classList.add('vb');window.va('beforeSend',function(e){{if(e&&e.url){{e.url+=(e.url.indexOf('?')>-1?'&':'?')+'variant='+(v==='b'?'b':'a');}}return e;}});}}catch(e){{}}}})();</script><script defer src="/_vercel/insights/script.js"></script>
</head><body class="lp">
<header class="site"><div class="wrap">
<a class="brand" href="/" aria-label="Western Legal"><img class="brandmark" src="/logo-wordmark-cream.svg" alt="Western Legal" width="1092" height="78" decoding="async"><small>{mast}</small></a>
<a class="wa-top" href="{wa}" target="_blank" rel="noopener"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3C9.4 3 4 8.4 4 15c0 2.1.6 4.2 1.6 6L4 29l8.2-1.5c1.2.5 2.5.8 3.8.8 6.6 0 12-5.4 12-12S22.6 3 16 3zm0 21.8c-1.2 0-2.4-.3-3.5-.8l-.6-.3-4.9.9 1-4.7-.3-.6c-.9-1.6-1.4-3.4-1.4-5.3 0-5.4 4.4-9.8 9.8-9.8s9.8 4.4 9.8 9.8-4.5 10.8-9.9 10.8zm5.4-7.3c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.5-.5c.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5 0-.1-.7-1.7-1-2.3-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.3 5.2 4.6.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.3-.7.3-1.3.2-1.4-.1-.2-.3-.2-.6-.4z"/></svg><span>WhatsApp +44 7822 014 066</span></a>
</div></header>
<section class="hero"><div class="wrap">
<div>
<div class="eyebrow">{H.escape(L['term'])} · fixed fee</div>
<h1>{H.escape(L['h1'])}</h1>
{byline}
<p class="lede">{H.escape(L['sub'])}</p>
<div class="promises">
<div><b>Fixed fee</b><span>Agreed in writing before work starts. The fee quoted is the fee paid. No VAT.</span></div>
<div><b>In writing</b><span>Advice by email, documents in days. No meetings, no calls, no attendance.</span></div>
<div><b>Fast</b><span>{fastline}</span></div>
</div>
<div class="proofrow"><a href="https://uk.trustpilot.com/review/westernlegal.co.uk" target="_blank" rel="noopener">Rated ★★★★★ on Trustpilot</a> · Solicitor of England &amp; Wales, SRA 641612{ireland} · Remote across England and Wales</div>
<div class="lp-art"><img src="{L['img'][0]}" alt="{H.escape(L['img'][1])}" loading="eager" decoding="async"></div>
</div>
<div class="qq" id="qq">
<div class="qq-head">Get your fixed fee in writing</div>
<div class="qq-sub">Your name and WhatsApp number. The fee and scope come back in writing, usually within the hour.</div>
{lead_line}{prov}
<div class="qq-fixed">Fixed fee, quoted in writing within the hour · No VAT</div>
{wa1}<form class="qqform" id="qqform" novalidate onsubmit="return false" data-mode="short:true" data-endpoint="/api/lead">
<div style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden" aria-hidden="true"><label>Leave this empty<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
<input type="text" name="name" placeholder="Your name" autocomplete="name" aria-label="Your name">
<input type="text" name="contact" placeholder="WhatsApp number" autocomplete="tel" inputmode="tel" aria-label="WhatsApp number">
<input type="hidden" name="matter" value="{H.escape(L['matter'])}">
<input type="hidden" name="short" value="true">
<button type="submit" class="btn qq-btn">Get my fixed fee quote</button>
<p class="qq-micro">No obligation. Nothing starts until you accept the written fee.</p>
</form>
{rv_card}<p class="qq-wa">Prefer WhatsApp? <a href="{wa}" target="_blank" rel="noopener">Message us now</a></p>
</div>
</div></section>
<section id="fees" class="tint"><div class="wrap">
<span class="kicker">Fees</span>
<h2>Fixed fees, no VAT.</h2>
<div class="fee-table">{fee_rows}</div>
{scope_note}{feenote}
</div></section>
<section><div class="wrap">
<span class="kicker">How it works</span>
<h2>Three steps, all in writing.</h2>
<div class="steps">{steps}</div>
</div></section>
<div class="mfold-bar"><button type="button" class="mfold-btn" aria-expanded="false" aria-controls="more">More about this</button></div>
<div class="mfold" id="more">
<section class="tint"><div class="wrap">
<span class="kicker">Questions</span>
<h2>Before you send the form.</h2>
<div style="max-width:760px;margin-top:18px">{faqs}</div>
<p style="max-width:760px;margin-top:22px;font-size:14.5px;color:var(--slate)">Western Legal is a written practice: advice and documents are delivered by email, and we do not hold meetings, take calls or attend in person.</p>
</div></section>
</div>
<footer class="site"><div class="wrap"><div class="cols"><div>
<p class="legal-line">{legal} <a href="/privacy">Privacy</a> · <a href="/terms">Terms</a> · <a href="/complaints">Complaints</a></p>
</div></div></div></footer>
<script src="/js/wl.js?v=20261216a" defer></script>
<a class="wa-float" href="{wa}" target="_blank" rel="noopener" aria-label="WhatsApp us now"><svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><path d="M16 3C9.4 3 4 8.4 4 15c0 2.1.6 4.2 1.6 6L4 29l8.2-1.5c1.2.5 2.5.8 3.8.8 6.6 0 12-5.4 12-12S22.6 3 16 3zm0 21.8c-1.2 0-2.4-.3-3.5-.8l-.6-.3-4.9.9 1-4.7-.3-.6c-.9-1.6-1.4-3.4-1.4-5.3 0-5.4 4.4-9.8 9.8-9.8s9.8 4.4 9.8 9.8-4.5 10.8-9.9 10.8zm5.4-7.3c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.5-.5c.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5 0-.1-.7-1.7-1-2.3-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.3 5.2 4.6.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.3-.7.3-1.3.2-1.4-.1-.2-.3-.2-.6-.4z"/></svg></a>
</body></html>'''

if __name__ == '__main__':
    os.makedirs('a', exist_ok=True)
    for slug, L in LANES.items():
        open(f'a/{slug}.html', 'w', encoding='utf-8').write(page_html(slug, L))
        print('built a/' + slug)
