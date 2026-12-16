/* Consent Mode v2 + banner de cookies — Somos El Encuadre.
   Carga ANTES que ga4-elencuadre.js (mkdocs.yml extra_javascript).
   - Consent default: todo denied (ad_storage, ad_user_data,
     ad_personalization, analytics_storage).
   - Si hay decisión guardada, consent update inmediato con esa decisión.
   - Banner: Aceptar todo / Rechazar todo / Configurar (analítica y
     publicidad por separado). Sin decisión guardada no se carga GA4.
   - Persistencia: localStorage ee-consent-v2 {v,analytics,ads,ts};
     ee-cookies legacy sincronizado (all/essential) por compatibilidad.
   - Reapertura: cualquier elemento [data-ee-consent-open] (footer) o
     window.eeConsent.open(). Cambios emiten 'ee-consent-change'. */
(function () {
  'use strict';
  var KEY = 'ee-consent-v2', LEGACY = 'ee-cookies';

  window.dataLayer = window.dataLayer || [];
  if (typeof window.gtag !== 'function') {
    window.gtag = function () { window.dataLayer.push(arguments); };
  }
  window.gtag('consent', 'default', {
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied',
    analytics_storage: 'denied',
    wait_for_update: 500
  });

  function read() {
    try {
      var raw = localStorage.getItem(KEY);
      if (raw) {
        var p = JSON.parse(raw);
        if (p && typeof p.analytics === 'boolean' && typeof p.ads === 'boolean')
          return { analytics: p.analytics, ads: p.ads, ts: p.ts || null };
      }
      var legacy = localStorage.getItem(LEGACY);
      if (legacy === 'all') return { analytics: true, ads: false, ts: null, migrated: true };
      if (legacy === 'essential') return { analytics: false, ads: false, ts: null, migrated: true };
    } catch (_) {}
    return null;
  }

  var prefs = read();

  function applyConsent(p) {
    window.gtag('consent', 'update', {
      ad_storage: p.ads ? 'granted' : 'denied',
      ad_user_data: p.ads ? 'granted' : 'denied',
      ad_personalization: p.ads ? 'granted' : 'denied',
      analytics_storage: p.analytics ? 'granted' : 'denied'
    });
  }

  function persist(p) {
    prefs = { analytics: !!p.analytics, ads: !!p.ads, ts: new Date().toISOString() };
    try {
      localStorage.setItem(KEY, JSON.stringify(
        { v: 2, analytics: prefs.analytics, ads: prefs.ads, ts: prefs.ts }));
      localStorage.setItem(LEGACY, prefs.analytics ? 'all' : 'essential');
    } catch (_) {}
    applyConsent(prefs);
    try {
      document.dispatchEvent(new CustomEvent('ee-consent-change', { detail: prefs }));
    } catch (_) {}
    return prefs;
  }

  if (prefs) {
    applyConsent(prefs);
    if (prefs.migrated) persist(prefs);
  }

  /* ---------- Banner ---------- */
  var banner = null;

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  }

  function build() {
    banner = el('div', 'ee-cookie-notice');
    banner.id = 'ee-cookie-notice';
    banner.setAttribute('role', 'dialog');
    banner.setAttribute('aria-label', 'Preferencias de cookies');
    banner.style.display = 'none';

    var inner = el('div', 'ee-cookie-inner');
    var title = el('p', 'ee-cookie-title', 'Tu privacidad, tu elección');
    var text = el('p', 'ee-cookie-text');
    text.appendChild(document.createTextNode(
      'Usamos almacenamiento técnico necesario para que la web funcione. ' +
      'Con tu permiso usaremos cookies de análisis (Google Analytics 4) y, ' +
      'si en el futuro hay publicidad, de publicidad. Nada de eso se activa ' +
      'sin tu consentimiento. Más detalle en la '));
    var link = el('a', null, 'política de privacidad');
    link.href = '/privacidad/';
    text.appendChild(link);
    text.appendChild(document.createTextNode('.'));
    inner.appendChild(title);
    inner.appendChild(text);

    var actions = el('div', 'ee-cookie-actions');
    var btnAccept = el('button', 'ee-cookie-btn ee-cookie-accept', 'Aceptar todo');
    btnAccept.id = 'ee-cookie-accept'; btnAccept.type = 'button';
    var btnReject = el('button', 'ee-cookie-btn ee-cookie-reject', 'Rechazar todo');
    btnReject.id = 'ee-cookie-reject'; btnReject.type = 'button';
    var btnConfig = el('button', 'ee-cookie-btn ee-cookie-config', 'Configurar');
    btnConfig.id = 'ee-cookie-config'; btnConfig.type = 'button';
    btnConfig.setAttribute('aria-expanded', 'false');
    actions.appendChild(btnAccept);
    actions.appendChild(btnReject);
    actions.appendChild(btnConfig);
    inner.appendChild(actions);

    var panel = el('div', 'ee-cookie-panel');
    panel.id = 'ee-cookie-panel';
    panel.style.display = 'none';

    function row(id, label, desc, disabled) {
      var wrap = el('label', 'ee-cookie-row');
      var cb = document.createElement('input');
      cb.type = 'checkbox'; cb.id = id;
      if (disabled) { cb.checked = true; cb.disabled = true; }
      var span = el('span', null);
      span.appendChild(el('strong', null, label));
      span.appendChild(document.createTextNode(' — ' + desc));
      wrap.appendChild(cb);
      wrap.appendChild(span);
      panel.appendChild(wrap);
      return cb;
    }
    row('ee-consent-necessary', 'Técnicas (siempre activas)',
        'necesarias para la web y para recordar esta elección.', true);
    var cbAnalytics = row('ee-consent-analytics', 'Analítica',
        'Google Analytics 4: visitas y lectura, IP anonimizada, sin señales publicitarias.');
    var cbAds = row('ee-consent-ads', 'Publicidad',
        'cookies publicitarias y personalización de anuncios si se activa publicidad (AdSense). Hoy no hay anuncios activos.');

    var panelActions = el('div', 'ee-cookie-actions');
    var btnSave = el('button', 'ee-cookie-btn ee-cookie-save', 'Guardar preferencias');
    btnSave.id = 'ee-cookie-save'; btnSave.type = 'button';
    panelActions.appendChild(btnSave);
    panel.appendChild(panelActions);
    inner.appendChild(panel);
    banner.appendChild(inner);

    function showConfig(show) {
      panel.style.display = show ? 'block' : 'none';
      btnConfig.setAttribute('aria-expanded', show ? 'true' : 'false');
      if (show) {
        cbAnalytics.checked = !!(prefs && prefs.analytics);
        cbAds.checked = !!(prefs && prefs.ads);
      }
    }
    btnAccept.onclick = function () { persist({ analytics: true, ads: true }); hide(); };
    btnReject.onclick = function () { persist({ analytics: false, ads: false }); hide(); };
    btnConfig.onclick = function () { showConfig(panel.style.display === 'none'); };
    btnSave.onclick = function () {
      persist({ analytics: cbAnalytics.checked, ads: cbAds.checked }); hide();
    };
    banner._showConfig = showConfig;
    document.body.appendChild(banner);
  }

  function show(openConfig) {
    if (!banner) build();
    banner.style.display = 'block';
    if (banner._showConfig) banner._showConfig(!!openConfig);
  }
  function hide() { if (banner) banner.style.display = 'none'; }

  window.eeConsent = {
    get: function () { return prefs; },
    set: function (p) { var r = persist(p || {}); hide(); return r; },
    open: function () { show(true); }
  };

  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('[data-ee-consent-open]');
    if (t) { e.preventDefault(); show(true); }
  });

  function init() { if (!prefs) show(false); }
  if (document.readyState === 'loading')
    document.addEventListener('DOMContentLoaded', init);
  else init();
})();
