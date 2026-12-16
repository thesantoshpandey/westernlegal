/* Western Legal shared JS */
(function () {
  // Clocks: the desks we work across
  function tick() {
    var f = function (tz) {
      try {
        return new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit', hour12: false, timeZone: tz }).format(new Date());
      } catch (e) { return ''; }
    };
    var zones = {
      'ldn': 'Europe/London', 'zrh': 'Europe/Zurich', 'ams': 'Europe/Amsterdam',
      'dub': 'Europe/Dublin', 'sto': 'Europe/Stockholm', 'hel': 'Europe/Helsinki',
      'dxb': 'Asia/Dubai', 'nyc': 'America/New_York', 'lax': 'America/Los_Angeles'
    };
    Object.keys(zones).forEach(function (k) {
      var t = f(zones[k]);
      var a = document.getElementById('clk-' + k); if (a) a.textContent = t;
      var b = document.getElementById('clk2-' + k); if (b) b.textContent = t;
    });
  }
  tick(); setInterval(tick, 30000);

  // Scroll reveal (respects reduced motion via CSS)
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { threshold: 0.12 });
    document.querySelectorAll('.reveal').forEach(function (el) { io.observe(el); });
  } else {
    document.querySelectorAll('.reveal').forEach(function (el) { el.classList.add('in'); });
  }

  // Lead form: POST to /api/lead. Fallbacks: FormSubmit, then WhatsApp.
  var form = document.querySelector('form.lead');
  if (!form) return;

  var ref = form.querySelector('[name="referrer"]');
  if (ref) ref.value = document.referrer || '';
  var pg = form.querySelector('[name="page"]');
  if (pg) pg.value = location.pathname;
  // Optional deal fields (What do you have? and a date), present on some pages: the date cannot be in the past.
  var fBy = form.querySelector('input[name="by"]');
  if (fBy) { var td = new Date(); fBy.min = td.getFullYear() + '-' + String(td.getMonth() + 1).padStart(2, '0') + '-' + String(td.getDate()).padStart(2, '0'); }

  // Attribution: tracking.js owns capture (localStorage, first-touch, 90d).
  // Backfill from storage only - NEVER blank a field. This fixes the bug where
  // fields were overwritten with '' whenever the submit page URL had no UTMs.
  var ATTR_FIELDS = ['gclid', 'gbraid', 'wbraid', 'msclkid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'landing_page', 'first_seen'];
  function fillAttribution() {
    var att = (typeof window.WL_getAttribution === 'function' && window.WL_getAttribution()) || {};
    ATTR_FIELDS.forEach(function (k) {
      if (!att[k]) return;
      var el = form.querySelector('[name="' + k + '"]');
      if (!el) { el = document.createElement('input'); el.type = 'hidden'; el.name = k; form.appendChild(el); }
      if (!el.value) el.value = att[k];
    });
  }
  fillAttribution();

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    fillAttribution(); // re-check at submit time in case tracking.js stored after this ran
    var btn = form.querySelector('button[type="submit"]');
    var btnText = btn ? btn.textContent : 'Send enquiry';
    if (btn) { btn.disabled = true; btn.textContent = 'Sending…'; }
    var data = {};
    new FormData(form).forEach(function (v, k) { data[k] = v; });
    function success() {
      if (typeof gtag === 'function') { gtag('event', 'conversion', { send_to: 'AW-17980143249/_293CM3WqaIcEJHtzP1C' }); } try { if (typeof window.clarity === 'function') { window.clarity('event', 'form_submit'); setTimeout(function () { try { window.clarity('stop'); } catch (e) {} }, 1500); } } catch (e) {}
      if (typeof gtag === 'function' && location.pathname === '/gulf') { var gl = (window.WL_GULF_LABELS || {}).form_submit; gtag('event', 'gulf_form_submit', gl ? { send_to: gl, event_category: 'gulf' } : { event_category: 'gulf' }); } if (typeof gtag === 'function' && window.WL_PAGE_EVENTS && window.WL_PAGE_EVENTS.prefix) { var pe = window.WL_PAGE_EVENTS, pl = (pe.labels || {}).form_submit; gtag('event', pe.prefix + '_form_submit', pl ? { send_to: pl, event_category: pe.prefix } : { event_category: pe.prefix }); }
      window.uetq = window.uetq || []; window.uetq.push('event', 'submit', { event_category: 'form', event_label: (data.matter || 'General') }); try{if(typeof window.va==='function')window.va('event',{name:'form_submit',data:{path:location.pathname,form:'enquiry',button_version:(document.documentElement.getAttribute('data-qqv')||'')}});}catch(e){}
      form.style.display = 'none';
      var ok = document.querySelector('.form-ok');
      if (ok) ok.style.display = 'block';
    }
    function whatsappFallback() {
      btn.disabled = false; btn.textContent = 'Send enquiry';
      var msg = 'New enquiry via westernlegal.co.uk%0A' + 'Matter: ' + (data.matter||'') + '%0AName: ' + (data.name||'') + '%0AEmail: ' + (data.email||'') + '%0APhone: ' + (data.phone||'') + (data.has ? '%0AWhat they have: ' + data.has : '') + (data.by ? '%0A' + (data.by_label || 'Sign or reply by') + ': ' + data.by : '') + '%0A' + (data.message||'');
      window.location.href = 'https://wa.me/447822014066?text=' + msg.replace(/\n/g,'%0A');
    }
    function formsubmitFallback() {
      fetch('https://formsubmit.co/ajax/trademark@westernlegal.co.uk', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify({
          _subject: '[FALLBACK] New enquiry - ' + (data.matter || 'General') + ' - ' + (data.name || '') + (data.msclkid ? ' [BING CLICK]' : (data.gclid || data.gbraid || data.wbraid ? ' [AD CLICK]' : '')) + (String(data.email || '').trim() ? '' : ' [NO EMAIL] [WhatsApp ' + String(data.phone || '').trim() + ']'),
          name: data.name, email: data.email, phone: data.phone,
          matter: data.matter, message: data.message,
          has: data.has, by: data.by, by_label: data.by_label,
          page: data.page, referrer: data.referrer,
          gclid: data.gclid, gbraid: data.gbraid, wbraid: data.wbraid, msclkid: data.msclkid,
          utm_source: data.utm_source, utm_medium: data.utm_medium,
          utm_campaign: data.utm_campaign, utm_term: data.utm_term,
          utm_content: data.utm_content,
          landing_page: data.landing_page, first_seen: data.first_seen
        })
      }).then(function (r) { return r.json(); }).then(function (out) {
        if (!out || String(out.success) !== 'true') throw new Error('fs failed');
        success();
      }).catch(whatsappFallback);
    }
    // Validate before sending. An incomplete form is a user error, not a delivery failure,
    // so it must never reach the fallback.
    var nm = String(data.name || '').trim();
    var em = String(data.email || '').trim();
    var ph = String(data.phone || '').trim();
    var msg = String(data.message || '').trim();
    var bad = [];
    if (nm.length < 2) bad.push('your name');
    if (!em && !ph) bad.push('an email address or phone number');
    else if (em && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(em)) bad.push('a valid email address');
    if (msg.length < 10) bad.push('a short description of your matter');
    var fHas = form.querySelector('[name="has"]');
    if (fHas && !String(data.has || '').trim()) bad.push('what you have');
    if (fBy && !/^\d{4}-\d{2}-\d{2}$/.test(String(data.by || '').trim())) bad.push(fBy.getAttribute('data-msg') || 'the date you need to sign or reply by');
    if (bad.length) {
      var note = form.querySelector('.formerr');
      if (!note) { note = document.createElement('p'); note.className = 'formerr'; form.insertBefore(note, form.querySelector('button')); }
      note.textContent = 'Please add ' + bad.join(', ') + '.';
      note.setAttribute('role', 'alert');
      var first = form.querySelector('input[name="name"]');
      if (first) first.focus();
      if (btn) { btn.disabled = false; btn.textContent = btnText; }
      return;
    }
    var e = form.querySelector('.formerr'); if (e) e.remove();

    // Primary: own endpoint (Resend, own-domain DKIM).
    // Fall back only on a genuine delivery failure. A 4xx is a rejection, not an outage.
    fetch('/api/lead', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
      .then(function (r) {
        if (r.ok) { success(); return; }
        if (r.status >= 400 && r.status < 500) { throw { client: true, status: r.status }; }
        throw new Error('api failed');
      })
      .catch(function (err) {
        if (err && err.client) {
          var note = form.querySelector('.formerr');
          if (!note) { note = document.createElement('p'); note.className = 'formerr'; form.insertBefore(note, form.querySelector('button')); }
          note.textContent = 'Please check the form and try again.';
          if (btn) { btn.disabled = false; btn.textContent = btnText; }
          return;
        }
        formsubmitFallback();
      });
  });
})();

