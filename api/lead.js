// Lead intake: emails enquiry via Resend with full ad attribution.
// Falls back client-side to FormSubmit/WhatsApp if this returns non-200.
module.exports = async (req, res) => {
  if (req.method !== 'POST') return res.status(405).json({ ok: false });
  try {
    const d = req.body || {};
    // honeypot: real users never see or fill this field
    if (d.website || d.company_url) return res.status(200).json({ ok: true });
    // WhatsApp tap (8 Dec 2026): its own event, no name or contact, no email sent. Logged with the stored click ids so a tap
    // can be matched to its ad click. Not yet written to ad_leads: that needs the receiving side to accept event rows.
    if (d.event === 'whatsapp_tap') {
      const c = v => String(v || '').replace(/[\r\n]/g, ' ').slice(0, 300);
      console.log('whatsapp_tap ' + JSON.stringify({ page: c(d.page), ts: new Date().toISOString(), gclid: c(d.gclid), gbraid: c(d.gbraid), wbraid: c(d.wbraid), msclkid: c(d.msclkid), utm_campaign: c(d.utm_campaign), utm_term: c(d.utm_term), landing_page: c(d.landing_page) }));
      return res.status(200).json({ ok: true });
    }
    if (!d.name || (!d.email && !d.phone)) return res.status(400).json({ ok: false, error: 'name and email or phone required' });
    // field caps: reject oversized payloads used for spam and abuse
    const cap = (v, n) => String(v || '').slice(0, n);
    const tooLong = ['name','email','phone','matter'].some(k => String(d[k] || '').length > 200) || String(d.message || '').length > 5000;
    if (tooLong) return res.status(400).json({ ok: false, error: 'field too long' });
    const emailOk = !d.email || /^[^@\s]+@[^@\s.]+\.[^@\s]+$/.test(String(d.email).trim());
    if (!emailOk) return res.status(400).json({ ok: false, error: 'invalid email' });
    ['name','email','phone','matter'].forEach(k => { if (d[k]) d[k] = cap(d[k], 200); });
    if (d.message) d.message = cap(d.message, 5000);
    const key = process.env.RESEND_API_KEY;
    if (!key) return res.status(500).json({ ok: false, error: 'no key' });
    const esc = (s) => String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    const row = (k, v) => `<tr><td style="padding:4px 12px 4px 0;color:#55677E;vertical-align:top;white-space:nowrap">${k}</td><td style="padding:4px 0">${esc(v)}</td></tr>`;
    const attribution = [
      row('page', d.page), row('referrer', d.referrer),
      row('short form', d.short ? 'yes' : ''), row('language', d.lang), row('gclid', d.gclid), row('gbraid', d.gbraid), row('wbraid', d.wbraid), row('msclkid', d.msclkid),
      row('utm_source', d.utm_source), row('utm_medium', d.utm_medium),
      row('utm_campaign', d.utm_campaign), row('utm_term', d.utm_term), row('utm_content', d.utm_content),
      row('landing_page', d.landing_page), row('first_seen', d.first_seen),
      row('ts', new Date().toISOString())
    ].join('');
    const shortTag = d.short ? ' [SHORT]' : '';
    const langTag = d.lang ? ' [' + String(d.lang).replace(/[^a-z-]/gi, '').slice(0, 5).toUpperCase() + ']' : '';
    const paidTag = d.paid ? ' [PAID ' + cap(d.paid, 40).replace(/[\r\n\]]/g, ' ') + ']' : '';
    // Quick quote: what the client has and the date they must sign or reply by. Both go straight after the ad tag.
    const HAS = ['Draft lease', 'Heads of terms', 'Signed heads of terms', 'Notice or letter received', 'Contract to sign', 'Nothing yet', 'Articles or existing agreement', 'Term sheet or heads of terms',
      // Lease landing pages, 6 Nov 2026
      'Agreement for lease', 'Nothing agreed yet', "Landlord's draft licence", 'My lease and the proposed works', 'Assignment or underletting request', 'Licence to occupy',
      'Section 25 or 26 notice received', 'Lease ending within 12 months', 'Deed of variation', 'Rent review notice',
      'Schedule of dilapidations received', 'Lease ending and expecting a claim', 'Landlord preparing a claim',
      // Swiss pages, 13 Nov 2026
      'Contract governed by Swiss law', 'A question on Swiss law', 'Swiss deal or structure', 'Letter from a Swiss party',
      'A Swiss tax question', 'Group structure or transfer pricing', 'Letter from a Swiss tax authority',
      'SRO membership needed', 'FinSA adviser registration', 'FINMA licence project', 'Not sure a licence is needed',
      // Dutch, Swedish and Finnish law pages, 13 Nov 2026
      'Contract governed by Dutch law', 'A question on Dutch law', 'Dutch deal or structure', 'Letter from a Dutch party', 'Contract governed by Swedish law', 'A question on Swedish law', 'Swedish deal or structure', 'Letter from a Swedish party', 'Contract governed by Finnish law', 'A question on Finnish law', 'Finnish deal or structure', 'Letter from a Finnish party'];
    const has = HAS.includes(String(d.has || '')) ? String(d.has) : '';
    // Pages can relabel the date (the M&A page asks for a target completion date). Whitelisted labels only.
    const BY_LABELS = ['Target completion date', 'Answer needed by'];
    const byLabel = BY_LABELS.includes(String(d.by_label || '')) ? String(d.by_label).toLowerCase() : 'sign or reply by';
    const byIso = /^\d{4}-\d{2}-\d{2}$/.test(String(d.by || '')) ? String(d.by) : '';
    const byDate = byIso ? new Date(byIso + 'T12:00:00Z') : null;
    const by = byDate && !isNaN(byDate) ? byDate.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }) : '';
    const hasByTag = (has ? ' [HAS: ' + has + ']' : '') + (by ? ' [BY: ' + by + ']' : '');
    const adSourced = d.msclkid ? ' [BING CLICK]' : ((d.gclid || d.gbraid || d.wbraid) ? ' [AD CLICK]' : (String(d.utm_source || '').trim().toLowerCase() === 'google_ai' ? ' [GOOGLE AI]' : ''));
    const clean = v => String(v || '').replace(/[\r\n]/g, ' ').trim().slice(0, 80);
    const adTags = (d.utm_term ? ' [term: ' + clean(d.utm_term) + ']' : '') + (d.utm_campaign ? ' [campaign: ' + clean(d.utm_campaign) + ']' : '');
    // Where replies go. With an email, Reply-To is the client so "Reply" in Gmail reaches them (leads@ is not a mailbox).
    // Phone only: no email exists, so the subject says so and carries the number, and the lead is answered on WhatsApp.
    const clientEmail = (emailOk && d.email) ? String(d.email).trim() : '';
    const phoneOnly = !clientEmail;
    const noEmailTag = phoneOnly ? ' [NO EMAIL] [WhatsApp ' + clean(d.phone).replace(/[\[\]]/g, '') + ']' : '';
    const html = `<h2 style="color:#13294B">New enquiry — westernlegal.co.uk${adSourced}${hasByTag}${noEmailTag}${shortTag}${paidTag}</h2>${phoneOnly ? '<p style="color:#9a3412"><b>No email given.</b> Reply on WhatsApp to ' + esc(d.phone) + '. Do not reply to this email: it goes nowhere.</p>' : ''}
      <table style="font-size:14px">
      ${row('name', d.name)}${row('email', d.email)}${row('phone', d.phone)}${row('matter', d.matter)}${has ? row('what they have', has) : ''}${by ? row(byLabel, by) : ''}${d.paid ? row('paid', cap(d.paid, 40)) + row('stripe session', cap(d.session_id, 120)) + row('mark', cap(d.mark, 200)) + row('applicant', cap(d.applicant, 200)) + row('applicant address', cap(d.address, 400)) + row('classes / goods', cap(d.goods, 1500)) : ''}
      </table>
      <p style="white-space:pre-wrap">${esc(d.message)}</p><hr>
      <table style="font-size:12px;color:#888">${attribution}</table>`;
    // One row per submission in public.ad_leads (5 Nov 2026), so paid clients can be matched to the ad click without
    // reading Gmail. Written by laude-mcp with its own key; this project holds only WL_LEAD_SECRET, which can add rows
    // to that one table. The message text is not sent. Best effort: the email below decides the response.
    const leadRow = process.env.WL_LEAD_SECRET ? fetch(process.env.LEAD_DB_URL || 'https://secure.westernlegal.co.uk/api/ad-lead', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'x-wl-lead': process.env.WL_LEAD_SECRET },
      body: JSON.stringify({
        name: d.name, email: clientEmail, phone: d.phone, matter: d.matter, page: d.page, has, short: !!d.short, lang: d.lang,
        gclid: d.gclid, gbraid: d.gbraid, wbraid: d.wbraid, msclkid: d.msclkid,
        utm_source: d.utm_source, utm_medium: d.utm_medium, utm_campaign: d.utm_campaign, utm_term: d.utm_term, utm_content: d.utm_content,
        landing_page: d.landing_page, first_seen: d.first_seen, referrer: d.referrer,
        paid: d.paid ? cap(d.paid, 40) : undefined, stripe_session: d.session_id ? cap(d.session_id, 120) : undefined
      }),
      signal: AbortSignal.timeout(6000)
    }).then(x => x.ok, () => false) : Promise.resolve(false);
    const r = await fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${key}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        from: 'Western Legal Website <leads@westernlegal.co.uk>',
        to: ['trademark@westernlegal.co.uk'],
        reply_to: clientEmail || undefined,
        headers: clientEmail ? { 'X-WL-Lead-Email': clientEmail } : { 'X-WL-Lead-Phone': clean(d.phone) },
        subject: `New enquiry: ${String(d.matter || 'General').replace(/[\r\n]/g, ' ')} - ${String(d.name || '').replace(/[\r\n]/g, ' ')}${adSourced}${hasByTag}${langTag}${noEmailTag}${adTags}${shortTag}${paidTag}`,
        html
      })
    });
    await leadRow;
    if (!r.ok) return res.status(502).json({ ok: false });
    return res.status(200).json({ ok: true });
  } catch (e) { return res.status(500).json({ ok: false }); }
};
