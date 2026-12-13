/* Western Legal consent banner. Defaults are set inline in <head> before any tag loads.
   This file only renders the notice and applies the visitor's choice. */
(function () {
  var KEY = 'wl_consent';
  function read() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function write(v) { try { localStorage.setItem(KEY, v); localStorage.setItem(KEY + '_at', new Date().toISOString()); } catch (e) {} }

  function apply(state) {
    var g = state === 'accepted' ? 'granted' : 'denied';
    if (typeof window.gtag === 'function') {
      window.gtag('consent', 'update', {
        ad_storage: g, analytics_storage: g, ad_user_data: g, ad_personalization: g
      });
    }
    window.uetq = window.uetq || [];
    window.uetq.push('consent', 'update', { ad_storage: g });
    clarityConsent(state);
  }

  /* Microsoft Clarity, project zqbaeeftbb (9 Dec 2026, option 2).
     Loaded on every page before the cookie choice, with no consent call, so in the UK it runs without cookies
     and measures each page view separately. The stored choice is passed to Clarity on every page.
     Not loaded on the legal pages or once the visitor has opted out (localStorage wl_no_clarity).
     Input masking is left at Clarity's default, so text typed into forms is not recorded. */
  var NOC = 'wl_no_clarity';
  function optedOut() { try { return !!localStorage.getItem(NOC); } catch (e) { return false; } }
  function legalPage() { return /^\/(privacy|terms|complaints)(\.html)?\/?$/.test(location.pathname); }
  function variant() {
    var v = null;
    try { v = sessionStorage.getItem('wl_variant'); } catch (e) {}
    if (!v) { v = new URLSearchParams(location.search).get('v') === 'b' ? 'b' : 'a'; try { sessionStorage.setItem('wl_variant', v); } catch (e) {} }
    return v;
  }
  function clarityConsent(state) {
    if (typeof window.clarity !== 'function') return;
    var g = state === 'accepted' ? 'granted' : 'denied';
    try { window.clarity('consentv2', { ad_Storage: g, analytics_Storage: g }); } catch (e) {}
  }
  function clarityLoad() {
    var v = variant();
    if (optedOut() || legalPage()) return;
    (function (c, l, a, r, i, t, y) {
      c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments); };
      t = l.createElement(r); t.async = 1; t.src = 'https://www.clarity.ms/tag/' + i;
      y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y);
    })(window, document, 'clarity', 'script', 'zqbaeeftbb');
    try {
      var q = new URLSearchParams(location.search), d = {};
      try { d = JSON.parse(localStorage.getItem('wl_attribution') || '{}') || {}; } catch (e) {}
      var camp = q.get('utm_campaign') || d.utm_campaign, term = q.get('utm_term') || d.utm_term;
      if (camp) window.clarity('set', 'utm_campaign', String(camp));
      if (term) window.clarity('set', 'utm_term', String(term));
      window.clarity('set', 'landing_page', String(d.landing_page || location.pathname).split('?')[0]);
      window.clarity('set', 'variant', v);
    } catch (e) {}
  }
  clarityLoad();
  var OFF = 'Usage measurement is off on this browser';
  function markOff() { document.querySelectorAll('a[data-no-clarity]').forEach(function (a) { a.textContent = OFF; }); }
  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[data-no-clarity]') : null;
    if (!a) return;
    e.preventDefault();
    try { localStorage.setItem(NOC, new Date().toISOString()); } catch (err) {}
    try { if (typeof window.clarity === 'function') window.clarity('stop'); } catch (err) {}
    markOff();
  });
  var MEASURE = '<p class="consent-measure">We also measure how pages are used (scrolling, taps, where visitors stop) without cookies, to improve the site. You can switch this off at any time: <a href="#" data-no-clarity>' + (optedOut() ? OFF : 'Opt out of usage measurement') + '</a>.</p>';

  function close(el) { el.classList.remove('show'); document.body.classList.remove('consent-open'); document.documentElement.classList.remove('cpending'); setTimeout(function () { el.remove(); }, 220); }

  var LANG = (document.documentElement.lang || '').toLowerCase().slice(0, 2);
  var JA = LANG === 'ja', TR = LANG === 'tr';
  /* Local language desks (22 Oct 2026): German, Dutch, Swedish, Finnish banner text */
  var X = ({
    de: { t: 'Cookies auf dieser Website', l: 'Wir verwenden notwendige Cookies, damit die Website funktioniert. Mit Ihrer Einwilligung verwenden wir zusätzlich Analyse- und Werbe-Cookies, um zu verstehen, wie die Website gefunden und genutzt wird. Sie können Ihre Wahl jederzeit ändern. Einzelheiten in unserer <a href="/privacy">Datenschutzerklärung</a> (Englisch).', s: 'Mit Ihrer Einwilligung verwenden wir Analyse- und Werbe-Cookies. <a href="/privacy">Datenschutzerklärung</a>', a: 'Akzeptieren', e: 'Nur notwendige' },
    nl: { t: 'Cookies op deze website', l: 'Wij gebruiken noodzakelijke cookies om de website te laten werken. Met uw toestemming gebruiken wij ook analytische en advertentiecookies om te begrijpen hoe de website wordt gevonden en gebruikt. U kunt uw keuze altijd wijzigen. Zie onze <a href="/privacy">privacyverklaring</a> (Engels).', s: 'Met uw toestemming gebruiken wij analytische en advertentiecookies. <a href="/privacy">Privacyverklaring</a>', a: 'Accepteren', e: 'Alleen nodig' },
    sv: { t: 'Kakor på webbplatsen', l: 'Vi använder nödvändiga kakor för att webbplatsen ska fungera. Med ert samtycke använder vi också analys- och annonskakor för att förstå hur webbplatsen hittas och används. Ni kan ändra ert val när som helst. Läs mer i vår <a href="/privacy">integritetspolicy</a> (på engelska).', s: 'Med ert samtycke använder vi analys- och annonskakor. <a href="/privacy">Integritetspolicy</a>', a: 'Godkänn', e: 'Bara nödvändiga' },
    fi: { t: 'Evästeet tällä sivustolla', l: 'Käytämme välttämättömiä evästeitä, jotta sivusto toimii. Suostumuksellanne käytämme myös analytiikka- ja mainosevästeitä ymmärtääksemme, miten sivusto löydetään ja miten sitä käytetään. Voitte muuttaa valintaanne milloin tahansa. Lisätietoja <a href="/privacy">tietosuojaselosteessamme</a> (englanniksi).', s: 'Suostumuksellanne käytämme analytiikka- ja mainosevästeitä. <a href="/privacy">Tietosuojaseloste</a>', a: 'Hyväksy', e: 'Vain pakolliset' }
  })[LANG] || null;
  /* The notice must never sit over the quote form. If the bottom bar would cover a field or
     button of the form in view, the notice moves to the top of the page, in the page flow. */
  function clear(w) {
    if (window.innerWidth < 768 || w.classList.contains('top')) return;
    var q = document.getElementById('qq'); if (!q) return;
    var c = w.getBoundingClientRect(), off = parseFloat(getComputedStyle(w).bottom) || 0, top = window.innerHeight - c.height - off, hit = false;
    q.querySelectorAll('.wa1-btn,input:not([type=hidden]),textarea,select,button').forEach(function (e) {
      if (!e.offsetParent) return;
      var r = e.getBoundingClientRect();
      if (r.top < window.innerHeight && r.bottom > top) hit = true;
    });
    if (hit) { w.classList.add('top'); document.body.insertBefore(w, document.body.firstChild); document.body.classList.remove('consent-open'); }
  }
  function banner() {
    var w = document.createElement('div');
    w.className = 'consent';
    w.setAttribute('role', 'dialog');
    w.setAttribute('aria-live', 'polite');
    w.setAttribute('aria-label', 'Cookie choices');
    if (X) {
      w.innerHTML =
        '<div class="consent-in"><div class="consent-copy"><b>' + X.t + '</b><p class="cc-long">' + X.l + '</p><p class="cc-short">' + X.s + '</p></div>' +
        '<div class="consent-btns"><button type="button" class="btn" data-c="accepted">' + X.a + '</button><button type="button" class="btn ghost" data-c="essential">' + X.e + '</button></div></div>';
    } else
    w.innerHTML =
      '<div class="consent-in">' +
        '<div class="consent-copy">' +
          (JA ? '<b>クッキーについて</b>' : TR ? '<b>Çerezler</b>' : '<b>Cookies on this site</b>') +
          (TR ? '<p class="cc-long">Sitenin çalışması için gerekli çerezleri kullanırız. Onayınız olursa, sitenin nasıl bulunduğunu ve kullanıldığını anlamak için analiz ve reklam çerezlerini de kullanırız. Tercihinizi istediğiniz zaman değiştirebilirsiniz. Ayrıntılar için <a href="/privacy">gizlilik bildirimimize</a> (İngilizce) bakın.</p>' + '<p class="cc-short">Onayınızla analiz ve reklam çerezleri kullanırız. <a href="/privacy">Gizlilik bildirimi</a></p>' : '') +
          (JA ? '<p class="cc-long">本サイトの動作に必要なクッキーを使用します。ご同意いただいた場合に限り、サイトの利用状況を把握するための分析用・広告用クッキーも使用します。設定はいつでも変更できます。詳しくは<a href="/privacy">プライバシーポリシー</a>（英語）をご覧ください。</p>' +
                '<p class="cc-short">ご同意いただいた場合に限り、分析用・広告用クッキーを使用します。<a href="/privacy">プライバシーポリシー</a></p>' : '') +
          ((JA || TR) ? '' : '<p class="cc-long">We use essential cookies to make the site work. With your permission we also use analytics and advertising cookies to understand how the site is found and used. You can change your choice at any time. See our <a href="/privacy">privacy notice</a>.</p>' +
          '<p class="cc-short">We use analytics and advertising cookies with your permission. <a href="/privacy">Privacy notice</a></p>') +
        '</div>' +
        '<div class="consent-btns">' +
          '<button type="button" class="btn" data-c="accepted">' + (JA ? '同意する' : TR ? 'Kabul et' : 'Accept') + '</button>' +
          '<button type="button" class="btn ghost" data-c="essential">' + (JA ? '必須のみ' : TR ? 'Yalnızca zorunlu' : 'Essential only') + '</button>' +
        '</div>' +
      '</div>';
    w.insertAdjacentHTML('beforeend', MEASURE);
    /* wide screens: one slim line, so the opt out link rides in the short text */
    var sh = w.querySelector('.cc-short');
    if (sh) sh.insertAdjacentHTML('beforeend', '<span class="cc-opt"> Page use is also measured without cookies: <a href="#" data-no-clarity>' + (optedOut() ? OFF : 'Opt out of usage measurement') + '</a>.</span>');
    document.body.appendChild(w);
    document.body.classList.add('consent-open');
    requestAnimationFrame(function () { w.classList.add('show'); clear(w); });
    window.addEventListener('resize', function () { if (w.parentNode) clear(w); });
    window.addEventListener('load', function () { if (w.parentNode) clear(w); });
    [300, 900, 2000].forEach(function (t) { setTimeout(function () { if (w.parentNode) clear(w); }, t); });
    w.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-c]');
      if (!b) return;
      var choice = b.getAttribute('data-c');
      write(choice);
      apply(choice);
      close(w);
    });
  }

  /* On a phone, a page with the quick quote form keeps the cookie notice back while that form is on screen,
     so the notice never sits over the form or its button. It appears once the visitor scrolls past the form
     or after the form has been sent. Nothing optional is set before a choice: consent stays denied until then
     (17 Nov 2026). */
  function later(show) {
    var qq = document.getElementById('qq');
    var phone = window.matchMedia && window.matchMedia('(max-width: 767px)').matches;
    if (!phone || !qq || qq.offsetParent === null || !('IntersectionObserver' in window)) { show(); return; }
    var done = false, io, t;
    function go() { if (done) return; done = true; if (io) io.disconnect(); clearInterval(t); show(); }
    io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (!e.isIntersecting) go(); }); }, { threshold: 0 });
    io.observe(qq);
    t = setInterval(function () { if (document.querySelector('#qq .qq-ok')) go(); }, 1000);
  }
  function init() {
    var stored = read();
    if (optedOut()) markOff();
    if (stored) { apply(stored); document.documentElement.classList.remove('cpending'); }
    else { later(banner); }
    document.addEventListener('click', function (e) {
      var a = e.target.closest('a[href="#cookie-settings"],a[data-cookie-settings]');
      if (!a) return;
      e.preventDefault();
      try { localStorage.removeItem(KEY); } catch (err) {}
      document.documentElement.classList.add('cpending');
      if (!document.querySelector('.consent')) banner();
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
