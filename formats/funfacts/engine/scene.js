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
const COL = { rouge: 'var(--signal)', menthe: 'var(--menthe)', blanc: 'var(--papier)' };
const col = c => COL[c] || COL.blanc;
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');

let TL, MT, PIC = {};
// Montages (tools/montage.py choisit, montages.css habille). solo : objet seul [y, échelle] ; cam : force des zooms ; rot : bascule du cadre (degrés)
// curY : hauteur du bouton S'ABONNER ; pile : sous-titres géants empilés ; fonds : couleur de fond changée à chaque phrase.
const MONTAGES = {
  nuit: { cam: 1, rot: 0, curY: 490 },
  papier: { cam: 0.75, rot: 1.1, curY: 1450, ech: 0.85 },
  plan: { cam: 0.55, rot: 0, curY: 490, solo: [930, 3] },
  affiche: { cam: 0, rot: 0, curY: 490, solo: [775, 1.5], pile: true, fonds: true, ech: 0.88 },
  bd: { cam: 1.1, rot: 2.6, curY: 490 },
};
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
        <svg viewBox="0 0 900 480" style="display:block;width:100%;height:480px"><g transform="translate(450 235) scale(2.1)" style="color:var(--papier)">${PIC[c.picto || 'document']}</g>
        ${c.tampon ? `<g id="stamp${k}"><g transform="translate(560 360) rotate(-12)"><rect x="-120" y="-38" width="240" height="76" fill="var(--carte)" fill-opacity="0.92" stroke="var(--signal)" stroke-width="6"/>
        <text y="16" text-anchor="middle" font-family="JB Mono" font-weight="700" font-size="${Math.min(36, (216 / String(c.tampon).length - 4) / 0.6).toFixed(1)}" letter-spacing="4" fill="var(--signal)">${esc(c.tampon)}</text></g></g>` : ''}</svg>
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
      return `<div class="box jauge" style="color:${C}"><div class="sub2" style="padding:0;text-align:left;color:var(--papier)">${esc(c.texte || '')}</div>
        <div class="big" id="val${k}" style="font-size:190px;text-align:left;padding:0">${esc(c.valeur)}</div>
        <div class="bar"><i id="bar${k}" style="width:0"></i></div></div>`;
    case 'bulle':
      return `<div class="bul" style="color:${C}">${pic(c.picto || 'bulle')}<div class="tx">${esc(c.texte || '')}</div></div>`;
    case 'conseil':
      return `<div class="chip" style="color:${C}"><div class="in">${pic(c.picto || 'check', 'vide')}<span>${esc(c.texte || '')}</span></div></div>`;
    case 'abonnement':
      return `<div class="box" id="sub" >
        <div class="av" style="color:var(--papier)">${pic(c.picto, 'vide')}</div>
        <div class="tx"><div class="nm">@situation.douteuse</div><div class="ds">DES FAITS VÉRIFIÉS, CHAQUE JOUR</div></div>
        <div id="btn">S'ABONNER</div></div>`;
  }
  return '';
}

