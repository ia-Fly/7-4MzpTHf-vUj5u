// Décors animés (19/12/2026) : remplacent l'icône seule, qui laissait l'image figée pendant les 3 premières secondes.
// Tout est fonction pure de t. Sol à y = 1240. Types : personne (défaut), couple, groupe, route.
const ENCRE = 'var(--papier)', ROUGE = 'var(--signal)', MENTHE = 'var(--menthe)';

let VARIANTE = 0;                                                                    // change la tête des personnages d'une vidéo à l'autre
const CH = `fill="var(--chev)" stroke="${ENCRE}" stroke-width="4" stroke-linejoin="round"`;
const COUPES = [
  `<path d="M-62 -8 C -66 -70, 52 -84, 62 -16 C 34 -46, -22 -48, -62 -8 Z" ${CH}/>`,
  `<path d="M-58 62 C -92 10, -84 -78, 2 -80 C 48 -80, 66 -44, 62 -18 C 34 -50, -6 -46, -30 -22 C -36 6, -30 36, -34 62 Z" ${CH}/>`,
  `<path d="M-62 -14 C -62 -84, 58 -84, 62 -22 Z" ${CH}/><path d="M34 -24 L104 -20 Q106 -10 94 -10 L34 -12 Z" ${CH}/>`,
  `<circle cx="-50" cy="-74" r="26" ${CH}/><path d="M-62 -2 C -70 -74, 48 -86, 62 -18 C 30 -38, -26 -44, -62 -2 Z" ${CH}/>`,
  `<path d="M-64 4 q-20 -22 0 -38 q-4 -26 22 -28 q10 -24 34 -12 q24 -14 36 8 q28 2 30 26 q12 8 6 22 q-30 -30 -66 -22 q-34 2 -62 44 Z" ${CH}/>`,
];

// Personnage : o = {x, s, dir (1 regarde à droite), mood ('neutre'|'choc'|'content'), arm:[x,y]|null, rouge, saut, blink}
function perso(t, o) {
  const d = o.dir || 1, s = o.s || 1.35, seed = o.seed || 0;
  const bl = ((t + 1.1 + seed * 0.7) % 2.9) < 0.11 ? 0.12 : 1;                      // clignement
  const sway = Math.sin(t * 2.1 + seed) * 2.2, br = Math.sin(t * 3 + seed) * 3;
  const body = o.rouge ? 'fill="var(--corpsr)" stroke="var(--signal)"' : 'fill="var(--corps)" stroke="var(--papier)"';
  const r = o.mood === 'choc' ? 12 : 8;
  const mouth = o.mood === 'choc' ? '<ellipse cx="24" cy="30" rx="10" ry="13" fill="var(--trou)" stroke="var(--papier)" stroke-width="4"/>'
    : `<path d="M8 ${o.mood === 'content' ? 24 : 30} Q 24 ${o.mood === 'content' ? 44 : 33} 40 ${o.mood === 'content' ? 24 : 30}" fill="none" stroke="var(--papier)" stroke-width="4.5" stroke-linecap="round"/>`;
  const brow = o.mood === 'choc' ? -36 : -25;
  let arm = '';
  if (o.arm) {                                                                       // main en coordonnées scène
    const hx = (o.arm[0] - o.x) / (s * d), hy = (o.arm[1] - (1240 - (o.saut || 0))) / s;
    const p = `M40 -225 Q ${(hx * 0.5 + 30).toFixed(1)} ${(hy * 0.5 - 60).toFixed(1)} ${hx.toFixed(1)} ${hy.toFixed(1)}`;
    arm = `<path d="${p}" fill="none" stroke="${o.rouge ? ROUGE : ENCRE}" stroke-width="34" stroke-linecap="round"/><path d="${p}" fill="none" stroke="${o.rouge ? 'var(--corpsr)' : 'var(--corps)'}" stroke-width="24" stroke-linecap="round"/>`;
  }
  return `<g transform="translate(${o.x} ${(1240 - (o.saut || 0)).toFixed(1)}) scale(${(s * d).toFixed(3)} ${s})" opacity="${o.o ?? 1}">
    <rect x="-66" y="${(-280 + br * 0.5).toFixed(1)}" width="132" height="${(280 - br * 0.5).toFixed(1)}" rx="52" ${body} stroke-width="5"/>
    <g transform="translate(0 ${(-352 + br).toFixed(1)}) rotate(${sway.toFixed(2)})">
      <circle r="62" fill="var(--tete)" stroke="${ENCRE}" stroke-width="5"/>
      ${COUPES[(VARIANTE + seed) % COUPES.length]}
      <ellipse cx="10" cy="-2" rx="${r}" ry="${(r * bl).toFixed(1)}" fill="${ENCRE}"/><ellipse cx="40" cy="-2" rx="${r}" ry="${(r * bl).toFixed(1)}" fill="${ENCRE}"/>
      ${o.mood === 'choc' ? `<circle cx="13" cy="0" r="5" fill="var(--pup)"/><circle cx="43" cy="0" r="5" fill="var(--pup)"/>` : ''}
      <path d="M0 ${brow} q10 -7 20 0 M31 ${brow} q10 -7 20 0" fill="none" stroke="${ENCRE}" stroke-width="4" stroke-linecap="round"/>${mouth}
    </g>${arm}</g>`;
}