/* practice areas dropdown: tap to open on any narrow or touch device */
(function(){
  var d=document.querySelector('.navdrop'); if(!d) return;
  var t=d.querySelector('.navdrop-t'); if(!t) return;
  t.setAttribute('role','button'); t.setAttribute('aria-expanded','false');
  function narrow(){ return window.matchMedia('(max-width: 900px)').matches || window.matchMedia('(hover: none)').matches; }
  t.addEventListener('click',function(e){
    if(!narrow()) return;
    e.preventDefault(); e.stopPropagation();
    var hdr=document.querySelector('header.site');
    if(hdr) document.documentElement.style.setProperty('--droptop',Math.max(0,hdr.getBoundingClientRect().bottom)+8+'px');
    var open=d.classList.toggle('open');
    t.setAttribute('aria-expanded',open?'true':'false');
  });
  document.addEventListener('click',function(e){
    if(!d.contains(e.target)){ d.classList.remove('open'); t.setAttribute('aria-expanded','false'); }
  });
  d.querySelectorAll('.dropmenu a').forEach(function(a){
    a.addEventListener('click',function(){ d.classList.remove('open'); t.setAttribute('aria-expanded','false'); });
  });
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape'){ d.classList.remove('open'); t.setAttribute('aria-expanded','false'); }
  });
  var startY=null;
  window.addEventListener('scroll',function(){
    if(!d.classList.contains('open')) return;
    if(window.matchMedia('(hover:hover) and (min-width:901px)').matches) return;
    if(startY===null){ startY=window.scrollY; return; }
    if(Math.abs(window.scrollY-startY)>220){ d.classList.remove('open'); t.setAttribute('aria-expanded','false'); startY=null; }
  },{passive:true});
})();

