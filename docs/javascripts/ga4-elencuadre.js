/* GA4 Somos El Encuadre G-ZJ0FN2SWBL — solo tras consentimiento (ee-cookies=all).
   Eventos: post_read, source_click, telegram_click, video_click, cross_click,
   share_click, social_click. Dimensiones: post_format, content_section,
   source_name, destination. Ver docs: GUIA_MAESTRA_DOC.md / ANALYTICS. */
(function () {
  'use strict';
  var MID = 'G-ZJ0FN2SWBL';
  var loaded = false, readSent = false;

  function section() {
    var p = location.pathname;
    if (p === '/' || p === '/index.html') return 'home';
    if (p.indexOf('/analisis/') === 0) return 'analisis';
    if (p.indexOf('/noticias/') === 0) return 'noticias';
    return p.split('/')[1] || 'otros';
  }
  function format() {
    var p = location.pathname.toLowerCase();
    if (p.indexOf('/noticias/') === 0) return 'noticia';
    if (p.indexOf('dossier') > -1) return 'dossier';
    if (p.indexOf('angulo') > -1 || p.indexOf('ángulo') > -1) return 'angulo';
    if (p.indexOf('pildora') > -1 || p.indexOf('píldora') > -1) return 'pildora';
    if (p.indexOf('/analisis/') === 0) return 'hero';
    return section();
  }
  function base() {
    return { post_format: format(), content_section: section(),
             page_path: location.pathname };
  }
  function send(name, params) {
    if (!loaded || typeof window.gtag !== 'function') return;
    var p = base(); if (params) for (var k in params) p[k] = params[k];
    window.gtag('event', name, p);
  }
  function load() {
    if (loaded) return; loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('consent', 'default', {
      ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied',
      analytics_storage: 'granted' });
    window.gtag('js', new Date());
    window.gtag('config', MID, { anonymize_ip: true, send_page_view: true });
    var s = document.createElement('script'); s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + MID;
    document.head.appendChild(s);
    armRead();
  }
  function armRead() {
    if (section() !== 'analisis' && section() !== 'noticias') return;
    function maybe() {
      if (readSent) return;
      var h = document.documentElement;
      var pct = (h.scrollTop + innerHeight) / Math.max(h.scrollHeight, 1);
      if (pct >= 0.5) { readSent = true; send('post_read', { read_depth: '50' }); }
    }
    addEventListener('scroll', maybe, { passive: true });
    setTimeout(function () {
      if (!readSent && document.visibilityState === 'visible') {
        readSent = true; send('post_read', { read_depth: '30s' });
      }
    }, 30000);
  }
  document.addEventListener('click', function (e) {
    var accept = e.target.closest && e.target.closest('#ee-cookie-accept');
    if (accept) { setTimeout(load, 0); return; }
    if (!loaded) return;
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var href = a.href || '', host = '';
    try { host = new URL(href).hostname.replace(/^www\./, ''); } catch (_) {}
    var share = a.closest('.ee-share-box, .ee-share');
    if (share) return send('share_click', { destination: host || 'copy' });
    if (host === 't.me') return send('telegram_click', { destination: 'telegram' });
    if (host.indexOf('youtube.') > -1 || host === 'youtu.be')
      return send('video_click', { destination: 'youtube' });
    if (host === 'oporapid.pages.dev' || host === 'eyrapid.pages.dev')
      return send('cross_click', { destination: host.split('.')[0] });
    if (['x.com','instagram.com','threads.net','facebook.com','api.whatsapp.com',
         'linkedin.com','reddit.com','bsky.app'].indexOf(host) > -1)
      return send('social_click', { destination: host });
    if (host && host !== location.hostname)
      return send('source_click', { source_name: host, destination: host,
                                    link_text: (a.textContent || '').trim().slice(0, 80) });
  }, true);

  try {
    if (localStorage.getItem('ee-cookies') === 'all') load();
  } catch (_) {}
})();