let SANS_LAMPE = false;                                                              // montages de jour
function lampe(t, x = 540) {
  if (SANS_LAMPE) return '';
  const a = Math.sin(t * 1.3) * 2.5;
  return `<g transform="rotate(${a.toFixed(2)} ${x} 300)"><line x1="${x}" y1="300" x2="${x}" y2="560" stroke="${ENCRE}" stroke-opacity="0.4" stroke-width="4"/>
    <polygon points="${x - 30},600 ${x + 30},600 ${x + 270},1240 ${x - 270},1240" fill="${ENCRE}" opacity="0.06"/>
    <path d="M${x - 42} 600 L${x + 42} 600 L${x + 22} 552 L${x - 22} 552 Z" fill="var(--lampe)" stroke="${ENCRE}" stroke-width="4"/></g>`;
}
const FOND_PIECE = `<g opacity="0.55" fill="var(--fen)" stroke="${ENCRE}" stroke-opacity="0.5" stroke-width="3">
  <rect x="40" y="640" width="150" height="190"/><line x1="115" y1="640" x2="115" y2="830"/><line x1="40" y1="735" x2="190" y2="735"/>
  <line x1="860" y1="1010" x2="1080" y2="1010" stroke-width="4"/><rect x="880" y="940" width="44" height="70"/><rect x="934" y="920" width="30" height="90"/><circle cx="1010" cy="984" r="25"/></g>`;

function route(t, v) {                                                               // route qui défile sous la voiture
  let h = '';
  for (let i = 0; i < 6; i++) {
    const x = 1500 - ((t * v * 0.45 + i * 420) % 2520);
    h += `<g opacity="0.5" stroke="${ENCRE}" stroke-width="5" fill="none"><path d="M${x.toFixed(1)} 1130 V700 q0 -30 40 -30 h40"/><path d="M${(x + 80).toFixed(1)} 662 h36 v16 h-36 z" fill="${ENCRE}"/></g>`;
  }
  h += `<rect x="-800" y="1130" width="2700" height="170" fill="var(--sol)"/><line x1="-800" y1="1130" x2="1900" y2="1130" stroke="${ENCRE}" stroke-width="5"/>`;
  for (let i = 0; i < 9; i++) {
    const x = 1700 - ((t * v + i * 290) % 2610);
    h += `<rect x="${x.toFixed(1)}" y="1204" width="150" height="14" rx="4" fill="${ENCRE}" opacity="0.75"/>`;
  }
  for (let i = 0; i < 5; i++) {
    const x = 1600 - ((t * v * 1.5 + i * 610) % 2600);
    h += `<line x1="${x.toFixed(1)}" y1="${770 + i * 62}" x2="${(x + 170).toFixed(1)}" y2="${770 + i * 62}" stroke="${ENCRE}" stroke-opacity="0.28" stroke-width="5" stroke-linecap="round"/>`;
  }
  return h;
}