/* focusFirstField: clicking a quote CTA puts the cursor in the name box */
(function(){
  function go(){
    if(location.hash!=='#enquiry') return;
    var f=document.getElementById('enquiry'); if(!f) return;
    var first=f.querySelector('input[name="name"],input:not([type=hidden])');
    if(first) setTimeout(function(){ try{ first.focus({preventScroll:true}); }catch(e){ first.focus(); } },320);
  }
  window.addEventListener('hashchange',go);
  document.addEventListener('click',function(e){
    var a=e.target.closest && e.target.closest('a[href$="#enquiry"]');
    if(a) setTimeout(go,340);
  });
  go();
})();

/* HOVER INTENT: open on hover, close after a delay so cursor drift does not dismiss it */
(function(){
  var d=document.querySelector('.navdrop'); if(!d) return;
  var t=d.querySelector('.navdrop-t'); var m=d.querySelector('.dropmenu'); if(!m) return;
  var timer=null;
  function desktop(){ return window.matchMedia('(hover:hover) and (min-width:901px)').matches; }
  function open(){ if(!desktop()) return; clearTimeout(timer); d.classList.add('open'); if(t) t.setAttribute('aria-expanded','true'); }
  function close(){ if(!desktop()) return; clearTimeout(timer); timer=setTimeout(function(){ d.classList.remove('open'); if(t) t.setAttribute('aria-expanded','false'); },420); }
  [t,m,d].forEach(function(el){
    if(!el) return;
    el.addEventListener('mouseenter',open);
    el.addEventListener('mouseleave',close);
  });
})();

