// Het live blok op /regio/eb-en-vloed/ (#getij-nu): het tij van nu, een tekening van de kade en vijf
// dagen vooruit, met wat wind en luchtdruk met het hoogwater doen.
// Het getij komt van js/getij.js (event 'getij'); het weer uit opzet.json op de branch data-getij,
// gevuld door scripts/fetch-opzet.py. Zonder verse verwachting blijft het gewone getij over.
(function () {
  const box = document.getElementById('getij-nu');
  if (!box) return;
  const WEATHER_URL = 'https://raw.githubusercontent.com/ShanOomes/Fermette_Hirondelle/data-getij/opzet.json';
  const MIN_CM = 20; // kleinere verschillen noemen we 'normaal': ze vallen weg in de onzekerheid
  const MAX_AGE = 30; // uur
  const DAYS = 5;
  const MIN = 6e4, HOUR = 36e5, DAY = 864e5, TZ = 'Europe/Paris';
  const $ = s => box.querySelector(s);
  const fmt = (t, o) => new Intl.DateTimeFormat('nl-NL', { timeZone: TZ, ...o }).format(t);
  const time = t => fmt(t, { hour: '2-digit', minute: '2-digit' });
  const cap = s => s[0].toUpperCase() + s.slice(1);
  const round = (n, to) => Math.round(n / to) * to || 0; // || 0: geen -0

  // Geen centimeters voor bezoekers: die zijn lastig te duiden en schijnnauwkeurig. Zelfde niveaus als in js/kalender.js.
  const level = cm => (Math.abs(cm) < MIN_CM ? 'normaal' : (Math.abs(cm) < 40 ? 'iets ' : Math.abs(cm) < 60 ? '' : 'veel ') + (cm > 0 ? 'hoger' : 'lager'));
  const arrows = n => (Math.abs(n) <= 5 ? '–' : (n > 0 ? '↑' : '↓').repeat(Math.abs(n) < 40 ? 1 : Math.abs(n) < 80 ? 2 : 3));

  const BFT = [1, 6, 12, 20, 29, 39, 50, 62, 75, 89, 103, 118]; // ondergrens in km/u van kracht 1 t/m 12
  const WIND = ['windstil', 'zwakke wind', 'zwakke wind', 'matige wind', 'matige wind', 'vrij krachtige wind', 'krachtige wind',
    'harde wind', 'stormachtige wind', 'storm', 'zware storm', 'zeer zware storm', 'orkaan'];
  const FROM = ['noorden', 'noordoosten', 'oosten', 'zuidoosten', 'zuiden', 'zuidwesten', 'westen', 'noordwesten'];

  let tide = null, weather = null, selected = 0;

  function loadWeather(now) {
    return fetch(WEATHER_URL).then(r => (r.ok ? r.json() : null))
      .then(j => (j && j.weer && now - Date.parse(j.run) < MAX_AGE * HOUR ? j : null))
      .catch(() => null);
  }

  // Verwachte opzet in cm op tijdstip t, of null als die niet bekend is
  function surgeAt(t) {
    if (!weather) return null;
    const u = (t - weather.t0 * MIN) / HOUR, i = Math.floor(u), cm = weather.cm;
    return i < 0 || i + 1 >= cm.length ? null : cm[i] + (cm[i + 1] - cm[i]) * (u - i);
  }

  // Middernacht in Frankrijk, k dagen na vandaag
  function midnight(k) {
    const [y, m, d] = new Intl.DateTimeFormat('en-CA', { timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit' }).format(tide.now).split('-');
    const utc = Date.UTC(+y, m - 1, +d + k);
    return [utc - 2 * HOUR, utc - HOUR].find(t => time(t).slice(0, 2) === '00');
  }

  function levelAt(t) {
    const ex = tide.ex, i = ex.findIndex((e, n) => ex[n + 1] && e.t <= t && ex[n + 1].t > t);
    const a = ex[i], b = ex[i + 1];
    return a.h + (b.h - a.h) * (1 - Math.cos(Math.PI * (t - a.t) / (b.t - a.t))) / 2;
  }

  // Alles wat we van één dag laten zien; het hoogwater waar het weer het meeste mee doet staat centraal.
  function getDay(k) {
    const start = midnight(k), end = midnight(k + 1), now = tide.now;
    const extremes = tide.ex.filter(e => e.t >= start && e.t < end);
    let highs = extremes.filter(e => e.hw).map(e => {
      const s = surgeAt(e.t), exact = s === null ? null : round(s, 10);
      return { t: e.t, exact, cm: Math.abs(exact) >= MIN_CM ? exact : 0 };
    });
    if (!k) { const next = highs.filter(e => e.t > now); highs = next.length ? next.slice(0, 1) : highs.slice(-1); }
    const daytime = e => (+fmt(e.t, { hour: 'numeric' }).slice(0, 2) >= 8 ? 1 : 0);
    const top = highs.sort((x, y) => Math.abs(y.cm) - Math.abs(x.cm) || daytime(y) - daytime(x))[0];
    const day = { k, start, end, extremes, top, name: k ? fmt(start + DAY / 2, { weekday: 'long' }) : 'vandaag', wx: null };

    // De hardste wind overdag; vandaag alleen wat nog komt
    let from = start + 8 * HOUR, to = start + 20 * HOUR;
    if (!k) { from = Math.max(from, now - HOUR); to = Math.max(to, now + HOUR); }
    const hours = weather ? weather.weer.filter(h => h[0] * MIN >= from && h[0] * MIN <= to) : [];
    if (top.exact !== null && hours.length >= (k ? 8 : 1)) {
      const [, kmh, dir] = hours.reduce((x, y) => (y[1] > x[1] ? y : x));
      const hpa = weather.weer.reduce((x, y) => (Math.abs(y[0] * MIN - top.t) < Math.abs(x[0] * MIN - top.t) ? y : x))[3];
      // Vuistregel: 1 hPa onder de gemiddelde 1013 is ongeveer 1 cm hoger water. De rest is de wind.
      day.wx = { bft: BFT.filter(b => kmh >= b).length, dir, pressure: round(1013 - hpa, 5) };
    } else top.cm = 0;
    return day;
  }

  // ---------- tekening: één keer opgebouwd, daarna alleen verschoven ----------
  const wave = (y, fill) => `<path class="gn-golf" d="M-60 ${y}${'q14.5 -9 29 0t29 0'.repeat(8)}V330H-60Z" fill="${fill}"/>`;
  function drawScene() {
    $('.gn-scene').innerHTML = `<defs><clipPath id="gn-zee"><rect width="246" height="214"/></clipPath></defs>
<rect width="360" height="214" fill="#F3EEE6"/>
<g class="gn-wind" stroke="#A2958B" stroke-width="2" fill="none" stroke-linecap="round" style="transform-origin:212px 0"><path d="M160 39h82"/><path d="M176 28h44a8 8 0 1 0-8-8"/><path d="M184 50h40a7 7 0 1 1-7 7"/><path d="M256 28h32"/><path d="M252 50h28"/></g>
<g clip-path="url(#gn-zee)"><g class="gn-water">${wave(128, '#9DBECA')}<g transform="translate(108 0)"><g class="gn-boot" style="transform-origin:62px 124px"><path d="M66 122V74" stroke="#2B2420" stroke-width="2.4"/><path d="M69 78 96 114H69Z" fill="#fff"/><path d="M63 84 43 114h20Z" fill="#E6CFC8"/><path d="M28 118h74l-11 17H40Z" fill="#6E4A40"/></g></g>${wave(136, '#7BA3B2')}</g>
<path class="gn-norm" d="M0 128H246" stroke="#2B2420" stroke-width="1.6" stroke-dasharray="5 5"/></g>
<path d="M246 78H360V214H246Z" fill="#CFC2B4"/><path d="M240 70H360V81H240Z" fill="#B3A291"/><path d="M268 110H360M268 142H360M268 174H360M302 82v28M336 110v32M302 142v32M336 174v40" stroke="#B9A998" stroke-width="1.5"/>
<rect x="228" y="52" width="19" height="162" fill="#fff" stroke="#2B2420" stroke-width="1.4"/>${Array.from({ length: 11 }, (_, i) => `<rect x="229" y="${55 + i * 14.5}" width="${i % 2 ? 9 : 17}" height="7" fill="${i % 2 ? '#2B2420' : '#B5432F'}"/>`).join('')}
<path d="M322 70V18" stroke="#2B2420" stroke-width="2.4"/><g class="gn-vlag" style="transform-origin:322px 20px"><path d="M322 19h9v17h-9Z" fill="#1F4E8C"/><path d="M331 19h9v17h-9Z" fill="#fff"/><path d="M340 19h9v17h-9Z" fill="#B5432F"/></g>
<text class="gn-s-dag" x="18" y="34" font-size="27" fill="#2B2420"></text><text class="gn-s-hw" x="18" y="52" font-size="13" fill="#6B5F58"></text>
<g class="gn-maat"><rect x="16" y="146" width="106" height="27" rx="13.5" fill="#fff"/><text x="69" y="164.5" text-anchor="middle" font-size="14.5" font-weight="600" fill="#1F78A8"></text></g><text class="gn-s-norm" x="14" y="200" font-size="12" font-weight="500" fill="#fff"></text>`;
  }

  function renderScene(d) {
    const { cm } = d.top, wx = d.wx || { bft: 0, dir: 270 }, west = wx.dir > 180;
    const move = (s, v) => { $(s).style.transform = v; };
    move('.gn-water', `translateY(${-Math.max(-40, Math.min(38, cm * 0.5))}px)`); // blijft onder de rand van de kade
    ['.gn-norm', '.gn-maat', '.gn-s-norm'].forEach(s => { $(s).style.opacity = cm ? 1 : 0; });
    if (cm) $('.gn-maat text').textContent = `${cm > 0 ? '↑' : '↓'} ${level(cm)}`;
    $('.gn-s-norm').textContent = '- - -  normaal hoogwater';
    const lines = wx.bft < 2 ? 0 : wx.bft < 4 ? 1 : wx.bft < 5 ? 2 : wx.bft < 6 ? 3 : 5;
    [...$('.gn-wind').children].forEach((p, i) => { p.style.opacity = i < lines ? 1 : 0; });
    move('.gn-wind', `scaleX(${west ? 1 : -1})`);
    move('.gn-boot', `rotate(${(west ? 1 : -1) * Math.min(14, wx.bft * 1.7)}deg)`);
    const calm = Math.max(0, 1 - wx.bft / 5); // bij weinig wind hangt de vlag langs de mast
    move('.gn-vlag', `scaleX(${(west ? 1 : -1) * (1 - calm * 0.55)}) skewY(${calm * 48}deg)`);
    $('.gn-s-dag').textContent = cap(d.name);
    $('.gn-s-hw').textContent = `Hoogwater ${time(d.top.t)}`;
    $('.gn-scene').setAttribute('aria-label', `${cap(d.name)}: hoogwater om ${time(d.top.t)}` + (cm ? `, ${level(cm)} dan normaal` : ''));
  }

  function renderDays(days) {
    const row = $('.gn-days'), focused = row.contains(document.activeElement);
    row.style.gridTemplateColumns = `repeat(${days.length}, minmax(0, 1fr))`;
    row.innerHTML = days.map(d => {
      const { cm } = d.top;
      return `<button type="button" data-k="${d.k}" aria-pressed="${d.k === selected}"><b>${d.k ? fmt(d.start + DAY / 2, { weekday: 'short', day: 'numeric' }) : 'Vandaag'}</b>` + (d.wx
        ? `<span><svg width="11" height="11" viewBox="0 0 12 12" aria-hidden="true" style="transform:rotate(${d.wx.dir + 180}deg)"><path d="M6 11V1M2 5l4-4 4 4" fill="none" stroke="currentColor" stroke-width="1.7"/></svg>${d.wx.bft} Bft</span><i${cm ? ' class="is-anders"' : ''}>${level(cm)}</i>`
        : `<span>${time(d.top.t)}</span>`) + '</button>';
    }).join('');
    if (focused) row.querySelector('[aria-pressed="true"]').focus({ preventScroll: true });
  }

  function renderText(d) {
    const { cm, exact } = d.top, wx = d.wx;
    $('.gn-som').hidden = $('.gn-hoe').hidden = !wx;
    if (!wx) { $('.gn-uitleg').textContent = d.k ? 'Voor deze dag is er nu geen weersverwachting. Dit is het gewone getij.' : tide.tip; return; }
    const danger = wx.bft >= 7 || cm >= 60;
    const strong = document.createElement('strong');
    strong.textContent = cap(WIND[wx.bft]) + (wx.bft ? ` uit het ${FROM[Math.round(wx.dir / 45) % 8]}, windkracht ${wx.bft}.` : '.');
    $('.gn-uitleg').replaceChildren(strong,
      (cm > 0 ? ` De zee komt ${level(cm)} dan normaal.` : cm < 0 ? ` Het water komt ${level(cm)} dan normaal.` : '') + ' ' +
      (danger ? 'Blijf weg van de waterkant en volg de waarschuwingen.'
        : !d.k ? tide.tip
        : cm > 0 ? 'Mooi om te zien vanaf de kade in Saint-Valery.'
        : wx.bft >= 6 ? 'Trek iets winddichts aan als je naar het strand gaat.'
        : wx.bft >= 5 ? 'Fietsen gaat landinwaarts fijner dan langs de kust.'
        : wx.bft >= 3 ? 'Prima wind om te vliegeren.'
        : 'Rustig weer voor een wandeling of fietstocht.'));

    const wind = exact - wx.pressure;
    $('.gn-som').innerHTML = `<div><b>${arrows(wind)}</b>wind</div>+<div><b>${arrows(wx.pressure)}</b>luchtdruk</div>=<div><b>${level(cm)}</b>hoogwater</div>`;
    const push = wind > 5 ? 'De wind stuwt het water op' : wind < -5 ? 'De wind houdt het water tegen' : '';
    const press = wx.pressure > 5 ? 'de lage luchtdruk laat de zee stijgen' : wx.pressure < -5 ? 'de hoge luchtdruk drukt de zee omlaag' : '';
    $('.gn-hoe').textContent = (push && press ? `${push}, ${Math.sign(wind) === Math.sign(wx.pressure) ? 'en' : 'maar'} ${press}` : push || cap(press || 'wind en luchtdruk doen nu weinig met het water')) + '.';
  }

  function renderCurve(d) {
    const H = 118, span = d.end - d.start, points = [];
    for (let t = d.start; t <= d.end; t += 15 * MIN) points.push([t, levelAt(t)]);
    const X = t => (t - d.start) / span * 360, Y = h => 82 - (h - 1) / 8.8 * 58;
    const path = points.map((p, i) => `${i ? 'L' : 'M'}${X(p[0]).toFixed(1)} ${Y(p[1]).toFixed(1)}`).join('');
    const now = d.k ? '' : `<path d="M${X(tide.now)} 20V${H - 4}" stroke="#2B2420" stroke-dasharray="3 4"/><circle cx="${X(tide.now)}" cy="${Y(levelAt(tide.now))}" r="5" fill="#2B2420" stroke="#fff" stroke-width="2"/><text x="${Math.max(9, Math.min(351, X(tide.now)))}" y="10" text-anchor="middle" font-size="12.5" fill="#2B2420">nu</text>`;
    $('.gn-curve').innerHTML = `<path d="${path}L360 ${H - 4}L0 ${H - 4}Z" fill="#7FA7B5" opacity=".22"/><path d="${path}" fill="none" stroke="#5E8A9B" stroke-width="2"/>` +
      d.extremes.map(e => `<circle cx="${X(e.t)}" cy="${Y(e.h)}" r="3" fill="#A87567"/><text x="${Math.max(18, Math.min(342, X(e.t)))}" y="${Y(e.h) + (e.hw ? -9 : 20)}" text-anchor="middle" font-size="13.5" font-weight="600" fill="#2B2420">${time(e.t)}</text>`).join('') + now;
    $('.gn-tijden').textContent = d.extremes.map(e => `${e.hw ? 'Hoogwater' : 'Laagwater'} ${time(e.t)}`).join(', ');
  }

  function render() {
    // Alleen dagen waarvan de verwachting bekend is; zonder verwachting alle dagen met het gewone getij
    let days = Array.from({ length: DAYS }, (_, k) => getDay(k));
    if (weather) days = days.filter(d => !d.k || d.wx);
    if (!days.some(d => d.k === selected)) selected = 0;
    const d = days.find(x => x.k === selected);
    $('.gn-phase').textContent = tide.phase;
    $('.gn-next').textContent = tide.next;
    renderDays(days);
    renderScene(d);
    renderText(d);
    renderCurve(d);
    $('.gn-weer-bron').hidden = !weather;
    if (weather) $('.gn-weer-tijd').textContent = fmt(Date.parse(weather.run), { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
    box.hidden = false;
  }

  $('.gn-days').addEventListener('click', e => {
    const b = e.target.closest('button[data-k]');
    if (!b) return;
    selected = +b.dataset.k;
    render();
    document.dispatchEvent(new CustomEvent('getij-dag', { detail: { t: midnight(selected) + DAY / 2, vandaag: !selected } })); // js/getij-kaart.js gaat mee
  });

  drawScene();
  function update(detail) {
    tide = detail;
    loadWeather(tide.now).then(w => { weather = w; render(); });
  }
  document.addEventListener('getij', e => update(e.detail)); // elke vijf minuten, zie js/getij.js
  if (window.__getij) update(window.__getij);
})();