// Renvoie {fond, avant, objet:{x,y,s,r}} ; c = {type, choc (s), fin0 (fin de l'accroche), etat (couleur HUD), carte (bool)}
function scene(t, c) {
  const k = Math.max(0, t - c.choc), fort = t >= c.choc && t < c.fin0 + 0.4;
  const saut = t >= c.choc ? 46 * Math.abs(Math.sin(Math.min(k, 0.42) / 0.42 * Math.PI)) : 0;
  const mood = fort ? 'choc' : c.etat === 'menthe' ? 'content' : c.etat === 'rouge' && t > c.fin0 ? 'choc' : 'neutre';
  const secoue = fort ? Math.sin(t * 46) * 7 * Math.exp(-k * 3) : 0;
  if (c.type === 'route') return {
    fond: route(t, 1150), avant: '',
    objet: { x: 540 + Math.sin(t * 1.7) * 26, y: 985 + Math.sin(t * 17) * 4 - saut * 0.5, s: 2.7, r: Math.sin(t * 2.3) * 1.1 + secoue * 0.5 } };
  if (c.type === 'couple') {
    const ec = 26 * Math.min(1, k * 4) * (fort ? 1 : 0);
    return { fond: FOND_PIECE + lampe(t), objet: { x: 540, y: 800 + Math.sin(t * 2.4) * 12 - saut, s: 1.05 * (1 + 0.05 * Math.sin(t * 5)), r: secoue },
      avant: perso(t, { x: 270 - ec, dir: 1, mood, saut, arm: [420, 1050 + Math.sin(t * 5) * 34], seed: 0 }) +
             perso(t, { x: 810 + ec, dir: -1, mood, saut: saut * 0.7, arm: [660, 1050 + Math.cos(t * 4.3) * 34], seed: 2, rouge: true }) };
  }
  if (c.type === 'groupe') {
    let h = '';
    [[150, 1.05], [330, 1.2], [750, 1.2], [930, 1.05]].forEach(([x, s], i) => {
      const e = Math.min(1, Math.max(0, (t - 0.15 - i * 0.28) / 0.3)), o = i === 1 || t < 0.02 ? 1 : e;
      h += perso(t, { x, s, dir: x < 540 ? 1 : -1, mood, saut: saut * (1 - i * 0.15) + (1 - o) * -60, seed: i, rouge: i === 2, o });
    });
    return { fond: FOND_PIECE + lampe(t), avant: h, objet: { x: 540, y: 850 + Math.sin(t * 2.2) * 12 - saut, s: 1.35, r: secoue } };
  }
  if (c.type === 'solo') return { fond: '', avant: '',                                 // montages « plan » et « affiche » : l'objet seul, en grand
    objet: { x: 540 + Math.sin(t * 1.4) * 14, y: c.y + Math.sin(t * 2.2) * 12 - saut * 0.6, s: c.s * (1 + 0.03 * Math.sin(t * 3.1)), r: Math.sin(t * 1.7) * 5 + secoue } };
  // personne : tient / montre l'objet (un épisode sur deux est en miroir)
  const mi = c.miroir ? x => 1080 - x : x => x, sg = c.miroir ? -1 : 1;
  const ox = 715 + Math.sin(t * 1.9) * 12, oy = 905 + Math.sin(t * 2.6) * 18 - saut * 0.8;
  return { fond: (c.miroir ? `<g transform="translate(1080 0) scale(-1 1)">${FOND_PIECE}</g>` : FOND_PIECE) + lampe(t, mi(700)),
    objet: { x: mi(ox), y: oy, s: 1.95 * (1 + 0.03 * Math.sin(t * 4)), r: sg * Math.sin(t * 2.1) * 4 + secoue },
    avant: perso(t, { x: mi(270), dir: sg, s: 1.4, mood, saut, arm: [mi(ox - 175), oy + 95 + Math.sin(t * 6) * 10] }) };
}
