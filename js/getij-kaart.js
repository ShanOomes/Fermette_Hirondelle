// De getijdenkaart op /regio/eb-en-vloed/ (#getij-kaart): het water op de kust van Ault tot Fort-Mahon,
// per tijdstip, en wat het tij per plek betekent. Het getij komt van js/getij.js (event 'getij').
// images/regio/getijdenkaart-diepte.png zegt per punt bij welke waterstand het onderloopt, gemeten met
// satellietfoto's (scripts/build-getijdenkaart.py). Kwelders die pas boven de hoogste foto (zo'n 8,8 m) onderlopen, blijven droog.
(function () {
  const box = document.getElementById('getij-kaart');
  if (!box) return;
  const $ = s => box.querySelector(s);
  const MIN = 6e4, HOUR = 36e5, DAY = 864e5, TZ = 'Europe/Paris', DAYMIN = 1440;
  const LOWEST = 2.05; // laagste stand op de satellietfoto's
  const fmt = o => new Intl.DateTimeFormat('nl-NL', { timeZone: TZ, ...o });
  const fTime = fmt({ hour: '2-digit', minute: '2-digit' }), fDay = fmt({ weekday: 'short', day: 'numeric', month: 'short' });
  const time = t => fTime.format(t);

  // Regel voor de baai (arrêté van 19 juli 1977): 3,5 uur voor hoogwater eruit, na hoogwater minstens 1 uur wachten.
  // Op de satellietfoto's ligt het zand pas zo'n 3 uur na hoogwater grotendeels droog, dus we wachten langer.
  const DRY = 3, OUT = 3.5;
  const bayOpen = q => q.sinceHigh >= DRY && q.toHigh >= OUT;
  const nearHigh = (q, h) => Math.min(q.sinceHigh, q.toHigh) < h;
  // x en y: plek op de kaart (0-1). now: [soort, tekst], soort 'good' = goed moment, 'warn' = opletten
  const PLACES = {
    'fort-mahon': { x: 0.5498, y: 0.0393, now: q => (Math.abs(q.low) < 3 ? ['good', 'Breed strand'] : ['', 'Smal strand']) },
    marquenterre: { x: 0.5114, y: 0.339, left: 1, now: q => (nearHigh(q, 2) ? ['good', 'Veel vogels bij de oever'] : ['', 'Vogels verspreid over de baai']) },
    'le-crotoy': { x: 0.736, y: 0.502, now: q => (bayOpen(q) ? ['good', 'De baai op kan, met een gids'] : ['warn', 'Niet de baai op']) },
    'le-hourdel': { x: 0.5648, y: 0.4993, left: 1, now: q => (q.low > -2.75 && q.low <= 2 ? ['good', 'Zeehonden op de zandbanken'] : ['', 'Zeehonden vooral in het water']) },
    'saint-valery': { x: 0.7452, y: 0.6022, left: 1, now: q => (nearHigh(q, 1.5) ? ['good', 'Water tot aan de boulevard'] : ['', 'Zand en een smalle geul']) },
    cayeux: { x: 0.3592, y: 0.6183, left: 1, now: q => (Math.abs(q.low) < 2 ? ['good', 'Zand voor de kiezels'] : ['', 'Vooral kiezels']) },
    ault: { x: 0.2234, y: 0.9088, left: 1, now: q => (q.rising && q.low > 0.25 ? ['warn', 'Loop niet onder de kliffen'] : q.low > -2 && q.low <= 0.25 ? ['good', 'Strand op zijn breedst'] : ['', 'Smal kiezelstrand']) }
  };

  let all = null, near = [], day = 0, min = 0, follow = true, playing = false, selected = null, liveNow = 0;
  const WHOLE = { x: 0.5, y: 0.475, z: 1 };
  let view = { ...WHOLE }, goal = { ...WHOLE };

  function midnight(t) { // middernacht in Frankrijk op de dag van t
    const p = time(t).split(':');
    let m = t - (p[0] * 60 + +p[1]) * MIN;
    m -= m % MIN;
    const h = +time(m).slice(0, 2);
    return h === 23 ? m + HOUR : h === 1 ? m - HOUR : m; // dag van de klokwissel
  }
  function setDay(d) {
    const list = all.filter(e => e.t > d - 1.5 * DAY && e.t < d + 2.5 * DAY);
    if (!list.length || list[0].t > d - DAY || list[list.length - 1].t < d + 2 * DAY) return; // buiten de gegevens
    day = d; near = list;
  }
  function at(t) {
    const i = near.findIndex(e => e.t > t), a = near[i - 1], b = near[i], f = (t - a.t) / (b.t - a.t);
    const low = a.hw ? b : a, before = a.hw ? a : near[i - 2], after = a.hw ? near[i + 1] : b;
    return {
      h: a.h + (b.h - a.h) * (1 - Math.cos(Math.PI * f)) / 2, rising: !a.hw, prev: a, next: b, before, after,
      sinceHigh: (t - before.t) / HOUR, toHigh: (after.t - t) / HOUR, low: (t - low.t) / HOUR // low: uren na (-: voor) laagwater
    };
  }
  function phase(q, t) { // zelfde woorden als in js/getij.js
    if (t - q.prev.t < 45 * MIN) return q.prev.hw ? 'Hoogwater' : 'Laagwater';
    if (q.next.t - t < 45 * MIN) return q.next.hw ? 'Bijna hoogwater' : 'Bijna laagwater';
    return q.rising ? 'Opkomend tij' : 'Afgaand tij';
  }

  // ---------- kaart ----------
  const map = $('.gk-map'), canvas = $('.gk-map canvas');
  let gl = null, uni = {}, images = null;
  const VERT = `#version 300 es
in vec2 p;out vec2 v;uniform vec2 c,s;void main(){v=c+p*s*vec2(.5,-.5);gl_Position=vec4(p,0,1);}`;
  const FRAG = `#version 300 es
precision highp float;in vec2 v;out vec4 o;uniform sampler2D b,l;uniform float w;
void main(){
vec3 g=texture(b,v).rgb;float H=texture(l,v).r*15.-3.,land=smoothstep(9.,11.,H),y=dot(g,vec3(.3,.59,.11));
vec3 soft=mix(mix(vec3(y),g,.75)*.72+vec3(.27,.255,.215),g,.12);
vec3 sand=mix(g*1.12+vec3(.12,.09,.04),vec3(.93,.86,.72),.42),col=mix(sand,soft,land);
float d=w-H,e=max(fwidth(H)*.8,.05),wet=smoothstep(-e,e,d);
vec3 water=mix(vec3(.47,.68,.70),vec3(.16,.37,.45),smoothstep(0.,6.,d));
col=mix(col,water,wet*mix(.72,1.,smoothstep(0.,2.5,d)));
col+=vec3(.22)*exp(-pow(d/.16,2.))*(1.-land)*step(H,8.9);
o=vec4(col,1);}`;
  function setupGL() {
    gl = canvas.getContext('webgl2', { antialias: false });
    if (!gl) return;
    const prog = gl.createProgram();
    [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]].forEach(([type, src]) => {
      const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); gl.attachShader(prog, s);
    });
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { gl = null; return; }
    gl.useProgram(prog);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const a = gl.getAttribLocation(prog, 'p');
    gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
    for (const k of 'cswbl') uni[k] = gl.getUniformLocation(prog, k);
    gl.uniform1i(uni.b, 0); gl.uniform1i(uni.l, 1);
    images.forEach((im, i) => {
      gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
      if (!i) gl.generateMipmap(gl.TEXTURE_2D);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, i ? gl.LINEAR : gl.LINEAR_MIPMAP_LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    });
  }
  const load = src => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; });
  function loadMap() {
    Promise.all([load(map.dataset.photo), load(map.dataset.depth)]).then(im => { images = im; setupGL(); map.classList.toggle('is-stil', !gl); draw(); })
      .catch(() => map.classList.add('is-stil'));
  }
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); gl = null; });
  canvas.addEventListener('webglcontextrestored', () => { setupGL(); draw(); });

  const rows = [...box.querySelectorAll('.gk-list button')];
  const pins = $('.gk-pins');
  pins.innerHTML = rows.map(r => `<button type="button" data-plek="${r.dataset.plek}"><i class="gk-dot"></i><span></span></button>`).join('');
  [...pins.children].forEach((p, i) => { p.lastChild.textContent = rows[i].dataset.naam || rows[i].querySelector('strong').textContent; });

  function drawMap(q) {
    const W = map.clientWidth, H = map.clientHeight, ratio = W / H, photo = 25 / 30;
    if (!W) return;
    const w = Math.min(1, ratio / photo) / view.z, h = Math.min(1, photo / ratio) / view.z;
    const cx = Math.min(1 - w / 2, Math.max(w / 2, view.x)), cy = Math.min(1 - h / 2, Math.max(h / 2, view.y));
    if (gl) {
      const r = Math.min(window.devicePixelRatio || 1, 2), pw = Math.round(W * r), ph = Math.round(H * r);
      if (canvas.width !== pw || canvas.height !== ph) { canvas.width = pw; canvas.height = ph; }
      gl.viewport(0, 0, pw, ph);
      gl.uniform1f(uni.w, Math.max(LOWEST, q.h)); gl.uniform2f(uni.c, cx, cy); gl.uniform2f(uni.s, w, h);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    for (const pin of pins.children) {
      const p = PLACES[pin.dataset.plek], x = ((p.x - cx) / w + 0.5) * W, y = ((p.y - cy) / h + 0.5) * H;
      pin.className = `gk-pin ${p.left ? 'is-links' : ''} is-${p.now(q)[0] || 'gewoon'}`;
      pin.style.transform = `translate(${x - 22}px, ${y - 22}px)` + (p.left ? ' translateX(calc(44px - 100%))' : '');
      pin.hidden = x < 0 || y < 0 || x > W || y > H || (view.z > 1.2 && y < 95); // niet onder de klok
    }
  }

  // ---------- daglijn, tegelijk de schuif ----------
  const svg = $('.gk-lijn svg'), slider = $('.gk-lijn input');
  let lineKey = '';
  const Y = h => 76 - h / 10.5 * 54;
  function drawLine(q) {
    const W = svg.clientWidth, X = m => m / DAYMIN * W, key = [W, day, selected].join();
    if (!W) return;
    if (key !== lineKey) {
      lineKey = key;
      let path = '', bands = '', from = -1;
      for (let m = 0; m <= DAYMIN; m += 10) {
        const p = at(day + m * MIN);
        path += `${m ? 'L' : 'M'}${X(m).toFixed(1)} ${Y(p.h).toFixed(1)}`;
        if (!selected) continue;
        const good = m < DAYMIN && PLACES[selected].now(p)[0] === 'good';
        if (good && from < 0) from = m;
        if (!good && from >= 0) { bands += `<rect x="${X(from)}" y="8" width="${X(m) - X(from)}" height="72" fill="#F2C14E" opacity=".45"/>`; from = -1; }
      }
      const labels = near.filter(e => e.t >= day && e.t < day + DAY).map(e => {
        const x = Math.min(W - 20, Math.max(20, X((e.t - day) / MIN)));
        return `<text x="${x}" y="98" font-weight="600" fill="#2B2420">${time(e.t)}</text><text x="${x}" y="${Y(e.h) - 7}" fill="#3F7183">${e.hw ? 'hoog' : 'laag'}</text>`;
      }).join('');
      svg.innerHTML = `${bands}<path d="${path}L${W} 80L0 80Z" fill="#7FA7B5" opacity=".22"/><path d="${path}" fill="none" stroke="#5E8A9B" stroke-width="2"/><g font-size="13" text-anchor="middle">${labels}</g><g class="gk-nu"><path d="M0 6V80" stroke="#6E4A40" stroke-width="2"/><circle r="9" fill="#6E4A40" stroke="#fff" stroke-width="3"/></g>`;
    }
    const g = svg.querySelector('.gk-nu');
    g.setAttribute('transform', `translate(${X(min)} 0)`);
    g.lastChild.setAttribute('cy', Y(q.h));
  }

  // ---------- tekst ----------
  const text = (el, s) => { if (el.textContent !== s) el.textContent = s; };
  function draw() {
    if (!all) return;
    const t = day + min * MIN, q = at(t), open = bayOpen(q), name = phase(q, t);
    drawMap(q);
    drawLine(q);
    text($('.gk-tijd'), time(t));
    text($('.gk-fase'), name);
    text($('.gk-dag'), fDay.format(day + DAY / 2));
    slider.value = min;
    slider.setAttribute('aria-valuetext', `${time(t)}, ${name}`);
    $('.gk-baai').classList.toggle('is-dicht', !open);
    text($('.gk-baai strong'), open ? `De baai op kan tot ${time(q.after.t - OUT * HOUR)}` : 'Niet de baai op');
    text($('.gk-baai span'), open ? 'Ga met een gids. Daarna moet iedereen de baai uit zijn.'
      : `Vanaf ongeveer ${time((q.sinceHigh < DRY ? q.before : q.after).t + DRY * HOUR)} ligt het zand weer droog. Ga met een gids.`);
    rows.forEach(r => {
      const [kind, now] = PLACES[r.dataset.plek].now(q);
      r.className = `is-${kind || 'gewoon'}`;
      text(r.querySelector('.gk-status'), now);
      r.parentNode.hidden = !!selected && selected !== r.dataset.plek;
      r.setAttribute('aria-pressed', selected === r.dataset.plek);
    });
    $('.gk-alles').hidden = !selected;
    $('.gk-hint').classList.toggle('is-band', !!selected);
    text($('.gk-hint'), selected ? 'Geel: het beste moment voor deze plek' : 'Sleep door de dag, of tik op een plek.');
  }

  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  let frame = 0, last = 0;
  function loop(now) {
    const dt = Math.min(60, now - last); last = now;
    let more = playing;
    if (playing) {
      min += dt * 0.045;
      if (min >= DAYMIN) { min -= DAYMIN; setDay(midnight(day + 1.5 * DAY)); }
    }
    const k = calm.matches ? 1 : 1 - Math.exp(-dt / 130);
    for (const c of 'xyz') {
      view[c] += (goal[c] - view[c]) * k;
      if (Math.abs(goal[c] - view[c]) > 0.0005) more = true; else view[c] = goal[c];
    }
    draw();
    frame = more ? requestAnimationFrame(loop) : 0;
  }
  function kick() { if (!frame) { last = performance.now(); frame = requestAnimationFrame(loop); } }
  function setPlaying(on) { playing = on; if (on) follow = false; $('.gk-speel').setAttribute('aria-label', on ? 'Pauze' : 'Afspelen'); $('.gk-speel path').setAttribute('d', on ? 'M3 2h4v12H3zM9 2h4v12H9z' : 'M4 2l10 6-10 6z'); }
  function toNow() { setDay(midnight(liveNow)); min = Math.min(DAYMIN - 1, (liveNow - day) / MIN); }
  function pick(id) {
    selected = id;
    goal = id ? { x: PLACES[id].x, y: PLACES[id].y, z: 2.3 } : { ...WHOLE };
    kick();
  }

  pins.addEventListener('click', e => { const b = e.target.closest('button'); if (b) pick(b.dataset.plek); });
  $('.gk-list').addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b) return;
    pick(selected === b.dataset.plek ? null : b.dataset.plek);
    box.scrollIntoView({ block: 'start', behavior: calm.matches ? 'auto' : 'smooth' });
  });
  $('.gk-alles').addEventListener('click', () => pick(null));
  slider.addEventListener('input', () => { setPlaying(false); follow = false; min = Math.min(DAYMIN - 5, +slider.value); kick(); });
  box.querySelectorAll('[data-stap]').forEach(b => b.addEventListener('click', () => { follow = false; setDay(midnight(day + (0.5 + +b.dataset.stap) * DAY)); kick(); }));
  $('.gk-naar-nu').addEventListener('click', () => { setPlaying(false); follow = true; toNow(); kick(); });
  $('.gk-speel').addEventListener('click', () => { setPlaying(!playing); kick(); });
  // Kiest iemand een dag in het blok erboven, dan gaat de kaart mee
  document.addEventListener('getij-dag', e => {
    if (!all) return;
    setPlaying(false);
    if (e.detail.vandaag) { follow = true; toNow(); } else { follow = false; setDay(midnight(e.detail.t)); }
    kick();
  });

  function update(d) {
    all = d.ex; liveNow = d.now;
    if (follow) toNow(); else setDay(day);
    if (box.hidden) {
      box.hidden = false;
      new ResizeObserver(draw).observe(map);
      new IntersectionObserver((es, o) => { if (es.some(x => x.isIntersecting)) { o.disconnect(); loadMap(); } }, { rootMargin: '600px' }).observe(map);
    }
    draw();
  }
  document.addEventListener('getij', e => update(e.detail));
  if (window.__getij) update(window.__getij);
})();