/* Review deck: drag to dismiss with rotation, arrows, counter. */
(function () {
  var deck = document.getElementById('deck');
  if (!deck) return;
  if (window.matchMedia('(max-width: 767px)').matches) return; /* phones: swipe rail */
  var cards = [].slice.call(deck.querySelectorAll('.rcard'));
  if (!cards.length) return;
  var now = document.getElementById('dnow'), all = document.getElementById('dall');
  var idx = 0, n = cards.length;
  if (all) all.textContent = n;

  function layout() {
    cards.forEach(function (c, i) {
      var d = (i - idx + n) % n;
      c.style.transition = 'transform .32s cubic-bezier(.22,.7,.3,1), opacity .28s ease';
      if (d === 0) { c.style.transform = 'translate(0,0) rotate(0deg)'; c.style.opacity = '1'; c.style.zIndex = 30; c.style.pointerEvents = 'auto'; }
      else if (d === 1) { c.style.transform = 'translate(0,14px) scale(.965)'; c.style.opacity = '.55'; c.style.zIndex = 20; c.style.pointerEvents = 'none'; }
      else if (d === 2) { c.style.transform = 'translate(0,26px) scale(.93)'; c.style.opacity = '.28'; c.style.zIndex = 10; c.style.pointerEvents = 'none'; }
      else { c.style.transform = 'translate(0,34px) scale(.91)'; c.style.opacity = '0'; c.style.zIndex = 1; c.style.pointerEvents = 'none'; }
    });
    if (now) now.textContent = idx + 1;
  }

  function go(dir) {
    var top = cards[idx];
    top.style.transition = 'transform .34s ease, opacity .34s ease';
    top.style.transform = 'translate(' + (dir > 0 ? 460 : -460) + 'px,-30px) rotate(' + (dir > 0 ? 16 : -16) + 'deg)';
    top.style.opacity = '0';
    idx = (idx + (dir > 0 ? 1 : n - 1)) % n;
    setTimeout(layout, 210);
  }

  deck.addEventListener('click', function (e) { if (e.target.closest('a')) e.stopPropagation(); });
  document.querySelectorAll('.dnav').forEach(function (b) {
    b.addEventListener('click', function () { go(parseInt(b.getAttribute('data-d'), 10)); });
  });

  var sx = 0, sy = 0, dx = 0, dragging = false, card = null, moved = false;
  function start(x, y) { card = cards[idx]; sx = x; sy = y; dx = 0; dragging = true; moved = false; card.style.transition = 'none'; }
  function move(x, y) {
    if (!dragging || !card) return;
    dx = x - sx; var dy = y - sy;
    if (Math.abs(dx) < 6 && Math.abs(dy) < 6) return;
    if (Math.abs(dy) > Math.abs(dx) * 1.4) { end(true); return; }   /* vertical: let the page scroll */
    moved = true;
    card.style.transform = 'translate(' + dx + 'px,' + (Math.abs(dx) * 0.04) + 'px) rotate(' + (dx * 0.05) + 'deg)';
    card.style.opacity = String(Math.max(0.35, 1 - Math.abs(dx) / 420));
  }
  function end(cancel) {
    if (!dragging || !card) return;
    dragging = false;
    if (!cancel && Math.abs(dx) > 90) { go(dx > 0 ? 1 : -1); }
    else { card.style.transition = 'transform .26s ease, opacity .26s ease'; layout(); }
    card = null;
  }
  deck.addEventListener('pointerdown', function (e) { if (e.target.closest('a,button')) return; start(e.clientX, e.clientY); });
  window.addEventListener('pointermove', function (e) { if (dragging) move(e.clientX, e.clientY); }, { passive: true });
  window.addEventListener('pointerup', function () { end(false); });
  window.addEventListener('pointercancel', function () { end(true); });
  deck.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight') go(1); if (e.key === 'ArrowLeft') go(-1);
  });
  deck.setAttribute('tabindex', '0');
  layout();
})();