function build() {
  MT = MONTAGES[TL.montage || 'nuit']; MT.nom = TL.montage || 'nuit';
  document.querySelector('.frame').classList.add('m-' + MT.nom);
  VARIANTE = TL.variante || 0; SANS_LAMPE = ['papier', 'bd'].includes(MT.nom);
  $('tag').textContent = `${TL.theme} · N°${String(TL.num).padStart(2, '0')}`;
  if (TL.hud) {
    $('hud2').innerHTML = `<div class="gauge"><span class="lab">${esc(TL.hud.label)}</span>${[1, 2, 3, 4, 5].map(i => `<span class="sg" id="g${i}"></span>`).join('')}</div><div id="state"></div>`;
  }
  const hp = TL.hero.picto || 'oeil';
  $('hero').innerHTML = `<g transform="translate(540 880) scale(2.5)" style="color:var(--papier)">${PIC[hp]}</g>`;
  $('heroGlow').innerHTML = `<g transform="translate(540 880) scale(2.62)">${PIC[hp]}</g>`;
  const st = document.createElement('style');
  st.textContent = '#heroGlow * { fill: none !important; stroke-width: 22px !important; }';
  document.head.appendChild(st);
  $('acc').innerHTML = TL.acc.map((a, k) => `<g id="acc${k}" opacity="0"><g style="color:${col(a.couleur)}">${PIC[a.picto]}</g>
     <g id="accx${k}" opacity="0"><path d="M-80 -80 L80 80 M80 -80 L-80 80" stroke="var(--signal)" stroke-width="16" stroke-linecap="round"/></g></g>`).join('');
  if (TL.eclate) buildEclate();
  if (TL.accroche) $('acr').innerHTML = TL.accroche.map(l => `<div class="l"><span>${l.map(w => w.c ? `<b class="${w.c}">${esc(w.t)}</b>` : esc(w.t)).join(' ')}</span></div>`).join('');
  $('cards').innerHTML = TL.cards.map((c, k) => `<div class="card" id="card${k}">${cardHTML(c, k)}</div>`).join('');
  TL.cards.forEach((c, k) => { if (MT.ech && !['conseil', 'abonnement'].includes(c.type)) $('card' + k).dataset.ech = MT.ech; });
}

function buildEclate() {
  const O = TL.eclate.obj, tr = O.trait || 11;
  $('hero').innerHTML = ''; $('heroGlow').innerHTML = '';
  let h = `<g id="eclIn" transform="translate(540 880) scale(${O.echelle || 1})">`;
  h += `<circle id="eRing" r="10" fill="none" stroke="var(--papier)" stroke-width="6" opacity="0"/>`;
  O.pieces.forEach((p, j) => {
    h += `<path id="eG${j}" d="M${p.ancre[0]} ${p.ancre[1]} l${p.d[0]} ${p.d[1]}" stroke="var(--papier)" stroke-width="3" stroke-dasharray="10 12" fill="none" opacity="0"/>`;
  });
  O.pieces.forEach((p, j) => {
    h += `<g id="eP${j}" style="color:var(--papier)"><g fill="none" stroke="currentColor" stroke-width="${tr}" stroke-linecap="round" stroke-linejoin="round">${p.svg}</g>
      <circle id="eR${j}" r="20" fill="none" stroke="var(--signal)" stroke-width="6" opacity="0"/></g>`;
  });
  O.pieces.forEach((p, j) => {
    const ax = p.ancre[0] + p.d[0], ay = p.ancre[1] + p.d[1], sg = p.lab[0] < ax ? -1 : 1;
    const ex = p.lab[0] - sg * 16, anc = sg < 0 ? 'end' : 'start';
    h += `<g id="eL${j}" opacity="0"><path id="eLl${j}" d="M${ax} ${ay} L${ex} ${p.lab[1] - 18} L${p.lab[0] - sg * 4} ${p.lab[1] - 18}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" stroke="var(--papier)" stroke-width="4" fill="none"/>
      <circle cx="${ax}" cy="${ay}" r="8" fill="var(--papier)"/>
      <text id="eLt${j}" class="lbl" x="${p.lab[0]}" y="${p.lab[1]}" text-anchor="${anc}"></text>
      <text id="eLs${j}" class="lbs" x="${p.lab[0]}" y="${p.lab[1] + 38}" text-anchor="${anc}"></text></g>`;
  });
  $('ecl').innerHTML = h + '</g>';
}

