/* Western Legal - ad attribution & click conversions (adapted for this site)
   Form-submit conversion is NOT fired here: wl.js fires it success-only
   (AW-17980143249/_293CM3WqaIcEJHtzP1C). This file: gclid/UTM capture (90d),
   hidden-field injection, WhatsApp/phone click conversions. */
(function () {
  'use strict';
  var CONFIG = {
    CONV_FORM_SUBMIT: '',            // intentionally empty - handled in wl.js on success
    CONV_PHONE_CLICK: 'AW-17980143249/vvkCCNLK7OUcEJHtzP1C',    // Phone click, Secondary/Observation
    CONV_WHATSAPP_CLICK: 'AW-17980143249/0WpDCNXK7OUcEJHtzP1C', // WhatsApp click, Secondary/Observation
    STORAGE_KEY: 'wl_attribution',
    TTL_DAYS: 90
  };
  var TRACKED_PARAMS = ['gclid','gbraid','wbraid','msclkid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'];
  function readStored(){try{var raw=localStorage.getItem(CONFIG.STORAGE_KEY);if(!raw)return null;var d=JSON.parse(raw);if(Date.now()-d.first_seen_ts>CONFIG.TTL_DAYS*864e5){localStorage.removeItem(CONFIG.STORAGE_KEY);return null;}return d;}catch(e){return null;}}
  function captureFromUrl(){var p=new URLSearchParams(window.location.search);var found={},has=false;TRACKED_PARAMS.forEach(function(k){var v=p.get(k);if(v){found[k]=v;has=true;}});var ex=readStored()||{};/* Google AI answers (googsrc=ai-uk in the landing URL) count as a source, first touch only: never over an ad click or a UTM source already held or in this URL */if(p.get('googsrc')==='ai-uk'&&!has&&!(ex.gclid||ex.gbraid||ex.wbraid||ex.msclkid||ex.utm_source)){found.utm_source='google_ai';has=true;}if(!has)return;var m=Object.assign({},ex,found);if(ex.gclid)m.gclid=ex.gclid;m.landing_page=ex.landing_page||(window.location.pathname+window.location.search);m.first_seen_ts=ex.first_seen_ts||Date.now();m.first_seen=ex.first_seen||new Date().toISOString();try{localStorage.setItem(CONFIG.STORAGE_KEY,JSON.stringify(m));}catch(e){}}
  var LEAD_FIELDS=['gclid','gbraid','wbraid','msclkid','utm_source','utm_medium','utm_campaign','utm_term','utm_content','landing_page','first_seen'];
  function injectHiddenFields(){var d=readStored();if(!d)return;document.querySelectorAll('form').forEach(function(f){LEAD_FIELDS.forEach(function(n){if(!d[n])return;var i=f.querySelector('input[name="'+n+'"]');if(!i){i=document.createElement('input');i.type='hidden';i.name=n;f.appendChild(i);}i.value=d[n];});});}
  function uet(name){try{if(window.uetq)window.uetq.push('event',name,{event_category:'contact'});}catch(e){}}
  function fire(sendTo){if(typeof window.gtag!=='function')return;if(!sendTo||!/^AW-\d+\/(?=[A-Za-z0-9_-]*[a-z])[A-Za-z0-9_-]{8,}$/.test(sendTo))return;window.gtag('event','conversion',{send_to:sendTo});}
  function bind(){document.addEventListener('click',function(e){var a=e.target.closest?e.target.closest('a[href]'):null;if(!a)return;var h=a.getAttribute('href')||'';if(h.indexOf('tel:')===0){fire(CONFIG.CONV_PHONE_CLICK);uet('phone_click');gulf('phone_tap');va('phone_tap',{path:location.pathname});}else if(/wa\.me|api\.whatsapp\.com|whatsapp:/.test(h)){tapPost();fire(CONFIG.CONV_WHATSAPP_CLICK);uet('whatsapp_click');gulf('whatsapp_tap');pageEv('whatsapp_tap');try{if(typeof window.clarity==='function')window.clarity('event','whatsapp_tap');}catch(e){}va('whatsapp_tap',{path:location.pathname,where:(a.className||'').indexOf('wa-float')>-1?'float':(a.closest('nav.actionbar')?'bar':'body')});}});}
  function va(n,d){try{if(typeof window.va==='function')window.va('event',{name:n,data:d||{}});}catch(e){}}
  function pageEv(n){try{var pe=window.WL_PAGE_EVENTS;if(!pe||!pe.prefix||typeof window.gtag!=='function')return;var L=(pe.labels||{})[n];window.gtag('event',pe.prefix+'_'+n,L?{send_to:L,event_category:pe.prefix}:{event_category:pe.prefix});}catch(e){}}
  function gulf(n){try{if(location.pathname!=='/gulf'||typeof window.gtag!=='function')return;var L=(window.WL_GULF_LABELS||{})[n];window.gtag('event','gulf_'+n,L?{send_to:L,event_category:'gulf'}:{event_category:'gulf'});}catch(e){}}
  function bindFunnel(){var started=false;document.addEventListener('focusin',function(e){if(started)return;var f=e.target&&e.target.closest?e.target.closest('form'):null;if(!f)return;started=true;va('form_start',{path:location.pathname,form:f.id||f.className||'form',button_version:(document.documentElement.getAttribute('data-qqv')||'')});});
    var seen=false,price=document.querySelector('.qq-fee,.fee');if(price&&'IntersectionObserver' in window){var io=new IntersectionObserver(function(en){en.forEach(function(x){if(!seen&&x.isIntersecting){seen=true;va('price_seen',{path:location.pathname,ms:Math.round(performance.now())});io.disconnect();}});},{threshold:0.5});io.observe(price);}
    var d25=false,d50=false,d75=false;window.addEventListener('scroll',function(){var h=document.documentElement,p=(h.scrollTop+window.innerHeight)/h.scrollHeight;if(!d25&&p>0.25){d25=true;va('scroll_25',{path:location.pathname});}if(!d50&&p>0.5){d50=true;va('scroll_50',{path:location.pathname});}if(!d75&&p>0.75){d75=true;va('scroll_75',{path:location.pathname});}},{passive:true});}
  /* 8 Dec 2026: a WhatsApp tap is reported to /api/lead as its own event (click ids, page, time; no name or contact) */
  function tapPost(){try{var d=readStored()||{};var b={event:'whatsapp_tap',page:location.pathname,ts:new Date().toISOString()};['gclid','gbraid','wbraid','msclkid','utm_campaign','utm_term','landing_page','first_seen'].forEach(function(k){if(d[k])b[k]=d[k];});var j=JSON.stringify(b);if(navigator.sendBeacon){navigator.sendBeacon('/api/lead',new Blob([j],{type:'application/json'}));}else{fetch('/api/lead',{method:'POST',headers:{'Content-Type':'application/json'},body:j,keepalive:true});}}catch(e){}}
  /* visitors who arrived from an ad say so in the prefilled WhatsApp message on the first screen button */
  function adPrefill(){var d=readStored();if(!d||!(d.gclid||d.gbraid||d.wbraid||d.msclkid))return;document.querySelectorAll('a.wa1-btn').forEach(function(a){var h=a.getAttribute('href')||'';if(h.indexOf('saw%20your%20ad')>-1)return;a.setAttribute('href',h+'%20I%20saw%20your%20ad.');});}
  function init(){captureFromUrl();injectHiddenFields();adPrefill();bind();bindFunnel();}
  if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',init);}else{init();}
  window.WL_getAttribution=readStored;
})();