/* Quick quote: two fields, same pipe, flagged short:true so conversion can be compared. */
(function () {
  var f = document.getElementById('qqform');
  if (!f) return;
  /* the deadline cannot be in the past: earliest selectable date is today, local time */
  var byEl = f.querySelector('input[name="by"]');
  if (byEl) { var t = new Date(); byEl.min = t.getFullYear() + '-' + String(t.getMonth() + 1).padStart(2, '0') + '-' + String(t.getDate()).padStart(2, '0'); }
  f.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var btn = f.querySelector('button[type="submit"]');
    var label = btn ? btn.innerHTML : '';
    var d = {};
    new FormData(f).forEach(function (v, k) { d[k] = v; });
    var nm = String(d.name || '').trim();
    var ct = String(d.contact || '').trim();
    /* the message sits next to the field it is about (or just above the button) and is scrolled into view,
       so it is never left below the screen or behind the phone keyboard (17 Nov 2026) */
    function err(t, fld) {
      var e = f.querySelector('.qq-err');
      if (!e) { e = document.createElement('p'); e.className = 'qq-err'; e.setAttribute('role','alert'); }
      e.textContent = t;
      if (fld && fld.parentNode) fld.parentNode.insertBefore(e, fld.nextSibling);
      else if (btn && btn.parentNode) btn.parentNode.insertBefore(e, btn);
      else f.appendChild(e);
      if (btn) { btn.disabled = false; btn.innerHTML = label; }
      try { (fld || e).scrollIntoView({ block: 'center', behavior: 'smooth' }); } catch (x) {}
      if (fld && fld.focus) { try { fld.focus({ preventScroll: true }); } catch (x) { fld.focus(); } }
    }
    var L = ({
      ja: { name: 'お名前をご入力ください。', contact: 'メールアドレスまたはWhatsApp番号をご入力ください。', has: 'お手元にあるものをお選びください。', by: '署名または回答の期限をご入力ください。', sending: '送信中…', fail: '送信できませんでした。WhatsAppからご連絡ください。',
            ok: function (e) { return '<b>受け付けました。</b>固定料金のお見積りを' + (e ? 'メール' : 'WhatsApp') + 'で英語にてお送りします。英国の営業時間内は1時間以内に返信します。'; } },
      tr: { name: 'Lütfen adınızı yazın.', contact: 'Lütfen e-posta adresinizi veya WhatsApp numaranızı yazın.', has: 'Lütfen elinizde ne olduğunu seçin.', by: 'Lütfen imzalamanız veya yanıt vermeniz gereken tarihi girin.', sending: 'Gönderiliyor…', fail: 'Gönderilemedi. Lütfen WhatsApp üzerinden yazın.',
            ok: function (e) { return '<b>Alındı.</b> Sabit ücret teklifiniz İngilizce olarak ' + (e ? 'e-posta' : 'WhatsApp') + ' ile gönderilecek. İngiltere mesai saatlerinde bir saat içinde yanıt verilir.'; } },
      de: { name: 'Bitte geben Sie Ihren Namen an.', contact: 'Bitte geben Sie Ihre E-Mail-Adresse oder WhatsApp-Nummer an.', has: 'Bitte wählen Sie aus, was Ihnen vorliegt.', by: 'Bitte geben Sie die Frist für Unterschrift oder Antwort an.', sending: 'Wird gesendet…', fail: 'Das hat nicht geklappt. Bitte schreiben Sie uns per WhatsApp.',
            ok: function (e) { return '<b>Eingegangen.</b> Ihr Festpreisangebot erhalten Sie per ' + (e ? 'E-Mail' : 'WhatsApp') + '. Antwort innerhalb einer Stunde während der britischen Geschäftszeiten.'; } },
      nl: { name: 'Vul uw naam in.', contact: 'Vul uw E-mailadres of WhatsAppnummer in.', has: 'Kies wat u heeft.', by: 'Vul de uiterste datum voor tekenen of antwoorden in.', sending: 'Bezig met verzenden…', fail: 'Dat is niet gelukt. Stuur ons een bericht via WhatsApp.',
            ok: function (e) { return '<b>Ontvangen.</b> U ontvangt uw vaste prijs per ' + (e ? 'E-mail' : 'WhatsApp') + '. Antwoord binnen het uur tijdens Britse kantooruren.'; } },
      sv: { name: 'Skriv ert namn.', contact: 'Skriv er E-postadress eller ert WhatsAppnummer.', has: 'Välj vad ni har.', by: 'Ange sista dag för underskrift eller svar.', sending: 'Skickar…', fail: 'Det gick inte att skicka. Skriv till oss på WhatsApp.',
            ok: function (e) { return '<b>Mottaget.</b> Ni får ert fasta pris via ' + (e ? 'E-post' : 'WhatsApp') + '. Svar inom en timme under brittisk kontorstid.'; } },
      ar: { name: 'يرجى كتابة الاسم.', contact: 'يرجى كتابة البريد الإلكتروني أو رقم واتساب.', has: 'يرجى اختيار ما لديكم.', by: 'يرجى كتابة الموعد النهائي للتوقيع أو الرد.', sending: 'جارٍ الإرسال…', fail: 'تعذّر الإرسال. يرجى مراسلتنا عبر واتساب.',
            ok: function (e) { return '<b>تم الاستلام.</b> يصلكم عرض الأتعاب الثابتة بالإنجليزية عبر ' + (e ? 'البريد الإلكتروني' : 'واتساب') + '. نرد خلال ساعة في أوقات العمل في المملكة المتحدة.'; } },
      fr: { name: 'Veuillez indiquer votre nom.', contact: 'Veuillez indiquer votre courriel ou votre numéro WhatsApp.', has: 'Veuillez choisir ce dont vous disposez.', by: 'Veuillez indiquer la date limite de signature ou de réponse.', sending: 'Envoi en cours…', fail: 'L’envoi n’a pas abouti. Merci de nous écrire sur WhatsApp.',
            ok: function (e) { return '<b>Bien reçu.</b> Votre prix fixe vous parvient par ' + (e ? 'courriel' : 'WhatsApp') + '. Réponse dans l’heure pendant les heures de bureau britanniques.'; } },
      fi: { name: 'Kirjoittakaa nimenne.', contact: 'Kirjoittakaa sähköpostiosoitteenne tai WhatsApp-numeronne.', has: 'Valitkaa, mitä teillä on.', by: 'Antakaa allekirjoituksen tai vastauksen määräpäivä.', sending: 'Lähetetään…', fail: 'Lähetys ei onnistunut. Kirjoittakaa meille WhatsAppissa.',
            ok: function (e) { return '<b>Vastaanotettu.</b> Saatte kiinteän hinnan ' + (e ? 'sähköpostilla' : 'WhatsAppissa') + '. Vastaamme tunnin sisällä Britannian toimistoaikana.'; } }
    })[d.lang] || null;
    var JA = !!L;
    if (nm.length < 2) return err(L ? L.name : 'Please add your name.', f.querySelector('[name="name"]'));
    if (ct.length < 5) return err(L ? L.contact : 'Please add an email address or a WhatsApp number.', f.querySelector('[name="contact"]'));
    var has = String(d.has || '').trim(), by = String(d.by || '').trim();
    var need = String(d.need || '').trim().slice(0, 600);
    if (f.querySelector('[name="has"]') && !has) return err(L ? L.has : 'Please choose what you have.', f.querySelector('[name="has"]'));
    if (f.querySelector('[name="by"]') && !/^\d{4}-\d{2}-\d{2}$/.test(by)) return err(L ? L.by : ((byEl && byEl.getAttribute('data-err')) || 'Please add the date you need to sign or reply by.'), byEl);
    var byLabel = String(d.by_label || '').trim();
    var e = f.querySelector('.qq-err'); if (e) e.remove();
    if (btn) { btn.disabled = true; btn.textContent = L ? L.sending : 'Sending…'; }

    var isEmail = ct.indexOf('@') > -1;
    var payload = {
      name: nm,
      email: isEmail ? ct : '',
      phone: isEmail ? '' : ct,
      matter: d.matter || 'General enquiry',
      message: 'Quick quote request from the first screen. Contact given: ' + ct + (need ? '\nWhat they need: ' + need : '') + (has ? '\nWhat they have: ' + has : '') + (by ? '\n' + (byLabel || 'Sign or reply by') + ': ' + by : ''),
      has: has,
      by: by,
      by_label: byLabel,
      website: d.website || '',
      short: true,
      page: location.pathname,
      referrer: document.referrer || ''
    };
    if (d.lang) payload.lang = String(d.lang).slice(0, 5);
    ['gclid','gbraid','wbraid','msclkid','utm_source','utm_medium','utm_campaign','utm_term','utm_content','landing_page','first_seen'].forEach(function (k) {
      var el = f.querySelector('[name="' + k + '"]') || document.querySelector('form.lead [name="' + k + '"]');
      if (el && el.value) payload[k] = el.value;
    });

    fetch('/api/lead', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
      .then(function (r) {
        if (!r.ok) throw new Error('rejected');
        if (typeof gtag === 'function') { gtag('event', 'conversion', { send_to: 'AW-17980143249/_293CM3WqaIcEJHtzP1C' }); } try { if (typeof window.clarity === 'function') { window.clarity('event', 'form_submit'); setTimeout(function () { try { window.clarity('stop'); } catch (e) {} }, 1500); } } catch (e) {}
      if (typeof gtag === 'function' && location.pathname === '/gulf') { var gl = (window.WL_GULF_LABELS || {}).form_submit; gtag('event', 'gulf_form_submit', gl ? { send_to: gl, event_category: 'gulf' } : { event_category: 'gulf' }); } if (typeof gtag === 'function' && window.WL_PAGE_EVENTS && window.WL_PAGE_EVENTS.prefix) { var pe = window.WL_PAGE_EVENTS, pl = (pe.labels || {}).form_submit; gtag('event', pe.prefix + '_form_submit', pl ? { send_to: pl, event_category: pe.prefix } : { event_category: pe.prefix }); }
        window.uetq = window.uetq || []; window.uetq.push('event', 'submit', { event_category: 'form', event_label: 'quick_quote' }); try{if(typeof window.va==='function')window.va('event',{name:'form_submit',data:{path:location.pathname,form:'quick_quote',button_version:(document.documentElement.getAttribute('data-qqv')||'')}});}catch(e){}
        var wrap = document.getElementById('qq');
        wrap.innerHTML = L
          ? '<p class="qq-ok">' + L.ok(isEmail) + '</p>'
          : '<p class="qq-ok"><b>Received.</b> Your fixed quote follows by ' + (isEmail ? 'email' : 'WhatsApp') + ', replies within the hour in business hours.</p>';
      })
      .catch(function () { err(L ? L.fail : 'That did not send. Please use WhatsApp or the full form below.'); });
  });
})();

