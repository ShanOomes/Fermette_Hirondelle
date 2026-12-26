// Interactieve kalender op /regio/kalender/: Franse feestdagen, schoolvakanties, evenementen,
// brocantes en het tij. Eén dag aantikken = die dag; een tweede, latere dag = je hele verblijf.
// Feestdagen worden berekend. Vakanties en evenementen staan in data/kalender.json.
(function () {
  const box = document.getElementById('kalender');
  if (!box) return;
  const ROOT = document.currentScript.dataset.root || '';
  const HIGH_TIDE = 92; // dm in data/getij-*.json: vanaf hier noemen we het hoogwater extra hoog
  const WEATHER_URL = 'https://raw.githubusercontent.com/ShanOomes/Fermette_Hirondelle/data-getij/opzet.json'; // zie js/getij-nu.js
  const DAY = 864e5;
  const $ = s => box.querySelector(s);

  // Datums zijn overal 'JJJJ-MM-DD'; rekenen gaat in UTC zodat zomertijd niet meetelt.
  const toDate = iso => new Date(iso + 'T12:00:00Z');
  const toIso = d => d.toISOString().slice(0, 10);
  const add = (iso, n) => toIso(new Date(toDate(iso).getTime() + n * DAY));
  const weekday = iso => toDate(iso).getUTCDay(); // 0 = zondag
  const fmt = (iso, o) => new Intl.DateTimeFormat('nl-NL', { timeZone: 'UTC', ...o }).format(toDate(iso));
  const long = iso => fmt(iso, { weekday: 'long', day: 'numeric', month: 'long' });
  const short = iso => fmt(iso, { weekday: 'short', day: 'numeric', month: 'short' });
  const paris = o => new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Paris', ...o });
  const parisDay = paris({ year: 'numeric', month: '2-digit', day: '2-digit' });
  const parisTime = new Intl.DateTimeFormat('nl-NL', { timeZone: 'Europe/Paris', hour: '2-digit', minute: '2-digit' });
  const today = parisDay.format(new Date());

  function easter(y) { // Gauss/Meeus
    const a = y % 19, b = Math.floor(y / 100), c = y % 100, d = Math.floor(b / 4), e = b % 4;
    const f = Math.floor((b + 8) / 25), g = Math.floor((b - f + 1) / 3), h = (19 * a + b - d - g + 15) % 30;
    const i = Math.floor(c / 4), k = c % 4, l = (32 + 2 * e + 2 * i - h - k) % 7, m = Math.floor((a + 11 * h + 22 * l) / 451);
    const n = h + l - 7 * m + 114;
    return `${y}-${String(Math.floor(n / 31)).padStart(2, '0')}-${String(n % 31 + 1).padStart(2, '0')}`;
  }

  const SHOPS = 'Veel winkels zijn dicht. Supermarkten zijn soms alleen ’s ochtends open: kijk de dag ervoor op de deur of online.';
  function holidays(y) {
    const e = easter(y);
    return [
      [`${y}-01-01`, 'Nieuwjaarsdag', 'Bijna alles is dicht. Doe je boodschappen op 31 december.'],
      [e, 'Eerste paasdag', 'In Frankrijk een gewone zondag: supermarkten zijn hooguit ’s ochtends open.'],
      [add(e, 1), 'Tweede paasdag (Lundi de Pâques)', SHOPS],
      [`${y}-05-01`, 'Dag van de Arbeid (Fête du Travail)', 'De strengste sluitingsdag van het jaar: ook supermarkten zijn bijna allemaal dicht. Doe je boodschappen op 30 april. Op straat verkopen mensen lelietjes-van-dalen.'],
      [`${y}-05-08`, 'Bevrijdingsdag (Victoire 1945)', SHOPS],
      [add(e, 39), 'Hemelvaartsdag (Ascension)', SHOPS + ' Veel Fransen nemen de vrijdag vrij: reken op drukte aan de kust.'],
      [add(e, 50), 'Tweede pinksterdag (Lundi de Pentecôte)', 'Een deel van de Fransen werkt, een deel is vrij. Winkels hebben vaak aangepaste tijden.'],
      [`${y}-07-14`, 'Nationale feestdag (14 juillet)', 'Vuurwerk en bals in veel plaatsen, vaak al op de avond van de 13e. ' + SHOPS],
      [`${y}-08-15`, 'Maria-Hemelvaart (Assomption)', SHOPS + ' Het is hoogseizoen: reserveer een restaurant.'],
      [`${y}-11-01`, 'Allerheiligen (Toussaint)', SHOPS],
      [`${y}-11-11`, 'Wapenstilstand 1918 (Armistice)', SHOPS + ' In veel dorpen is er een herdenking bij het oorlogsmonument.'],
      [`${y}-12-25`, 'Eerste kerstdag', 'Bijna alles is dicht. Op 24 december sluiten winkels eerder.'],
      [`${y}-12-26`, 'Tweede kerstdag', 'In Frankrijk geen feestdag: winkels zijn open, tenzij het zondag is.', true],
    ].map(([datum, naam, tekst, gewoon]) => ({ datum, naam, tekst, gewoon }));
  }

  // Geen vrije dagen, wel dagen waar je als gast iets van merkt (dus geen Moederdag en dergelijke).
  function specialDays(y) {
    const onOrAfter = (iso, wd) => add(iso, (wd - weekday(iso) + 7) % 7);
    const heritage = onOrAfter(`${y}-09-15`, 6);                 // derde weekend van september
    return [
      [`${y}-01-06`, 'Driekoningen (Épiphanie)', 'De hele maand januari ligt er bij de bakker galette des rois: amandeltaart met een verstopt poppetje. Wie het vindt, is koning.'],
      [`${y}-06-21`, 'Fête de la Musique', 'Op de langste avond is er in heel Frankrijk gratis livemuziek op straat en in cafés.'],
      [`${y}-07-13`, 'Vooravond van 14 juillet', 'In veel plaatsen zijn het bal en het vuurwerk al vanavond. Vraag het na bij het toeristenbureau.'],
      [heritage, 'Open Monumentendagen (Journées du Patrimoine)', 'Kastelen, kerken en gebouwen die anders dicht zijn, gaan open. Vaak gratis.', add(heritage, 1)],
      [`${y}-12-24`, 'Kerstavond (Réveillon de Noël)', 'De Fransen vieren kerst vooral vanavond, met een lang diner. Winkels en veel restaurants sluiten eerder.'],
      [`${y}-12-31`, 'Oudejaarsavond (Saint-Sylvestre)', 'Ook vanavond draait het om een lang diner: reserveer ruim op tijd. Winkels sluiten eerder en op 1 januari is bijna alles dicht, dus haal vandaag je boodschappen in huis.'],
    ].map(([van, naam, tekst, tot]) => ({ van, tot: tot || van, naam, tekst }));
  }

  const state = { month: today.slice(0, 7), from: null, to: null };
  let data = { schoolvakanties: [], evenementen: [] }, fairs = [], tides = [], weather = null;
  const years = new Set();

  const get = path => fetch(ROOT + path, { cache: 'no-cache' }).then(r => (r.ok ? r.json() : null)).catch(() => null);
  function loadTides(y) {
    if (years.has(y)) return Promise.resolve();
    years.add(y);
    return get(`data/getij-${y}.json`).then(j => {
      if (!j) return;
      // De jaarbestanden overlappen rond Nieuwjaar: neem alleen de dagen van dit jaar.
      tides = tides.concat(j.ex.map(([min, hw, h]) => {
        const t = new Date(min * 6e4);
        return { t: +t, day: parisDay.format(t), time: parisTime.format(t), hw: hw === 1, h };
      }).filter(t => +t.day.slice(0, 4) === y));
    });
  }

  // Hoeveel cm wind en luchtdruk het water op tijdstip t verhogen; 0 als dat niet bekend is.
  function surgeAt(t) {
    if (!weather || Date.now() - Date.parse(weather.run) > 30 * 36e5) return 0;
    const u = (t - weather.t0 * 6e4) / 36e5, i = Math.floor(u), cm = weather.cm;
    return i < 0 || i + 1 >= cm.length ? 0 : cm[i] + (cm[i + 1] - cm[i]) * (u - i);
  }

  const overlaps = (x, a, b) => x.van <= b && x.tot >= a;
  function collect(a, b) {
    const list = [];
    for (let y = +a.slice(0, 4); y <= +b.slice(0, 4); y++) {
      holidays(y).filter(h => h.datum >= a && h.datum <= b)
        .forEach(h => list.push({ type: h.gewoon ? 'tip' : 'feest', van: h.datum, tot: h.datum, titel: h.naam, tekst: h.tekst }));
    }
    for (let y = +a.slice(0, 4); y <= +b.slice(0, 4); y++) {
      specialDays(y).filter(s => overlaps(s, a, b))
        .forEach(s => list.push({ type: 'dag', van: s.van, tot: s.tot, titel: s.naam, tekst: s.tekst }));
    }
    data.evenementen.filter(e => overlaps(e, a, b)).forEach(e => list.push({
      type: 'event', van: e.van, tot: e.tot, titel: e.plaats && !e.naam.includes(e.plaats) ? `${e.naam}, ${e.plaats}` : e.naam, url: e.url,
      tekst: e.tekst + (e.voorlopig ? ' Deze datum is nog niet bevestigd.' : ''),
    }));
    fairs.filter(f => f.datum >= a && f.datum <= b).forEach(f => list.push({
      type: 'brocante', van: f.datum, tot: f.datum, titel: f.naam.includes(f.plaats) ? f.naam : `${f.naam} in ${f.plaats}`, url: f.url,
      tekst: [`Ca. ${f.km} km`, f.tijd, f.kramen && `${f.kramen} kramen`].filter(Boolean).join(' · '),
    }));
    data.schoolvakanties.filter(v => overlaps(v, a, b)).forEach(v => list.push({
      type: 'school', van: v.van, tot: v.tot,
      titel: `Franse ${v.naam.toLowerCase()}` + (v.zone ? ` (zone ${v.zone})` : ''),
      tekst: { A: 'Onder meer Lyon en Bordeaux.', B: 'De regio zelf: Amiens en Lille. Reken op meer drukte.', C: 'Parijs heeft vrij: extra drukte aan de kust.' }[v.zone] || 'Heel Frankrijk heeft vrij. Reserveer uitjes en restaurants op tijd.',
    }));
    // Extra hoog water: opeenvolgende dagen samenvoegen tot één regel.
    const high = [...new Set(tides.filter(t => t.hw && t.h >= HIGH_TIDE && t.day >= a && t.day <= b).map(t => t.day))].sort();
    let run = null;
    high.forEach(d => {
      if (run && add(run.tot, 1) === d) run.tot = d;
      else list.push(run = { type: 'tij', van: d, tot: d, titel: 'Extra hoog water', tekst: 'De baai loopt verder vol dan normaal: mooi vanaf de kade of de dijk. Blijf van het slik en de kwelders.' });
    });
    // Verwachting van Météo-France (zelfde niveaus als in js/getij-nu.js): hoogwater dat de komende dagen door het weer duidelijk hoger komt.
    const surges = {};
    tides.filter(t => t.hw && t.t > Date.now() && t.day >= a && t.day <= b).forEach(t => {
      const cm = Math.round(surgeAt(t.t) / 10) * 10;
      if (cm >= 20 && cm > (surges[t.day]?.cm || 0)) surges[t.day] = { cm, time: t.time };
    });
    Object.entries(surges).forEach(([d, s]) => list.push({
      type: 'tij', van: d, tot: d, titel: `Hoogwater ${s.cm < 40 ? 'iets ' : s.cm < 60 ? '' : 'veel '}hoger door het weer`,
      tekst: `Om ${s.time}. ${s.cm >= 60 ? 'Blijf weg van de waterkant en volg de waarschuwingen.' : 'Mooi om te zien vanaf de kade in Saint-Valery.'} Verwachting van Météo-France, een schatting.`,
    }));
    return list.sort((x, y) => x.van.localeCompare(y.van) || x.tot.localeCompare(y.tot));
  }

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  const LABEL = { feest: 'Feestdag', dag: 'Bijzondere dag', event: 'Evenement', brocante: 'Brocante', school: 'Schoolvakantie', tij: 'Getij', tip: 'Goed om te weten', dicht: 'Openingstijden' };
  function item(x) {
    const li = el('li', 'kal-item');
    li.append(el('span', `kal-tag kal-${x.type}`, LABEL[x.type]));
    const body = el('div');
    if (x.van) body.append(el('p', 'kal-when', x.van === x.tot ? long(x.van) : `${short(x.van)} t/m ${short(x.tot)}`));
    const title = el('p', 'kal-title');
    if (x.url) {
      const a = el('a', '', x.titel);
      a.href = x.url; a.target = '_blank'; a.rel = 'noopener';
      title.append(a);
    } else title.textContent = x.titel;
    body.append(title);
    if (x.tekst) body.append(el('p', 'kal-text', x.tekst));
    li.append(body);
    return li;
  }

  // Vaste weekritme-tips voor de gekozen dag(en).
  function rhythm(a, b) {
    const out = [], days = [];
    for (let d = a; d <= b && days.length < 7; d = add(d, 1)) days.push(weekday(d));
    if (days.includes(0)) out.push({ type: 'dicht', titel: 'Zondag', tekst: 'Supermarkten zijn meestal alleen ’s ochtends open, tot rond 13:00. De meeste andere winkels zijn dicht.' });
    if (days.includes(1)) out.push({ type: 'dicht', titel: 'Maandag', tekst: 'Veel kleine winkels, bakkers en restaurants zijn dicht. Supermarkten zijn gewoon open.' });
    return out;
  }

  function renderGrid() {
    const [y, m] = state.month.split('-').map(Number);
    const first = `${state.month}-01`;
    const last = toIso(new Date(Date.UTC(y, m, 0, 12)));
    $('.kal-month').value = state.month;
    $('[data-kal-next]').disabled = state.month >= lastMonth;
    $('[data-kal-prev]').disabled = state.month <= today.slice(0, 7);
    const items = collect(first, last);
    const cells = [];
    for (let i = 0; i < (weekday(first) + 6) % 7; i++) cells.push(el('span'));
    for (let d = first; d <= last; d = add(d, 1)) {
      const on = items.filter(x => x.van <= d && x.tot >= d);
      const b = el('button', 'kal-day');
      b.type = 'button';
      b.dataset.day = d;
      b.disabled = d < today;
      b.append(el('span', 'kal-num', +d.slice(8)));
      // Lange evenementen (kerstmarkt, uitverkoop) krijgen geen stip op elke dag; ze staan wel in de lijst.
      const types = [...new Set(on.filter(x => x.type !== 'event' || add(x.van, 10) >= x.tot).map(x => x.type))];
      if (types.includes('feest')) b.classList.add('is-feest');
      if (types.includes('school')) b.classList.add('is-school');
      if (d === today) b.classList.add('is-today');
      const end = state.to || state.from;
      const chosen = state.from && d >= state.from && d <= end;
      if (chosen) b.classList.add(d === state.from || d === end ? 'is-end' : 'is-in');
      b.setAttribute('aria-pressed', chosen ? 'true' : 'false');
      const dots = el('span', 'kal-dots');
      ['dag', 'event', 'brocante', 'tij'].filter(t => types.includes(t)).forEach(t => dots.append(el('i', `kal-dot kal-${t}`)));
      b.append(dots);
      b.setAttribute('aria-label', [long(d), ...on.map(x => x.titel)].join(', '));
      cells.push(b);
    }
    $('.kal-grid').replaceChildren(...cells);
  }

  function renderList() {
    const [y, m] = state.month.split('-').map(Number);
    let a = state.from, b = state.to || state.from, title, hint;
    if (!a) {
      a = `${state.month}-01`; if (a < today) a = today;
      b = toIso(new Date(Date.UTC(y, m, 0, 12)));
      title = `In ${fmt(a, { month: 'long' })}`;
      if (state.month === today.slice(0, 7)) { // vanaf vandaag ook de volgende maand, zodat Nieuwjaar in december al zichtbaar is
        b = toIso(new Date(Date.UTC(y, m + 1, 0, 12)));
        title = 'Binnenkort';
      }
      hint = 'Tik op je aankomstdag en daarna op je vertrekdag om te zien wat er tijdens je verblijf speelt.';
    } else if (!state.to) {
      title = long(a);
      hint = 'Tik op een latere dag om je hele verblijf te zien.';
    } else {
      title = `Jouw verblijf: ${short(a)} t/m ${short(b)}`;
      hint = '';
    }
    const list = collect(a, b);
    const holidays = list.some(x => x.type === 'feest' && x.van === a);
    if (state.from && !(a === b && holidays)) list.push(...rhythm(a, b));
    $('.kal-heading').textContent = title;
    $('.kal-hint').textContent = hint;
    $('[data-kal-reset]').hidden = !state.from;

    const water = $('.kal-water');
    const t = a === b ? tides.filter(x => x.day === a) : [];
    water.hidden = !t.length;
    water.textContent = t.map(x => `${x.hw ? 'Hoogwater' : 'Laagwater'} ${x.time}`).join(' · ') + ' (indicatief)';

    $('.kal-list').replaceChildren(...(list.length ? list.map(item) : [el('li', 'kal-empty', 'Geen bijzonderheden: een gewone, rustige periode.')]));
  }

  function render() { renderGrid(); renderList(); }

  // Overzicht van alle feestdagen en bijzondere dagen in de komende twaalf maanden.
  function renderOverview() {
    const list = document.getElementById('kal-overzicht');
    if (!list) return;
    const days = collect(today, add(today, 183)).filter(x => x.type === 'feest' || x.type === 'dag');
    list.replaceChildren(...days.map(x => {
      const li = el('li'), b = el('button');
      b.type = 'button';
      b.append(el('span', 'kal-o-date', fmt(x.van, { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' })));
      b.append(el('span', 'kal-o-name', x.titel));
      if (x.type === 'feest') b.append(el('span', 'kal-tag kal-feest', 'Feestdag'));
      b.addEventListener('click', () => {
        state.month = x.van.slice(0, 7); state.from = x.van; state.to = null;
        loadTides(+x.van.slice(0, 4)).then(() => { render(); box.scrollIntoView({ block: 'start' }); });
      });
      li.append(b);
      return li;
    }));
  }

  // Keuzemenu met alle maanden t/m december over twee jaar, per jaar gegroepeerd.
  const lastMonth = `${+today.slice(0, 4) + 2}-12`;
  for (let y = +today.slice(0, 4); y <= +lastMonth.slice(0, 4); y++) {
    const group = el('optgroup');
    group.label = y;
    for (let m = 1; m <= 12; m++) {
      const key = `${y}-${String(m).padStart(2, '0')}`;
      if (key < today.slice(0, 7)) continue;
      const name = fmt(`${key}-01`, { month: 'long', year: 'numeric' });
      const o = el('option', '', name[0].toUpperCase() + name.slice(1));
      o.value = key;
      group.append(o);
    }
    $('.kal-month').append(group);
  }
  function show(month) {
    if (month < today.slice(0, 7) || month > lastMonth) return;
    state.month = month;
    loadTides(+month.slice(0, 4)).then(render);
  }
  $('.kal-month').addEventListener('change', e => show(e.target.value));

  // Vegen over de dagen: links = volgende maand, rechts = vorige.
  let touch = null;
  $('.kal-grid').addEventListener('touchstart', e => { touch = e.touches.length === 1 ? e.touches[0] : null; }, { passive: true });
  $('.kal-grid').addEventListener('touchend', e => {
    if (!touch) return;
    const dx = e.changedTouches[0].clientX - touch.clientX, dy = e.changedTouches[0].clientY - touch.clientY;
    touch = null;
    if (Math.abs(dx) > 50 && Math.abs(dx) > 2 * Math.abs(dy)) go(dx < 0 ? 1 : -1);
  }, { passive: true });

  function go(n) {
    const [y, m] = state.month.split('-').map(Number);
    show(toIso(new Date(Date.UTC(y, m - 1 + n, 1, 12))).slice(0, 7));
  }

  $('[data-kal-prev]').addEventListener('click', () => go(-1));
  $('[data-kal-next]').addEventListener('click', () => go(1));
  $('[data-kal-reset]').addEventListener('click', () => { state.from = state.to = null; render(); });
  $('.kal-grid').addEventListener('click', e => {
    const b = e.target.closest('button[data-day]');
    if (!b) return;
    const d = b.dataset.day;
    if (state.from && !state.to && d > state.from) state.to = d;
    else { state.from = d; state.to = null; }
    render();
    $(`[data-day="${d}"]`).focus({ preventScroll: true });
  });

  const y0 = +today.slice(0, 4);
  Promise.all([get('data/kalender.json'), get('data/brocantes.json'), loadTides(y0), loadTides(y0 + 1)]).then(([k, br]) => {
    if (k) data = k;
    if (br) fairs = br.brocantes;
    render();
    renderOverview();
    box.hidden = false;
    // De verwachting komt van buiten de site: niet op wachten.
    fetch(WEATHER_URL).then(r => (r.ok ? r.json() : null)).catch(() => null).then(j => {
      if (!j || !Array.isArray(j.cm)) return;
      weather = j;
      render();
    });
  });
})();