function renderEclate(t, by) {
  const O = TL.eclate.obj, W = TL.eclate.win.find(w => t >= w.a && t < w.b);
  $('ecl').setAttribute('transform', `translate(0 ${by.toFixed(2)})`);
  const ring = $('eRing');
  O.pieces.forEach((p, j) => {
    let k = 0, lo = 0, fk = 0;
    if (W) {
      const s0 = W.a + 0.12 * j;
      k = spring(seg(t, s0, s0 + 0.75)) * (1 - eIO(seg(t, W.b - 0.75 + 0.04 * j, W.b - 0.05)));
      lo = seg(t, s0 + 0.55, s0 + 0.75) * (1 - seg(t, W.b - 1.05, W.b - 0.8));
      if (W.focus) fk = seg(t, W.focus.t, W.focus.t + 0.25) * (1 - seg(t, W.b - 1.15, W.b - 0.9));
      const lt = seg(t, s0 + 0.7, s0 + 1.0), ls = seg(t, s0 + 0.9, s0 + 1.3);
      $('eLl' + j).setAttribute('stroke-dashoffset', (1 - eOut(seg(t, s0 + 0.55, s0 + 0.8))).toFixed(3));
      $('eLt' + j).textContent = p.label.slice(0, Math.ceil(p.label.length * lt));
      $('eLs' + j).textContent = (p.sous || '').slice(0, Math.ceil((p.sous || '').length * ls));
    }
    const key = W && W.focus && W.focus.piece === p.id;
    const rot = (j % 2 ? 3 : -3) * k;
    const g = $('eP' + j);
    g.setAttribute('transform', `translate(${(p.d[0] * k).toFixed(2)} ${(p.d[1] * k).toFixed(2)}) rotate(${rot.toFixed(2)} ${p.ancre[0]} ${p.ancre[1]})`);
    g.style.color = key && fk > 0.4 ? 'var(--signal)' : 'var(--papier)';
    g.setAttribute('opacity', (key ? 1 : 1 - 0.65 * fk).toFixed(3));
    $('eG' + j).setAttribute('opacity', (0.3 * clamp(k) * (1 - fk)).toFixed(3));
    $('eL' + j).setAttribute('opacity', (lo * (key ? 1 : 1 - 0.7 * fk)).toFixed(3));
    const R = $('eR' + j);
    if (key && fk > 0) {
      const pt = (p.points && Object.values(p.points)[0]) || p.ancre, ph = ((t - W.focus.t) % 0.8) / 0.8;
      R.setAttribute('cx', pt[0]); R.setAttribute('cy', pt[1]);
      R.setAttribute('r', (16 + 46 * eOut(ph)).toFixed(1)); R.setAttribute('opacity', ((1 - ph) * fk).toFixed(3));
    } else R.setAttribute('opacity', 0);
  });
  if (W) {
    const q = seg(t, W.a, W.a + 0.55);
    ring.setAttribute('r', (40 + 520 * eOut(q)).toFixed(1)); ring.setAttribute('opacity', (q > 0 && q < 1 ? 0.55 * (1 - q) : 0).toFixed(3));
  } else ring.setAttribute('opacity', 0);
}

// Phrase en cours et fond de la phrase (montage « affiche » : nuit, puis crème / couleur en alternance, retour à nuit pour la boucle)
const ACCENTS = ['a-rouge', 'a-bleu', 'a-vert'];
function phraseAt(t) { let i = 0; TL.phrases.forEach((p, k) => { if (t >= p.a - 0.12) i = k; }); return i; }
function fondClasse(i) {
  if (i === 0 || i === TL.phrases.length - 1) return '';
  return i % 2 ? ACCENTS[(TL.variante || 0) % 3] : 'a-creme';
}
function decor(t) {
  if (MT.nom === 'plan') {                                     // cotes et cercles de dessin technique
    const a = (t * 14).toFixed(2), k = eOut(seg(t, 0, 0.8));
    const g = (r, d, s) => `<circle cx="540" cy="930" r="${r}" fill="none" stroke="var(--papier)" stroke-opacity="0.4" stroke-width="3" stroke-dasharray="${d}" transform="rotate(${s * a} 540 930)"/>`;
    const x = (t < 0.02 ? 1 : 0.6 + 0.4 * k) * 400;
    return g(345, '26 16', 1) + g(385, '4 18', -1) + `<g stroke="var(--papier)" stroke-opacity="0.65" stroke-width="3" fill="none">
      <path d="M${540 - x} 1290 H${540 + x} M${540 - x} 1272 v36 M${540 + x} 1272 v36"/><path d="M540 500 V1330 M110 930 H970" stroke-opacity="0.2" stroke-dasharray="30 10 6 10"/></g>`;
  }
  if (MT.nom === 'bd' && TL.scene !== 'route' && !TL.eclate) {  // éclat de bande dessinée derrière l'objet
    const X = TL.scene === 'personne' ? (TL.variante % 2 ? 365 : 715) : 540, Y = TL.scene === 'personne' ? 905 : 820;
    let p = ''; for (let i = 0; i < 28; i++) { const r = i % 2 ? 235 : 330 + 24 * Math.sin(t * 5 + i), an = i / 28 * Math.PI * 2 + t * 0.25; p += `${(X + r * Math.cos(an)).toFixed(1)},${(Y + r * Math.sin(an)).toFixed(1)} `; }
    return `<polygon points="${p}" fill="#FFFDF4" stroke="var(--papier)" stroke-width="7" stroke-linejoin="round"/>`;
  }
  return '';
}