/* MOBILE QUOTE ROUTE: under 768px, "Get a quote" lands on the quick quote form and puts the cursor in it */
(function(){
  function phone(){ return window.matchMedia('(max-width: 767px)').matches; }
  function qq(){ var q=document.getElementById('qq'); return q && q.offsetParent!==null ? q : null; }
  document.addEventListener('click',function(e){
    var a=e.target.closest && e.target.closest('header.site a.btn, .actionbar a.primary');
    if(!a || !phone()) return;
    var q=qq(); if(!q) return;
    e.preventDefault();
    q.scrollIntoView({behavior:'smooth',block:'start'});
    var f=q.querySelector('input[name="name"]');
    if(f) setTimeout(function(){ try{ f.focus({preventScroll:true}); }catch(err){ f.focus(); } },380);
  });
})();

/* PHONE ACTION BAR: hidden while the hero quick quote form is on screen */
(function(){
  var f=document.getElementById('qqform'); if(!f || !('IntersectionObserver' in window)) return;
  var root=document.documentElement;
  root.classList.add('qq-inview','qq-obs');
  new IntersectionObserver(function(es){
    es.forEach(function(e){ root.classList.toggle('qq-inview', e.isIntersecting); });
  },{threshold:0}).observe(f);
})();

/* PHONE HOMEPAGE (under 768px): swipe rails with dots, practice accordion */
(function(){
  if(!document.body.classList.contains('home')) return;
  if(!window.matchMedia('(max-width: 767px)').matches) return;
  /* frame 2: proof points move out of the hero into their own screen */
  var p4=document.querySelector('.hero .proof4'), fb=document.querySelector('section.fastband');
  if(p4 && fb){ var k=fb.querySelector('.k'); if(k) k.textContent='Why clients instruct us'; fb.appendChild(p4); }
  var rails=[document.getElementById('deck')].concat([].slice.call(document.querySelectorAll('.home .steps')),[document.querySelector('.arts')]);
  rails.forEach(function(r){
    if(!r) return;
    var items=[].slice.call(r.children).filter(function(c){return c.nodeType===1;});
    if(items.length<2) return;
    items.forEach(function(c){ c.removeAttribute('style'); c.classList.remove('reveal'); c.classList.add('in'); });
    var dots=document.createElement('div'); dots.className='mdots'; dots.setAttribute('aria-hidden','true');
    items.forEach(function(_,i){ var d=document.createElement('span'); if(!i) d.className='on'; dots.appendChild(d); });
    r.parentNode.insertBefore(dots,r.nextSibling);
    var t=null;
    r.addEventListener('scroll',function(){
      clearTimeout(t); t=setTimeout(function(){
        var w=items[0].getBoundingClientRect().width+12;
        var i=Math.round(r.scrollLeft/w); if(r.scrollLeft+r.clientWidth>=r.scrollWidth-4) i=items.length-1;
        [].forEach.call(dots.children,function(d,k){ d.classList.toggle('on',k===i); });
      },60);
    },{passive:true});
  });
  var groups=[].slice.call(document.querySelectorAll('.home .pgroup'));
  groups.forEach(function(g,i){
    var h=g.querySelector('.glabel'); if(!h) return;
    h.setAttribute('role','button'); h.setAttribute('tabindex','0');
    h.setAttribute('aria-expanded','false');
    function toggle(){ var o=g.classList.toggle('open'); h.setAttribute('aria-expanded',o?'true':'false'); }
    h.addEventListener('click',toggle);
    h.addEventListener('keydown',function(e){ if(e.key==='Enter'||e.key===' '){ e.preventDefault(); toggle(); } });
    var img=g.querySelector('img.bandimg'); if(img){ img.addEventListener('click',toggle); img.setAttribute('loading','lazy'); }
  });
})();

