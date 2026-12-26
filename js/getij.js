/*
 * Getij in de Baie de Somme — live, zonder externe API.
 *
 * Leest data/getij-<jaar>.json (hoog- en laagwatertijden, berekend met
 * scripts/build-getij.py uit REFMAR-metingen van de Shom, Licence Ouverte 2.0)
 * en vult:
 *   [data-getij-badge]  — het kleine getij-icoon in de header
 *   event 'getij'       — de gegevens voor het live blok op /regio/eb-en-vloed/ (js/getij-nu.js)
 *   #tide-range         — zet de illustratie-schuif op het huidige moment
 *
 * <script src="…/js/getij.js" data-root="../../" defer></script>
 */
(function () {
  var me = document.currentScript;
  var ROOT = (me && me.getAttribute('data-root')) || '';
  var TZ = 'Europe/Paris';
  var fmtTime = new Intl.DateTimeFormat('nl-NL', { timeZone: TZ, hour: '2-digit', minute: '2-digit' });

  function load(year) {
    return fetch(ROOT + 'data/getij-' + year + '.json')
      .then(function (r) { return r.ok ? r.json() : { ex: [] }; })
      .then(function (j) { return j.ex.map(function (e) { return { t: e[0] * 60000, hw: e[1] === 1, h: e[2] / 10 }; }); })
      .catch(function () { return []; });
  }

  function around(ex, now) {
    for (var i = 0; i < ex.length - 1; i++) {
      if (ex[i].t <= now && now < ex[i + 1].t) return i;
    }
    return -1;
  }

  // Waterstand tussen twee getijden: cosinus-interpolatie (0 = laag, 1 = hoog)
  function levelAt(ex, t) {
    var i = around(ex, t); if (i < 0) return null;
    var a = ex[i], b = ex[i + 1];
    var f = (t - a.t) / (b.t - a.t);
    var h = a.h + (b.h - a.h) * (1 - Math.cos(Math.PI * f)) / 2;
    return { h: h, rising: !a.hw, prev: a, next: b, f: f };
  }

  function dur(ms) {
    var m = Math.max(0, Math.round(ms / 60000)), h = Math.floor(m / 60);
    m = m % 60;
    return (h ? h + ' u ' : '') + m + ' min';
  }

  function state(ex, now) {
    var L = levelAt(ex, now); if (!L) return null;
    var lo = 1e9, hi = -1e9;
    ex.forEach(function (e) { if (Math.abs(e.t - now) < 36e5 * 24) { lo = Math.min(lo, e.h); hi = Math.max(hi, e.h); } });
    var pct = Math.max(0, Math.min(1, (L.h - lo) / ((hi - lo) || 1)));
    var phase;
    if (L.prev.hw && now - L.prev.t < 45 * 60000) phase = 'Hoogwater';
    else if (!L.prev.hw && now - L.prev.t < 45 * 60000) phase = 'Laagwater';
    else if (L.next.hw && L.next.t - now < 45 * 60000) phase = 'Bijna hoogwater';
    else if (!L.next.hw && L.next.t - now < 45 * 60000) phase = 'Bijna laagwater';
    else phase = L.rising ? 'Opkomend tij' : 'Afgaand tij';
    return { L: L, pct: pct, phase: phase, rising: L.rising };
  }

  function tip(s) {
    var p = s.pct;
    if (p > 0.8) return 'De baai staat (bijna) vol. Mooi moment voor de vogelkijkhutten van het Parc du Marquenterre of een wandeling over de boulevard van Saint-Valery.';
    if (!s.rising && p > 0.35) return 'Het water trekt zich terug. Rijd naar Le Hourdel: de zeehonden komen zo op de zandbanken liggen.';
    if (p <= 0.35 && !s.rising) return 'Bijna laagwater: de zeehonden liggen op de zandbanken en de baai valt droog. Tijd voor Le Hourdel of een strandwandeling.';
    if (p <= 0.35) return 'Laagwater, het water komt weer op. Zeehonden kijken kan nog even; ga op tijd van het slik af.';
    return 'Het water komt op, sneller dan je denkt. Blijf van het slik en de zandbanken af en geniet vanaf de kade of de dijk.';
  }

  // ---------- header badge ----------
  function renderBadge(el, s) {
    if (!s) { el.hidden = true; return; }
    var next = s.L.next;
    var label = s.phase + ' · ' + (next.hw ? 'HW ' : 'LW ') + fmtTime.format(new Date(next.t));
    var water = el.querySelector('.gb-water');
    if (water) water.setAttribute('transform', 'translate(0 ' + (16 - 12 * s.pct).toFixed(1) + ')');
    var arrow = el.querySelector('.gb-arrow');
    if (arrow) arrow.textContent = s.rising ? '↑' : '↓';
    var txt = el.querySelector('.gb-text');
    if (txt) txt.textContent = label;
    el.setAttribute('title', 'Getij Baie de Somme nu: ' + label + ' (indicatief)');
    el.setAttribute('aria-label', 'Getij Baie de Somme: ' + label);
    el.hidden = false;
  }

  function publish(ex, now) {
    var s = state(ex, now); if (!s) return;
    window.__getij = {
      ex: ex, now: now, tip: tip(s),
      phase: s.phase + (s.phase.indexOf('tij') > 0 ? (s.rising ? ' ↑' : ' ↓') : ''),
      next: (s.L.next.hw ? 'Hoogwater' : 'Laagwater') + ' om ' + fmtTime.format(new Date(s.L.next.t)) + ', over ' + dur(s.L.next.t - now)
    };
    document.dispatchEvent(new CustomEvent('getij', { detail: window.__getij }));

    // zet de illustratie-schuif op "nu"
    var range = document.getElementById('tide-range');
    if (range && !window.__getijSlider) {
      window.__getijSlider = true;
      var lastHW = null; for (var i = ex.length - 1; i >= 0; i--) { if (ex[i].hw && ex[i].t <= now) { lastHW = ex[i]; break; } }
      if (lastHW) { range.value = Math.min(12.4, (now - lastHW.t) / 36e5).toFixed(2); range.dispatchEvent(new Event('input')); }
    }
  }

  function run() {
    var now = Date.now();
    var y = new Date(now).getUTCFullYear();
    Promise.all([load(y - 1), load(y), load(y + 1)]).then(function (r) {
      var ex = r[0].concat(r[1], r[2]).sort(function (a, b) { return a.t - b.t; })
        .filter(function (e, i, all) { return !i || e.t - all[i - 1].t > 36e5; }); // de jaarbestanden overlappen rond Nieuwjaar
      var s = state(ex, now);
      document.querySelectorAll('[data-getij-badge]').forEach(function (el) { renderBadge(el, s); });
      publish(ex, now);
      setTimeout(run, 5 * 60000);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
