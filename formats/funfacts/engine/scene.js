// Moteur de scène fun facts : dessine l'image à l'instant t à partir de timeline.json (?tl=chemin).
// Tout est fonction pure de t (rendu image par image possible dans n'importe quel ordre).
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const seg = (t, a, b) => clamp((t - a) / (b - a));
const eOut = x => 1 - Math.pow(1 - x, 3), eIO = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const spring = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.exp(-6 * x) * Math.cos(10 * x);
const lerp = (a, b, x) => a + (b - a) * x;
const win = (t, a, b, fi = 0.1, fo = 0.1) => clamp(seg(t, a, a + fi)) * (1 - seg(t, b - fo, b));
const pop = (t, a, d = 0.12) => 0.84 + 0.16 * spring(seg(t, a, a + d * 3));
const COL = { rouge: '#FF4B2B', menthe: '#5EF5B4', blanc: '#E8E5DB' };
const col = c => COL[c] || COL.blanc;
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');

let TL, PIC = {};
const pic = (name, cls = '', extra = '') =>
  `<svg viewBox="-100 -100 200 200" class="pic ${cls}" ${extra}>${PIC[name] || PIC.alerte || ''}</svg>`;

async function loadPictos(names) {
  await Promise.all([...new Set(names)].filter(Boolean).map(async n => {
    const r = await fetch(`pictos/${n}.svg`);
    if (!r.ok) throw new Error('picto inconnu : ' + n);
    const s = await r.text();
    PIC[n] = s.replace(/^[\s\S]*?<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '');
  }));
}

// ---------- construction du DOM ----------
function cardHTML(c, k) {
  const C = col(c.couleur);
  switch (c.type) {
    case 'etude':
      return `<div class="box"><div class="hd"><span><b>${esc(c.titre || '')}</b></span><span>${esc(c.coin || '')}</span></div>
        <svg viewBox="0 0 900 480" style="display:block;width:100%;height:480px"><g transform="translate(450 235) scale(2.1)" style="color:#E8E5DB">${PIC[c.picto || 'document']}</g>
        ${c.tampon ? `<g id="stamp${k}"><g transform="translate(560 360) rotate(-12)"><rect x="-120" y="-38" width="240" height="76" fill="none" stroke="#FF4B2B" stroke-width="6"/>
        <text y="16" text-anchor="middle" font-family="JB Mono" font-weight="700" font-size="36" letter-spacing="4" fill="#FF4B2B">${esc(c.tampon)}</text></g></g>` : ''}</svg>
        <div class="ft">${esc(c.texte || '')}</div></div>`;
    case 'chiffre':
      return `<div class="box"><div class="hd"><span><b>${esc(c.titre || 'LE CHIFFRE')}</b></span><span>${esc(c.coin || '')}</span></div>
        <div class="big" id="val${k}" style="color:${C}">${esc(c.valeur)}</div><div class="sub2">${esc(c.texte || '')}</div></div>`;
    case 'comparaison': {
      const side = (s, id) => `<div class="side" id="${id}" style="color:${col(s.couleur)}">${pic(s.picto)}<div class="lb">${esc(s.label || '')}</div>${s.valeur ? `<div class="vl">${esc(s.valeur)}</div>` : ''}</div>`;
      return `<div class="box">${c.titre ? `<div class="hd"><span><b>${esc(c.titre)}</b></span><span>${esc(c.coin || '')}</span></div>` : ''}
        <div class="cmp">${side(c.gauche, 'L' + k)}<div class="vs"><span>VS</span></div>${side(c.droite, 'R' + k)}</div></div>`;
    }
    case 'jauge':
      return `<div class="box jauge" style="color:${C}"><div class="sub2" style="padding:0;text-align:left;color:#E8E5DB">${esc(c.texte || '')}</div>
        <div class="big" id="val${k}" style="font-size:190px;text-align:left;padding:0">${esc(c.valeur)}</div>
        <div class="bar"><i id="bar${k}" style="width:0"></i></div></div>`;
    case 'bulle':
      return `<div class="bul" style="color:${C}">${pic(c.picto || 'bulle')}<div class="tx">${esc(c.texte || '')}</div></div>`;
    case 'conseil':
      return `<div class="chip" style="color:${C}"><div class="in">${pic(c.picto || 'check', 'vide')}<span>${esc(c.texte || '')}</span></div></div>`;
    case 'abonnement':
      return `<div class="box" id="sub" style="position:relative;left:0;right:0;top:0;margin:90px 60px 0">
        <div class="av" style="color:#E8E5DB">${pic(c.picto, 'vide')}</div>
        <div class="nm">@situation.douteuse</div><div class="ds">1 TIP UTILE · TOUS LES 2 JOURS</div>
        <div id="btn">S'ABONNER</div></div>`;
  }
  return '';
}