/* PRACTICE AREAS MENU on phones and tablets: tap a group heading to open it; the group holding the current page starts open */
(function(){
  var m=document.querySelector('.dropmenu'); if(!m) return;
  function small(){ return window.matchMedia('(max-width:900px)').matches; }
  var here=location.pathname.replace(/\.html$/,'').replace(/\/$/,'')||'/';
  m.querySelectorAll('.dmcol').forEach(function(c){
    var b=c.querySelector('b'); if(!b) return;
    b.setAttribute('role','button'); b.setAttribute('tabindex','0'); b.setAttribute('aria-expanded','false');
    c.querySelectorAll('a').forEach(function(a){ if((a.getAttribute('href')||'').replace(/\/$/,'')===here){ c.classList.add('open'); b.setAttribute('aria-expanded','true'); } });
    function t(e){ if(!small()) return; e.preventDefault(); e.stopPropagation(); var o=c.classList.toggle('open'); b.setAttribute('aria-expanded',o?'true':'false'); }
    b.addEventListener('click',t);
    b.addEventListener('keydown',function(e){ if(e.key==='Enter'||e.key===' ') t(e); });
  });
})();

/* Footer groups: on phones each practice group opens on tap (5 Dec 2026) */
(function(){
  var f=document.querySelector('footer.site .fcols'); if(!f || f.classList.contains('fjs')) return;
  f.classList.add('fjs');
  [].forEach.call(f.querySelectorAll('.fg button'),function(b){
    b.addEventListener('click',function(){ var o=b.getAttribute('aria-expanded')==='true'; b.setAttribute('aria-expanded',o?'false':'true'); b.closest('.fg').classList.toggle('open',!o); });
  });
})();

