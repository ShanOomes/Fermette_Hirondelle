// Brocante-agenda (regio/eten-en-praktisch): toont de komende data uit data/brocantes.json.
// Voorbije data vallen vanzelf weg; de agenda bijwerken = alleen het JSON-bestand aanpassen.
(function () {
  const box = document.querySelector('[data-brocantes]');
  if (!box) return;
  const MAX = 10;
  const root = document.currentScript.dataset.root || '';
  const day = (iso, opts) => new Intl.DateTimeFormat('nl-NL', { timeZone: 'UTC', ...opts }).format(new Date(iso + 'T12:00:00Z'));
  // "Vandaag" in Frankrijk, als JJJJ-MM-DD.
  const today = new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Paris', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  }

  function row(b) {
    const tr = el('tr');
    const date = el('td', 'br-date');
    const time = el('time', '', day(b.datum, { weekday: 'short', day: 'numeric', month: 'short' }));
    time.dateTime = b.datum;
    date.append(time);
    if (b.datum.slice(0, 4) !== today.slice(0, 4)) date.append(el('span', 'br-sub', b.datum.slice(0, 4)));

    const place = el('td', 'br-place', b.plaats);
    place.append(el('span', 'br-sub', `ca. ${b.km} km`));

    const what = el('td');
    const a = el('a', '', b.naam);
    a.href = b.url; a.target = '_blank'; a.rel = 'noopener';
    what.append(a);
    const extra = [b.tijd, b.kramen && `tot ${b.kramen} kramen`].filter(Boolean).join(' · ');
    if (extra) what.append(el('span', 'br-sub', extra));

    tr.append(date, place, what);
    return tr;
  }

  fetch(root + 'data/brocantes.json', { cache: 'no-cache' })
    .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then(data => {
      const next = data.brocantes.filter(b => b.datum >= today)
        .sort((a, b) => a.datum.localeCompare(b.datum)).slice(0, MAX);
      if (!next.length) return; // blok blijft verborgen; de links in de tekst blijven staan
      box.querySelector('tbody').replaceChildren(...next.map(row));
      box.querySelector('[data-br-checked]').textContent = day(data.gecontroleerd, { day: 'numeric', month: 'long', year: 'numeric' });
      box.hidden = false;
    })
    .catch(err => console.warn('Brocante-agenda niet geladen:', err));
})();
