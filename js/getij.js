/*
 * Getij in de Baie de Somme — live, zonder externe API.
 *
 * Leest data/getij-<jaar>.json (hoog- en laagwatertijden, berekend met
 * scripts/build-getij.py uit REFMAR-metingen van de Shom, Licence Ouverte 2.0)
 * en de weersinvloed van Météo-France (branch data-getij, gevuld door
 * scripts/fetch-opzet.py), en vult:
 *   [data-getij-badge]  — het kleine getij-icoon in de header
 *   #getij-nu           — het live getijdenblok op /regio/eb-en-vloed/
 *   #tide-range         — zet de illustratie-schuif op het huidige moment
 *
 * <script src="…/js/getij.js" data-root="../../" defer></script>
 */
(function () {
  var me = document.currentScript;
  var ROOT = (me && me.getAttribute('data-root')) || '';
  var TZ = 'Europe/Paris';
  var OPZET_URL = 'https://raw.githubusercontent.com/ShanOomes/Fermette_Hirondelle/data-getij/opzet.json';
  var OPZET_MIN = 20; // cm: kleinere verschillen vallen weg in de onzekerheid
  var fmtTime = new Intl.DateTimeFormat('nl-NL', { timeZone: TZ, hour: '2-digit', minute: '2-digit' });
  var fmtDay = new Intl.DateTimeFormat('nl-NL', { timeZone: TZ, weekday: 'long', day: 'numeric', month: 'long' });
  var fmtKey = new Intl.DateTimeFormat('en-CA', { timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit' });

  function load(year) {
    return fetch(ROOT + 'data/getij-' + year + '.json')
      .then(function (r) { return r.ok ? r.json() : { ex: [] }; })
      .then(function (j) { return j.ex.map(function (e) { return { t: e[0] * 60000, hw: e[1] === 1, h: e[2] / 10 }; }); })
      .catch(function () { return []; });
  }

  // Verwachte opzet door wind en luchtdruk. Zonder (verse) verwachting: null, dan blijft alles zoals berekend.
  function loadOpzet(now) {
    return fetch(OPZET_URL)
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) { return j && j.v === 1 && now - j.t0 * 60000 < 36e5 * 30 ? j : null; })
      .catch(function () { return null; });
  }

  // Opzet in hele tientallen cm op tijdstip t, of 0 als die onbekend of te klein is
  function opzetAt(o, t) {
    if (!o) return 0;
    var u = (t - o.t0 * 60000) / 36e5, i = Math.floor(u);
    if (i < 0 || i + 1 >= o.cm.length) return 0;
    var cm = o.cm[i] + (o.cm[i + 1] - o.cm[i]) * (u - i);
    return Math.abs(cm) < OPZET_MIN ? 0 : Math.round(cm / 10) * 10;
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

  // ---------- live block on the tide page ----------
  function renderWeather(el, ex, o, now) {
    if (!el) return; // oudere pagina uit de cache
    var top = null;
    ex.forEach(function (e) {
      if (!e.hw || e.t < now) return;
      var cm = opzetAt(o, e.t);
      if (cm && (!top || Math.abs(cm) > Math.abs(top.cm))) top = { t: e.t, cm: cm };
    });
    el.hidden = !top;
    if (!top) return;
    var day = fmtKey.format(new Date(top.t));
    var when = day === fmtKey.format(new Date(now)) ? 'vandaag' : day === fmtKey.format(new Date(now + 36e5 * 24)) ? 'morgen' : fmtDay.format(new Date(top.t));
    el.querySelector('.gn-weer-kop').textContent = 'Het hoogwater van ' + when + ' om ' + fmtTime.format(new Date(top.t)) + ' komt door het weer ongeveer ' + Math.abs(top.cm) + ' cm ' + (top.cm > 0 ? 'hoger' : 'lager') + ' dan normaal.';
    el.querySelector('.gn-weer-tekst').textContent =
      top.cm < 0 ? 'Wind en luchtdruk houden het water tegen: de baai loopt minder ver vol.' :
      top.cm < 60 ? 'Wind en luchtdruk stuwen het water op: de baai loopt verder vol. Mooi om te zien vanaf de kade in Saint-Valery. Blijf van het slik en de kwelders.' :
      'Reken op harde wind en hoge golven. Blijf weg van de waterkant en volg de waarschuwingen van Météo-France.';
  }

  function renderLive(box, ex, now, o) {
    var s = state(ex, now); if (!s) return;
    var q = function (sel) { return box.querySelector(sel); };
    q('.gn-phase').textContent = s.phase + (s.phase.indexOf('tij') > 0 ? (s.rising ? ' ↑' : ' ↓') : '');
    q('.gn-next').textContent = (s.L.next.hw ? 'Hoogwater' : 'Laagwater') + ' om ' + fmtTime.format(new Date(s.L.next.t)) + ' (over ' + dur(s.L.next.t - now) + ')';
    q('.gn-tip').textContent = tip(s);
    renderWeather(q('.gn-weer'), ex, o, now);

    // curve: today 00:00–24:00 local time
    var key = fmtKey.format(new Date(now));
    var start = now - 36e5 * 24, t0 = null;
    for (var t = start; t < now + 36e5; t += 60000 * 5) { if (fmtKey.format(new Date(t)) === key) { t0 = t; break; } }
    if (t0 === null) t0 = now - 36e5 * 12;
    var t1 = t0 + 36e5 * 24, W = 600, H = 150, pad = 24;
    var pts = [], lo = 1e9, hi = -1e9, step = 10 * 60000;
    for (t = t0; t <= t1; t += step) { var L = levelAt(ex, t); if (L) { pts.push([t, L.h]); lo = Math.min(lo, L.h); hi = Math.max(hi, L.h); } }
    var X = function (t) { return ((t - t0) / (t1 - t0)) * W; };
    var Y = function (h) { return pad + (1 - (h - lo) / ((hi - lo) || 1)) * (H - pad * 2); };
    var d = pts.map(function (p, i) { return (i ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); }).join(' ');
    var svg = q('.gn-curve');
    var marks = ex.filter(function (e) { return e.t >= t0 && e.t <= t1; }).map(function (e) {
      var x = X(e.t), y = Y(e.h), lbl = (e.hw ? 'HW ' : 'LW ') + fmtTime.format(new Date(e.t));
      var ty = e.hw ? y - 8 : y + 18, anchor = x < 40 ? 'start' : x > W - 40 ? 'end' : 'middle';
      return '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="3" fill="#A87567"/><text x="' + x.toFixed(1) + '" y="' + ty.toFixed(1) + '" text-anchor="' + anchor + '" font-size="12" fill="#6B5F58">' + lbl + '</text>';
    }).join('');
    var nowL = levelAt(ex, now);
    var hours = [0, 6, 12, 18, 24].map(function (h) { var x = (h / 24) * W; return '<text x="' + x + '" y="' + (H + 14) + '" text-anchor="' + (h === 0 ? 'start' : h === 24 ? 'end' : 'middle') + '" font-size="11" fill="#9a8f88">' + (h < 10 ? '0' : '') + h + ':00</text>'; }).join('');
    svg.innerHTML =
      '<path d="' + d + ' L' + W + ' ' + H + ' L0 ' + H + ' Z" fill="#7FA7B5" opacity=".25"/>' +
      '<path d="' + d + '" fill="none" stroke="#5E8A9B" stroke-width="2.5"/>' + marks + hours +
      (nowL ? '<line x1="' + X(now).toFixed(1) + '" x2="' + X(now).toFixed(1) + '" y1="4" y2="' + H + '" stroke="#2B2420" stroke-dasharray="3 4"/><circle cx="' + X(now).toFixed(1) + '" cy="' + Y(nowL.h).toFixed(1) + '" r="6" fill="#2B2420" stroke="#fff" stroke-width="2"/><text x="' + X(now).toFixed(1) + '" y="14" text-anchor="middle" font-size="11" font-weight="600" fill="#2B2420">nu</text>' : '');

    // list today + tomorrow
    var list = q('.gn-list'); var html = '';
    [0, 1].forEach(function (k) {
      var a = t0 + k * 36e5 * 24, b = a + 36e5 * 24;
      var day = ex.filter(function (e) { return e.t >= a && e.t < b; });
      html += '<div class="gn-day"><p class="gn-dayname">' + (k ? 'Morgen' : 'Vandaag') + ' <span>' + fmtDay.format(new Date(a + 36e5 * 12)) + '</span></p><ul>' +
        day.map(function (e) { var cm = e.hw && e.t >= now ? opzetAt(o, e.t) : 0; return '<li class="' + (e.hw ? 'hw' : 'lw') + (e.t < now ? ' past' : '') + '"><span>' + (e.hw ? 'Hoogwater' : 'Laagwater') + (cm ? ' <em>' + (cm > 0 ? '+' : '−') + Math.abs(cm) + ' cm</em>' : '') + '</span><strong>' + fmtTime.format(new Date(e.t)) + '</strong></li>'; }).join('') + '</ul></div>';
    });
    list.innerHTML = html;
    box.hidden = false;

    // put the illustration slider on "now"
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
    var box = document.getElementById('getij-nu');
    Promise.all([load(y - 1), load(y), load(y + 1), box ? loadOpzet(now) : null]).then(function (r) {
      var ex = r[0].concat(r[1], r[2]).sort(function (a, b) { return a.t - b.t; });
      var s = state(ex, now);
      document.querySelectorAll('[data-getij-badge]').forEach(function (el) { renderBadge(el, s); });
      if (box) renderLive(box, ex, now, r[3]);
      setTimeout(run, 5 * 60000);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