function transAt(t) {
  for (const tr of TL.trans || []) if (t >= tr.t && t < tr.t + 0.34) return [tr, seg(t, tr.t, tr.t + 0.34)];
  return [null, 0];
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
  const n = /^([^\d]*)(\d[\d\s.,]*\d|\d)(.*)$/.exec(txt);
  if (n) {
    const raw = n[2].replace(/\s/g, ''), dec = raw.includes(',') ? raw.split(',')[1].length : 0;
    const fin = parseFloat(raw.replace(',', '.'));
    if (fin < 20 || k >= 1) return txt;                       // petit nombre : jamais une valeur fausse à l'écran (« 0 ans »)
    const v = fin * lerp(0.6, 1, k);
    return n[1] + v.toFixed(dec).replace('.', ',') + n[3];
  }
  return txt;
}

// sous-titres empilés : 1 à 3 lignes, chacune étirée sur toute la largeur
function pile(cap, W) {
  const L = W.map(w => w.t.length), n = W.length, long = L.reduce((a, b) => a + b, n - 1);
  const nb = Math.min(n, long <= 11 ? 1 : 2); let cut = n, best = 1e9;
  if (nb === 2) for (let i = 1; i < n; i++) { const a = L.slice(0, i).reduce((x, y) => x + y, i - 1), m = Math.max(a, long - a - 1); if (m < best) { best = m; cut = i; } }
  const ligne = P => '<div><span>' + P.map(w => w.c ? `<b class="${w.c}">${esc(w.t)}</b>` : esc(w.t)).join(' ') + '</span></div>';
  cap.innerHTML = '<div id="capIn">' + ligne(W.slice(0, cut)) + (cut < n ? ligne(W.slice(cut)) : '') + '</div>';
  cap.querySelectorAll('#capIn > div > span').forEach(e => { e.style.fontSize = Math.min(205, 100 * 930 / Math.max(1, e.offsetWidth)).toFixed(1) + 'px'; });
  cap.dataset.fit = 1;
}

