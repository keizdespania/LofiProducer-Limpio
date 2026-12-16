/* El Encuadre — filtros + "mostrar más" del archivo de análisis.
   Un solo estado: filtro activo y cuántas tarjetas se ven.
   Antes el script inline de paginación y este filtro se pisaban
   (y las tarjetas pasaban a flex en fila: layout roto en móvil). */
(function () {
  var PAGE = 24;

  function initAnalisisFilters() {
    var filterBtns = Array.prototype.slice.call(
      document.querySelectorAll('.holo-filter-btn[data-filter]'));
    var cards = Array.prototype.slice.call(
      document.querySelectorAll('#archivo-grid .holo-card[data-category]'));
    var moreBtn = document.getElementById('archivo-mas');
    if (!filterBtns.length || !cards.length) return;
    if (filterBtns[0].dataset.filterBound === '1') return;
    filterBtns.forEach(function (b) { b.dataset.filterBound = '1'; });

    var filter = 'all';
    var limit = PAGE;

    function render() {
      var shown = 0;
      var matching = 0;
      cards.forEach(function (card) {
        var match = filter === 'all' ||
          card.getAttribute('data-category') === filter;
        if (match) matching += 1;
        var visible = match && shown < limit;
        if (visible) shown += 1;
        card.style.display = visible ? '' : 'none';
        card.style.opacity = '';
        card.style.transform = '';
      });
      filterBtns.forEach(function (b) {
        var active = b.getAttribute('data-filter') === filter;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
      if (moreBtn) {
        var quedan = matching - shown;
        moreBtn.style.display = quedan > 0 ? '' : 'none';
        moreBtn.textContent = quedan > 0
          ? 'Mostrar más análisis (' + quedan + ' restantes)'
          : 'Mostrar más análisis';
      }
    }

    filterBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        filter = btn.getAttribute('data-filter') || 'all';
        limit = PAGE;
        render();
      });
    });
    if (moreBtn && moreBtn.dataset.moreBound !== '1') {
      moreBtn.dataset.moreBound = '1';
      moreBtn.addEventListener('click', function () {
        limit += PAGE;
        render();
      });
    }
    render();
  }

  document.addEventListener('DOMContentLoaded', initAnalisisFilters);
  if (typeof document$ !== 'undefined' && document$ &&
      typeof document$.subscribe === 'function') {
    document$.subscribe(initAnalisisFilters);
  }
})();
