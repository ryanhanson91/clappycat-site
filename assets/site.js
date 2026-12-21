(function () {
  var rm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  // A small burst where the main button is pressed, echoing the clap.
  if (!rm) document.addEventListener('pointerdown', function (e) {
    var b = e.target.closest && e.target.closest('.btn, .field button');
    if (!b) return;
    var r = b.getBoundingClientRect(), s = document.createElement('span');
    s.className = 'burst'; s.style.left = (e.clientX - r.left) + 'px'; s.style.top = (e.clientY - r.top) + 'px';
    b.appendChild(s); setTimeout(function () { s.remove(); }, 650);
  }, { passive: true });
  // Light parallax on a few elements.
  var par = rm ? [] : [].slice.call(document.querySelectorAll('[data-par]'));
  if (par.length) {
    var tick = false;
    var run = function () {
      tick = false;
      par.forEach(function (el) {
        var r = el.getBoundingClientRect(), f = parseFloat(el.getAttribute('data-par')) || 0.05;
        if (r.bottom < -200 || r.top > innerHeight + 200) return;
        var y = (r.top + r.height / 2 - innerHeight / 2) * -f;
        el.style.transform = 'translate3d(0,' + Math.max(-40, Math.min(40, y)).toFixed(1) + 'px,0)';
      });
    };
    addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(run); } }, { passive: true });
    run();
  }
  // Sticky bar (phones): hidden while the hero button or the closing call is on screen.
  var bar = document.querySelector('.sticky-cta');
  if (bar && 'IntersectionObserver' in window) {
    var seen = {}, targets = [document.querySelector('.hero .ctas'), document.querySelector('.page-hero .ctas'), document.getElementById('notify'), document.querySelector('.cta-cards'), document.querySelector('.band')].filter(Boolean);
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { seen[targets.indexOf(en.target)] = en.isIntersecting; });
      var any = Object.keys(seen).some(function (k) { return seen[k]; });
      bar.classList.toggle('off', any);
    });
    targets.forEach(function (t) { io.observe(t); });
  }
  // Cat-Dex filters: name/power search plus standard and holiday groups.
  var filters = document.querySelector('[data-cat-filters]');
  if (filters) {
    var q = document.getElementById('cat-q');
    var buttons = [].slice.call(filters.querySelectorAll('[data-filter]'));
    var cards = [].slice.call(document.querySelectorAll('[data-cat]'));
    var count = document.querySelector('[data-cat-count]');
    var kind = 'all';
    var apply = function () {
      var needle = (q && q.value || '').trim().toLowerCase();
      var shown = 0;
      cards.forEach(function (card) {
        var okKind = kind === 'all' || card.getAttribute('data-kind') === kind;
        var hay = (card.getAttribute('data-q') || '') + ' ' + (card.textContent || '');
        var okText = !needle || hay.toLowerCase().indexOf(needle) !== -1;
        var on = okKind && okText;
        card.hidden = !on;
        if (on) shown += 1;
      });
      ['standard', 'holiday'].forEach(function (group) {
        var nodes = [].slice.call(document.querySelectorAll('[data-cat-group="' + group + '"]'));
        var any = cards.some(function (card) { return card.getAttribute('data-kind') === group && !card.hidden; });
        nodes.forEach(function (el) { el.hidden = !any; });
      });
      if (count) count.textContent = shown === 1 ? 'Showing 1 cat' : 'Showing ' + shown + ' cats';
    };
    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        kind = btn.getAttribute('data-filter') || 'all';
        buttons.forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
        apply();
      });
    });
    if (q) q.addEventListener('input', apply);
  }
  // Sponsor strip: one card at a time when motion is welcome. With no script,
  // or with reduced motion, every card stays visible.
  var promo = document.querySelector('[data-promo]');
  if (promo && !rm) {
    var cards = [].slice.call(promo.querySelectorAll('[data-promo-card]'));
    if (cards.length > 1) {
      var index = 0;
      var show = function (n) {
        cards.forEach(function (card, i) {
          var on = i === n;
          card.hidden = !on;
          card.classList.toggle('is-on', on);
        });
      };
      promo.classList.add('is-rotating');
      show(0);
      setInterval(function () {
        if (promo.matches(':hover') || promo.contains(document.activeElement)) return;
        index = (index + 1) % cards.length;
        show(index);
      }, 8000);
    }
  }
  // Copy a sponsor address. The mailto link stays usable if this fails.
  document.addEventListener('click', function (e) {
    var button = e.target.closest && e.target.closest('[data-copy]');
    if (!button) return;
    var text = button.getAttribute('data-copy') || '';
    if (!text) return;
    var label = button.getAttribute('data-label') || button.textContent;
    button.setAttribute('data-label', label);
    var done = function () {
      button.textContent = 'Copied';
      setTimeout(function () { button.textContent = label; }, 1600);
    };
    var fallback = function () {
      var area = document.createElement('textarea');
      area.value = text;
      area.setAttribute('readonly', '');
      area.style.position = 'fixed';
      area.style.left = '-9999px';
      document.body.appendChild(area);
      area.select();
      try { if (document.execCommand('copy')) done(); } catch (err) {}
      area.remove();
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, fallback);
    } else {
      fallback();
    }
  });
})();