let curCap = -1;
function render(t) {
  if (t >= TL.dur - TL.loop_t) t = 0;                         // fin = image 0 (boucle)
  let [fx, fy, s] = camAt(t); const [kx, ky] = shake(t);
  const [TR, tp] = transAt(t), iph = phraseAt(t);
  if (MT.cam !== 1) { fx = lerp(540, fx, Math.min(1, MT.cam)); fy = lerp(900, fy, Math.min(1, MT.cam)); s = 1 + (s - 1) * MT.cam; }
  const rotDe = i => i === 0 || i === TL.phrases.length - 1 ? 0 : (i % 2 ? 1 : -1) * MT.rot;
  const rot = MT.rot && !TL.eclate ? lerp(rotDe(Math.max(0, iph - 1)), rotDe(iph), eOut(seg(t, TL.phrases[iph].a - 0.12, TL.phrases[iph].a + 0.35))) : 0;
  if (MT.fonds) document.querySelector('.frame').className = 'frame m-affiche ' + fondClasse(iph);
  if (TR) s *= 1 + (TR.k === 'flash' ? 0.08 : 0.04) * (1 - eOut(tp));
  document.querySelectorAll('#trans i').forEach((b, i) => {
    const x = TR && TR.k === 'wipe' ? lerp(-1500, 1500, eIO(clamp(tp * 1.3 - i * 0.12))) : -3000;
    b.style.transform = `translateX(${x.toFixed(1)}px) skewX(-18deg)`;
    if (MT.nom === 'papier') b.style.transform = `translateX(${(TR && i === 0 ? lerp(1250, -1250, eIO(tp)) : -3000).toFixed(1)}px) rotate(-2deg)`;      // une feuille passe
    if (MT.nom === 'plan') b.style.transform = `translate(${TR && i < 2 ? 0 : -3000}px, ${lerp(-60, 980, tp).toFixed(1)}px)`;                               // ligne de scanner
    if (MT.nom === 'affiche') b.style.transform = 'translateX(-3000px)';                                                                                // coupe franche
    if (MT.nom === 'bd') b.style.transform = `translateX(${(TR ? lerp(-1700, 1700, eIO(clamp(tp * 1.35 - i * 0.14))) : -3000).toFixed(1)}px) skewX(${i % 2 ? 24 : -24}deg)`;
  });
  $('flash').style.opacity = TR && TR.k === 'flash' && MT.nom === 'nuit' ? (0.22 * (1 - eOut(tp))).toFixed(3) : 0;
  $('cam').setAttribute('transform', `translate(${(540 + kx).toFixed(2)} ${(900 + ky).toFixed(2)}) rotate(${rot.toFixed(3)}) scale(${s.toFixed(4)}) translate(${(-fx).toFixed(2)} ${(-fy).toFixed(2)})`);
  const by = Math.sin(t * 2 * Math.PI * 9 / TL.dur) * 5;
  $('hero').setAttribute('transform', `translate(0 ${by.toFixed(2)})`);
  const H = hudAt(t);
  const gcol = H ? col(H.couleur) : COL.menthe;
  const glow = 0.22 * (0.85 + 0.15 * Math.sin(t * 2 * Math.PI * 18 / TL.dur));
  $('heroGlow').setAttribute('transform', `translate(0 ${by.toFixed(2)})`);
  const choc = TL.choc ?? 1e9, dk = t - choc;
  if (TL.scene && !TL.eclate) {                              // décor animé + personnage ; l'objet suit la scène
    const S = scene(t, { type: MT.solo ? 'solo' : TL.scene, y: MT.solo && MT.solo[0], s: MT.solo && MT.solo[1], miroir: TL.variante % 2, choc, fin0: TL.fin0, etat: H && H.couleur });
    $('fond').innerHTML = S.fond + decor(t); $('avant').innerHTML = S.avant;
    const q = S.objet, z = q.s / 2.5 * (dk >= 0 && dk < 0.6 ? 1 + 0.28 * Math.exp(-dk * 7) : 1);
    const tr = `translate(${q.x.toFixed(2)} ${q.y.toFixed(2)}) rotate(${q.r.toFixed(2)}) scale(${z.toFixed(4)}) translate(-540 -880)`;
    $('hero').setAttribute('transform', tr); $('heroGlow').setAttribute('transform', tr);
    let r = '';
    if (dk >= 0 && dk < 0.8) for (let i = 0; i < 2; i++) { const u = clamp((dk - i * 0.14) / 0.6); if (u > 0 && u < 1) r += `<circle cx="${q.x.toFixed(1)}" cy="${q.y.toFixed(1)}" r="${(140 + 330 * eOut(u)).toFixed(1)}" fill="none" stroke="var(--signal)" stroke-width="${(16 * (1 - u)).toFixed(1)}"/>`; }
    $('choc').innerHTML = r;
  }
  if (TL.eclate) renderEclate(t, by);
  if (MT.pile) {                                               // la grande carte prend la place de l'objet
    const gros = TL.cards.filter(c => !['conseil', 'abonnement'].includes(c.type)).reduce((m, c) => Math.max(m, win(t, c.a, c.b, 0.1, 0.15)), 0);
    $('hero').setAttribute('opacity', (1 - gros).toFixed(3)); $('heroGlow').style.visibility = gros > 0.05 ? 'hidden' : '';
  }
  $('heroGlow').style.color = gcol; $('heroGlow').setAttribute('opacity', glow.toFixed(3));
  // accessoires
  TL.acc.forEach((a, k) => {
    const o = win(t, a.a, a.b, 0.25, 0.35), mir = TL.scene === 'personne' && !MT.solo && TL.variante % 2,
      x = MT.solo ? (a.cote === 'gauche' ? 215 : 865) : mir ? (a.cote === 'gauche' ? 210 : 580) : a.cote === 'gauche' ? (TL.scene ? 500 : 250) : 870, y = 640 + Math.sin(t * 3 + k) * 6;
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
      spk += `<circle cx="${(540 + Math.cos(an) * r).toFixed(1)}" cy="${(860 + Math.sin(an) * r * 0.75 - 30 * k).toFixed(1)}" r="${(8 * (1 - k)).toFixed(2)}" fill="var(--menthe)"/>`;
    }
  }
  $('sparks').innerHTML = spk;
  // cartes
  TL.cards.forEach((c, k) => {
    const el = $('card' + k), o = win(t, c.a, c.b, 0.08, c.type === 'abonnement' ? 0.25 : 0.15);
    el.style.opacity = o.toFixed(3); el.style.transform = `scale(${(pop(t, c.a) * (el.dataset.ech || 1)).toFixed(3)})`;
    if (o <= 0) return;
    if (c.type === 'etude' && c.tampon) {
      const k2 = eOut(seg(t, c.a + 0.9, c.a + 1.05)), sg = $('stamp' + k);
      sg.setAttribute('opacity', k2.toFixed(2));
      sg.setAttribute('transform', `translate(560 360) scale(${(1.5 - 0.5 * k2).toFixed(3)}) translate(-560 -360)`);
    }
    if (c.type === 'chiffre' && c.compteur) $('val' + k).textContent = countTo(c.valeur, eOut(seg(t, c.a, c.a + 0.55)));
    if (c.type === 'jauge') {
      const kk = eOut(seg(t, c.a, c.a + 0.7));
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
  $('cursor').style.transform = `translate(${lerp(1000, 840, ck).toFixed(1)}px, ${(lerp(1000, MT.curY, ck) + tap).toFixed(1)}px) scale(${tap ? 0.94 : 1})`;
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
  // titre d'accroche : lisible en entier dès l'image 0 (la moitié des gens partent avant 3 s)
  if (TL.accroche) {
    const el = $('acr'), o = t < 0.02 ? 1 : 1 - seg(t, TL.acr_b - 0.15, TL.acr_b);
    if (!el.dataset.ok) { el.querySelectorAll('.l span').forEach(s => { s.style.fontSize = Math.min(150, 150 * 960 / Math.max(1, s.offsetWidth)).toFixed(1) + 'px'; }); el.dataset.ok = 1; }
    el.style.opacity = o.toFixed(3);
    el.style.transform = `scale(${(1 + (dk >= 0 && dk < 0.6 ? 0.07 * Math.exp(-dk * 7) : 0)).toFixed(4)})`;
  }
  // sous-titres
  let ci = 0; for (let i = 0; i < TL.caps.length; i++) if (t >= TL.caps[i].t) ci = i;
  const cap = $('cap');
  if (ci !== curCap) {
    curCap = ci;
    if (MT.pile) pile(cap, TL.caps[ci].w); else {
    cap.innerHTML = '<span class="w" id="capIn">' + TL.caps[ci].w.map(w => w.c ? `<span class="${w.c}">${esc(w.t)}</span>` : esc(w.t)).join(' ') + '</span>';
    cap.dataset.fit = Math.min(1, 940 / Math.max(1, $('capIn').offsetWidth)).toFixed(4); }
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