function build() {
  $('tag').textContent = `${TL.theme} · N°${String(TL.num).padStart(2, '0')}`;
  if (TL.hud) {
    $('hud2').innerHTML = `<div class="gauge"><span class="lab">${esc(TL.hud.label)}</span>${[1, 2, 3, 4, 5].map(i => `<span class="sg" id="g${i}"></span>`).join('')}</div><div id="state"></div>`;
  }
  const hp = TL.hero.picto || 'oeil';
  $('hero').innerHTML = `<g transform="translate(540 880) scale(2.5)" style="color:#E8E5DB">${PIC[hp]}</g>`;
  $('heroGlow').innerHTML = `<g transform="translate(540 880) scale(2.62)">${PIC[hp]}</g>`;
  const st = document.createElement('style');
  st.textContent = '#heroGlow * { fill: none !important; stroke-width: 22px !important; }';
  document.head.appendChild(st);
  $('acc').innerHTML = TL.acc.map((a, k) => `<g id="acc${k}" opacity="0"><g style="color:${col(a.couleur)}">${PIC[a.picto]}</g>
     <g id="accx${k}" opacity="0"><path d="M-80 -80 L80 80 M80 -80 L-80 80" stroke="#FF4B2B" stroke-width="16" stroke-linecap="round"/></g></g>`).join('');
  $('cards').innerHTML = TL.cards.map((c, k) => `<div class="card" id="card${k}">${cardHTML(c, k)}</div>`).join('');
}

// ---------- animation ----------
function camAt(t) {
  const C = TL.cam; let i = 0;
  for (let k = 0; k < C.length; k++) if (t >= C[k].t) i = k;
  const c = C[i], p = C[Math.max(0, i - 1)], u = i === 0 ? 1 : eIO(seg(t, c.t, c.t + 0.9));
  const last = i === C.length - 1 || i === 0;
  const drift = last ? 0 : 0.025 * seg(t, c.t, (C[i + 1] || c).t);
  return [lerp(p.x, c.x, u), lerp(p.y, c.y, u), lerp(p.s, c.s, u) + drift];
}
function shake(t) {
  let x = 0, y = 0;
  for (const e of TL.fx) {
    if ((e.k === 'thump' || (e.k === 'tick' && e.click)) && t >= e.t && t < e.t + 0.5) {
      const k = Math.exp(-(t - e.t) * 9) * 6; x += k * Math.sin((t - e.t) * 71); y += k * Math.cos((t - e.t) * 57);
    }
  }
  return [x, y];
}
function hudAt(t) {
  if (!TL.hud) return null;
  let s = TL.hud.etats[0];
  for (const e of TL.hud.etats) if (t >= e.t) s = e;
  return s;
}
function countTo(txt, k) {
  const m = /^(\d+):(\d\d)$/.exec(txt);
  if (m) { const tot = +m[1] * 60 + +m[2], s = Math.round(tot * k); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); }
  const n = /^([^\d]*)([\d\s.,]+)(.*)$/.exec(txt);
  if (n) {
    const raw = n[2].replace(/\s/g, ''), dec = raw.includes(',') ? raw.split(',')[1].length : 0;
    const v = parseFloat(raw.replace(',', '.')) * k;
    return n[1] + v.toFixed(dec).replace('.', ',') + n[3];
  }
  return txt;
}