/* Desktop: move the quick quote form to the top of the hero's right column so it is in the first screen (5 Dec 2026) */
(function(){
  var q=document.getElementById('qq'), h=document.querySelector('section.hero');
  if(!q || !h || q.classList.contains('qq-guide') || !h.contains(q) || !window.matchMedia) return;
  var art=h.querySelector('.art'); if(!art) return;
  var home=q.parentNode, next=q.nextSibling, mq=window.matchMedia('(min-width:901px)');
  function place(){
    if(mq.matches){ if(q.parentNode!==art){ art.insertBefore(q,art.firstChild); h.classList.add('qq-side'); } }
    else if(q.parentNode===art){ home.insertBefore(q,next); h.classList.remove('qq-side'); }
  }
  place();
  if(mq.addEventListener) mq.addEventListener('change',place); else if(mq.addListener) mq.addListener(place);
})();

/* 8 Dec 2026: "More about this" fold and "See all fees" on phones. Links into folded content open it first. */
(function(){
  var d=document,h=d.documentElement;
  function open(){h.classList.add('mf-open');var b=d.querySelector('.mfold-btn');if(b)b.setAttribute('aria-expanded','true');}
  d.addEventListener('click',function(e){
    var t=e.target; if(!t||!t.closest) return;
    if(t.closest('.mfold-btn')){open();var m=d.querySelector('.mfold');if(m&&m.scrollIntoView)m.scrollIntoView({block:'start'});try{if(typeof window.va==='function')window.va('event',{name:'more_open',data:{path:location.pathname}});}catch(x){}return;}
    var fm=t.closest('.fees-more'); if(fm){var s=fm.closest('.schedule');if(s)s.classList.add('all');return;}
    var a=t.closest('a[href^="#"]'); if(a){var id=a.getAttribute('href').slice(1),el=id&&d.getElementById(id);if(el&&el.closest('.mfold'))open();}
  });
  try{ if(location.hash){var el=d.getElementById(location.hash.slice(1)); if(el&&el.closest('.mfold')) open();} }catch(x){}
})();

/* 16 Dec 2026: quote button version (xmas_red until 27 Dec 2026 00:00 UK, then gold) and the Santa hat */
(function(){var de=document.documentElement,v=de.getAttribute('data-qqv');if(!v){v=Date.now()<Date.UTC(2026,11,27)?'xmas_red':'gold';de.setAttribute('data-qqv',v);}if(v!=='xmas_red')return;var s='<svg class="qq-hat" viewBox="0 0 40 34" aria-hidden="true" focusable="false"><path d="M6 25C8 12 18 3 31 6C27 9 28 16 30 25Z" fill="#D4122F" stroke="#8E0A1F" stroke-width="1"/><circle cx="33" cy="7" r="4.6" fill="#FFFFFF" stroke="#C9CFD8" stroke-width=".8"/><rect x="3" y="22" width="30" height="8.5" rx="4.2" fill="#FFFFFF" stroke="#C9CFD8" stroke-width=".8"/></svg>';function put(){[].forEach.call(document.querySelectorAll('button.qq-btn'),function(b){if(!b.querySelector('.qq-hat'))b.insertAdjacentHTML('afterbegin',s);});}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',put);else put();})();