let curCap = -1;
function render(t) {
  if (t >= TL.dur - TL.loop_t) t = 0;                         // fin = image 0 (boucle)
  const [fx, fy, s] = camAt(t), [kx, ky] = shake(t);
  $('cam').setAttribute('transform', `translate(${(540 + kx).toFixed(2)} ${(900 + ky).toFixed(2)}) scale(${s.toFixed(4)}) translate(${(-fx).toFixed(2)} ${(-fy).toFixed(2)})`);
  const by = Math.sin(t * 2 * Math.PI * 9 / TL.dur) * 5;
  $('hero').setAttribute('transform', `translate(0 ${by.toFixed(2)})`);
  const H = hudAt(t);
  const gcol = H ? col(H.couleur) : COL.menthe;
  const glow = 0.22 * (0.85 + 0.15 * Math.sin(t * 2 * Math.PI * 18 / TL.dur));
  $('heroGlow').setAttribute('transform', `translate(0 ${by.toFixed(2)})`);
  $('heroGlow').style.color = gcol; $('heroGlow').setAttribute('opacity', glow.toFixed(3));
  // accessoires
  TL.acc.forEach((a, k) => {
    const o = win(t, a.a, a.b, 0.25, 0.35), x = a.cote === 'gauche' ? 250 : 830, y = 640 + Math.sin(t * 3 + k) * 6;
    const g = $('acc' + k); g.setAttribute('opacity', o.toFixed(3));
    g.setAttribute('transform', `translate(${x} ${y.toFixed(1)}) rotate(${a.cote === 'gauche' ? 8 : -8}) scale(${(1.25 * pop(t, a.a)).toFixed(3)})`);
    const xo = a.barre_t ? eOut(seg(t, a.barre_t, a.barre_t + 0.15)) : 0;
    $('accx' + k).setAttribute('opacity', xo.toFixed(2));
    $('accx' + k).setAttribute('transform', `scale(${a.barre_t ? pop(t, a.barre_t).toFixed(3) : 1})`);
  });
  // étincelles quand l'état redevient positif
  let spk = '';
  if (TL.hud) for (const e of TL.hud.etats.slice(1, -1)) if (e.couleur === 'menthe') {
    const t0 = e.t + 0.5;
    if (t > t0 && t < t0 + 1.4) for (let i = 0; i < 10; i++) {
      const k = clamp((t - t0) / 1.4), an = i / 10 * Math.PI * 2 + 0.3, r = 150 + 160 * eOut(k);
      spk += `<circle cx="${(540 + Math.cos(an) * r).toFixed(1)}" cy="${(860 + Math.sin(an) * r * 0.75 - 30 * k).toFixed(1)}" r="${(8 * (1 - k)).toFixed(2)}" fill="#5EF5B4"/>`;
    }
  }
  $('sparks').innerHTML = spk;
  // cartes
  TL.cards.forEach((c, k) => {
    const el = $('card' + k), o = win(t, c.a, c.b, 0.08, c.type === 'abonnement' ? 0.25 : 0.15);
    el.style.opacity = o.toFixed(3); el.style.transform = `scale(${pop(t, c.a).toFixed(3)})`;
    if (o <= 0) return;
    if (c.type === 'etude' && c.tampon) {
      const k2 = eOut(seg(t, c.a + 0.9, c.a + 1.05)), sg = $('stamp' + k);
      sg.setAttribute('opacity', k2.toFixed(2));
      sg.setAttribute('transform', `translate(560 360) scale(${(1.5 - 0.5 * k2).toFixed(3)}) translate(-560 -360)`);
    }
    if (c.type === 'chiffre' && c.compteur) $('val' + k).textContent = countTo(c.valeur, eIO(seg(t, c.a + 0.2, c.a + 1.4)));
    if (c.type === 'jauge') {
      const kk = eIO(seg(t, c.a + 0.2, c.a + 1.4));
      $('bar' + k).style.width = (parseFloat(String(c.valeur).replace(',', '.')) * kk).toFixed(1) + '%';
      $('val' + k).textContent = countTo(c.valeur, kk);
    }
    if (c.type === 'comparaison') {
      $('R' + k).style.opacity = eOut(seg(t, c.a + 0.5, c.a + 0.7)).toFixed(2);
      $('R' + k).style.transform = `scale(${pop(t, c.a + 0.5).toFixed(3)})`;
    }
    if (c.type === 'abonnement') {
      const done = t >= c.clic + 0.08, b = $('btn');
      b.className = done ? 'done' : ''; b.textContent = done ? 'ABONNÉ ✓' : "S'ABONNER";
      const press = t >= c.clic && t < c.clic + 0.08 ? 0.92 : (done ? pop(t, c.clic + 0.08, 0.1) : 1);
      b.style.transform = `scale(${press.toFixed(3)})`;
    }
  });
  const sub = TL.cards.find(c => c.type === 'abonnement');
  const cuO = win(t, sub.a + 0.2, sub.b - 0.05, 0.15, 0.25), ck = eOut(seg(t, sub.a + 0.2, sub.clic - 0.05));
  const tap = t >= sub.clic - 0.05 && t < sub.clic + 0.15 ? 10 : 0;
  $('cursor').style.opacity = cuO.toFixed(3);
  $('cursor').style.transform = `translate(${lerp(980, 560, ck).toFixed(1)}px, ${(lerp(1300, 905, ck) + tap).toFixed(1)}px) scale(${tap ? 0.94 : 1})`;
  // HUD
  if (H) {
    const gv = H.niveau;
    for (let i = 1; i <= 5; i++) {
      const el = $('g' + i);
      el.className = 'sg' + (i <= gv ? ' ' + (H.couleur === 'blanc' ? 'on' : H.couleur) : '');
      el.style.opacity = gv <= 1 && i <= gv ? (0.55 + 0.45 * Math.abs(Math.sin(t * 6))).toFixed(2) : 1;
    }
    $('state').textContent = H.texte; $('state').style.color = col(H.couleur);
  }
  // sous-titres
  let ci = 0; for (let i = 0; i < TL.caps.length; i++) if (t >= TL.caps[i].t) ci = i;
  const cap = $('cap');
  if (ci !== curCap) {
    curCap = ci;
    cap.innerHTML = '<span class="w" id="capIn">' + TL.caps[ci].w.map(w => w.c ? `<span class="${w.c}">${esc(w.t)}</span>` : esc(w.t)).join(' ') + '</span>';
    cap.dataset.fit = Math.min(1, 940 / Math.max(1, $('capIn').offsetWidth)).toFixed(4);
  }
  const c0 = TL.caps[ci].t, sc = (ci === 0 && t < 0.3) ? 1 : pop(t, c0, 0.08);
  cap.style.transform = `scale(${(sc * parseFloat(cap.dataset.fit || 1)).toFixed(4)})`;
}
window.render = render;

(async () => {
  const q = new URLSearchParams(location.search);
  TL = await (await fetch(q.get('tl'))).json();
  const names = ['alerte', 'document', TL.hero.picto];
  TL.cards.forEach(c => { names.push(c.picto); if (c.gauche) names.push(c.gauche.picto, c.droite.picto); });
  TL.acc.forEach(a => names.push(a.picto));
  await loadPictos(names);
  build();
  await document.fonts.ready;
  render(0);
  window.__ready = true;
})().catch(e => { window.__error = String(e); console.error(e); });
