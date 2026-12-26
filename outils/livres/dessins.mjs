/* Illustrations des livres, dessinées en SVG. Chaque fonction reçoit { l, h, a (attributs), c (couleurs du livre) }. */
const hasard = (g) => () => { g = (g + 0x6d2b79f5) | 0; let t = Math.imul(g ^ (g >>> 15), 1 | g); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const n1 = (x) => Math.round(x * 10) / 10;
const rect = (x, y, l, h, f, r = 0, p = '') => `<rect x="${n1(x)}" y="${n1(y)}" width="${n1(l)}" height="${n1(h)}" rx="${r}" fill="${f}" ${p}/>`;
const rond = (x, y, r, f, p = '') => `<circle cx="${n1(x)}" cy="${n1(y)}" r="${n1(r)}" fill="${f}" ${p}/>`;
const trait = (d, c, e = 2, p = '') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${e}" stroke-linecap="round" stroke-linejoin="round" ${p}/>`;
const forme = (d, f, p = '') => `<path d="${d}" fill="${f}" ${p}/>`;
const svg = (l, h, s) => `<svg viewBox="0 0 ${n1(l)} ${n1(h)}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">${s}</svg>`;
let nDegrade = 0;
const degrade = (couleurs, sens = 'v') => { const id = `g${++nDegrade}`; return [`url(#${id})`, `<linearGradient id="${id}" x1="0" y1="0" x2="${sens === 'v' ? 0 : 1}" y2="${sens === 'v' ? 1 : 0}">${couleurs.map((c, i) => `<stop offset="${i / (couleurs.length - 1)}" stop-color="${c}"/>`).join('')}</linearGradient>`]; };

/** Rangée d'immeubles posée sur `sol`. Les fenêtres restent dans la façade. */
function ville({ l, sol, haut, mur, lum = '', graine = 1, min = 34, max = 74, part = .45, taille = 7 }) {
  const r = hasard(graine); let s = '', x = -10;
  while (x < l) {
    const w = min + r() * (max - min), h = haut * (.45 + r() * .55), y = sol - h;
    s += rect(x, y, w + .6, h + 2, mur);
    const toit = r();
    if (toit < .25) s += rect(x + w * .3, y - 12, w * .35, 13, mur);
    else if (toit < .5) s += rect(x + w * .5, y - 26, 2.5, 27, mur);
    else if (toit < .62) s += forme(`M${n1(x)} ${n1(y + 1)}l${n1(w)} -${n1(w * .35)}v${n1(w * .35)}z`, mur);
    if (lum) {
      const nx = Math.floor((w - 10) / (taille * 1.9)), dx = (w - nx * taille * 1.9 + taille * .9) / 2;
      for (let j = 0; j * taille * 2.3 < h - 22; j++) for (let i = 0; i < nx; i++) if (r() < part) s += rect(x + dx + i * taille * 1.9, y + 12 + j * taille * 2.3, taille, taille * 1.25, lum, 1, `opacity="${n1(.45 + r() * .55)}"`);
    }
    x += w + (r() < .2 ? 8 : 0);
  }
  return s;
}
const etoiles = (l, h, n, c, g = 3) => { const r = hasard(g); let s = ''; for (let i = 0; i < n; i++) s += rond(r() * l, r() * h, .7 + r() * 1.3, c, `opacity="${n1(.35 + r() * .65)}"`); return s; };
const feuille = (x, y, t, angle, f, large = .36) => `<path transform="translate(${n1(x)} ${n1(y)}) rotate(${n1(angle)})" d="M0 0C${n1(t * .25)} ${n1(-t * large)} ${n1(t * .75)} ${n1(-t * large * .8)} ${n1(t)} 0C${n1(t * .75)} ${n1(t * large * .8)} ${n1(t * .25)} ${n1(t * large)} 0 0Z" fill="${f}"/>`;

const D = {};

/* --- Le dernier métro --- */
D.quai = ({ l, h }) => {
  const [f, d] = degrade(['#141a33', '#26305a']);
  let s = `<defs>${d}</defs>${rect(0, 0, l, h, f)}`;
  for (let j = 0; j < 12; j++) for (let i = 0; i < 12; i++) if (!(i === 7 && j === 2)) s += rect(i * l / 12 + 2, 40 + j * 20, l / 12 - 4, 16, '#ffffff', 2, `opacity=".${10 + (i * 7 + j * 3) % 6}"`);
  s += rect(0, 300, l, 190, '#e8ecf4', 14) + rect(0, 318, l, 6, '#ff8a4c') + rect(0, 452, l, 38, '#aeb8cf');
  for (let i = 0; i < 4; i++) s += rect(18 + i * 122, 340, 92, 78, '#ffd98a', 10);
  s += rect(208, 332, 62, 158, '#cfd7e6', 6) + rect(214, 340, 24, 84, '#ffd98a', 5) + rect(241, 340, 24, 84, '#ffd98a', 5);
  s += rond(318, 388, 11, '#2b3357') + forme('M298 418c2-24 38-24 40 0z', '#2b3357') + forme('M70 418v-16h20v16z', '#8c5a3a') + feuille(80, 402, 30, -120, '#3f7a57') + feuille(80, 402, 30, -60, '#4f9a6b') + feuille(80, 402, 32, -90, '#5cb07c');
  s += rect(0, 490, l, h - 490, '#3a4470') + rect(0, 500, l, 9, '#ffcf5a') + rect(0, h - 90, l, 90, '#10142a');
  s += trait(`M0 ${h - 56}H${l}M0 ${h - 24}H${l}`, '#6f7aa6', 4);
  s += rect(150, 120, 180, 46, '#10142a', 6) + `<text x="240" y="152" text-anchor="middle" font-family="IBM Plex Mono" font-size="26" fill="#ffb25a">23:47</text>`;
  s += forme('M392 575c0-32 34-32 34 0v52h-34z', '#ff8a4c') + rond(409, 536, 14, '#f3c9a5') + forme('M394 534c2-20 30-20 30 0-8-5-22-5-30 0z', '#1a1f38') + rect(394, 625, 11, 42, '#1a1f38', 3) + rect(413, 625, 11, 42, '#1a1f38', 3);
  return svg(l, h, s);
};
D.jardin = ({ l, h }) => {
  const [f, d] = degrade(['#1a2350', '#24487a', '#3a7d7a']);
  let s = `<defs>${d}</defs>${rect(0, 0, l, h, f)}` + forme(`M0 0H${l}V200Q${l / 2} 40 0 200Z`, '#141a3c') + etoiles(l, 130, 46, '#ffe7a3', 8);
  s += forme(`M190 60H290L390 ${h - 130}H90Z`, '#fff6cf', 'opacity=".22"') + `<ellipse cx="240" cy="${h - 130}" rx="150" ry="24" fill="#fff6cf" opacity=".45"/>`;
  s += rect(0, h - 130, l, 130, '#dcd6c4') + rect(0, h - 130, l, 6, '#f6f1e2') + rect(0, h - 44, l, 44, '#20263f') + trait(`M0 ${h - 22}H${l}`, '#7a86ab', 4);
  const r = hasard(5);
  for (const x of [20, 70, 420, 466]) for (let i = 0; i < 11; i++) s += feuille(x, h - 128, 120 + r() * 90, -90 + (i - 5) * 15 + r() * 8, ['#2f6b55', '#3d8768', '#56a57c'][i % 3], .1);
  s += rect(232, h - 330, 14, 202, '#6b4a34', 5);
  for (let i = 0; i < 40; i++) { const a = r() * 6.28, q = Math.sqrt(r()) * 78; s += rond(239 + Math.cos(a) * q * 1.15, h - 360 + Math.sin(a) * q, 20 + r() * 12, ['#2f7a55', '#3f9163', '#59ad76'][i % 3]); }
  for (let i = 0; i < 11; i++) s += rond(239 + (r() - .5) * 150, h - 360 + (r() - .5) * 120, 8, '#ffd23f');
  s += rect(320, h - 164, 84, 10, '#7a5a40', 3) + rect(328, h - 156, 8, 28, '#5a4230') + rect(388, h - 156, 8, 28, '#5a4230') + forme(`M322 ${h - 164}q20 -10 40 0z`, '#59ad76');
  return svg(l, h, s);
};

/* --- Le guide des toits --- */
D.toits = ({ l, h }) => {
  const [f, d] = degrade(['#ff9a5c', '#ffc98a', '#ffe9c9']);
  let s = `<defs>${d}</defs>${rect(0, 0, l, h, f)}${rond(350, 170, 62, '#fff4dc')}`;
  s += ville({ l, sol: h, haut: h * .62, mur: '#f0a37c', graine: 4 }) + ville({ l, sol: h, haut: h * .48, mur: '#c9665a', lum: '#ffd9a0', graine: 9, part: .25 }) + ville({ l, sol: h, haut: h * .3, mur: '#5d3350', lum: '#ffc46b', graine: 14, min: 60, max: 110, part: .4 });
  s += rect(0, h - 60, l, 60, '#2c1d38') + trait(`M0 ${h - 96}H${l}`, '#2c1d38', 4) + Array.from({ length: 13 }, (_, i) => rect(i * 40, h - 96, 3, 40, '#2c1d38')).join('');
  s += forme(`M110 ${h - 60}l6-52q14-10 28 0l6 52z`, '#2ab3b0') + rond(130, h - 126, 13, '#2c1d38') + trait(`M144 ${h - 104}l34 -16`, '#2ab3b0', 9);
  return svg(l, h, s);
};
D.passerelle = ({ l, h }) => {
  const [f, d] = degrade(['#bfe3ea', '#f5f0e2']);
  let s = `<defs>${d}</defs>${rect(0, 0, l, h, f)}` + ville({ l, sol: h, haut: h * .42, mur: '#a9ccd4', graine: 21 });
  for (const [x, c] of [[-20, '#33506b'], [l - 110, '#28415a']]) { s += rect(x, 40, 130, h, c); for (let j = 0; j < 22; j++) for (let i = 0; i < 4; i++) s += rect(x + 24 + i * 23, 60 + j * 30, 13, 17, (i * 5 + j * 3) % 4 ? '#5f8099' : '#ffd98a', 1); }
  s += rect(100, 250, l - 200, 26, '#e0432e') + trait(`M108 210H${l - 108}`, '#e0432e', 5);
  for (let x = 118; x < l - 110; x += 24) s += trait(`M${x} 212V250M${x} 250l24 -38`, '#e0432e', 3);
  s += rect(l / 2 - 24, 252, 48, 22, '#d9f6fb') + rond(200, 186, 11, '#28415a') + rect(190, 197, 20, 38, '#ffb23f', 7) + rect(192, 233, 7, 18, '#28415a') + rect(201, 233, 7, 18, '#28415a');
  s += [[150, 110], [190, 90], [300, 130]].map(([x, y]) => trait(`M${x} ${y}q8 -9 14 0q6 -9 14 0`, '#33506b', 2.5)).join('');
  return svg(l, h, s);
};

/* --- Ramen --- */
D.bol = ({ l, h, a }) => {
  const miso = a.type === 'miso', cx = l / 2, cy = h * .47, R = l * .4;
  const [f, d] = degrade(miso ? ['#e9a13b', '#c9761f'] : ['#b5692c', '#8a4518']);
  let s = `<defs>${d}<clipPath id="b${a.type}"><circle cx="${cx}" cy="${cy}" r="${R * .85}"/></clipPath></defs>${rect(0, 0, l, h, miso ? '#273a5e' : '#b5382a')}`;
  for (let i = -8; i < 24; i++) s += trait(`M${i * 40} 0L${i * 40 - 260} ${h}`, '#ffffff', 1.2, 'opacity=".07"');
  s += rond(cx + 7, cy + 13, R + 2, '#000', 'opacity=".22"') + rond(cx, cy, R, miso ? '#f1e4cb' : '#20222e') + rond(cx, cy, R * .93, miso ? '#c94b32' : '#f6efe0') + rond(cx, cy, R * .85, f);
  let g = ''; const r = hasard(miso ? 4 : 2);
  for (let k = 0; k < 4; k++) for (let i = 0; i < 9; i++) { const y0 = cy - 70 + k * 46 + i * 5; g += trait(`M${cx - 150 + k * 22} ${y0}q55 ${-38 + k * 8} 105 0t105 ${4 + k * 3}t90 -8`, i % 2 ? '#ffe7a8' : '#f4cf7c', 4); }
  for (let i = 0; i < 26; i++) g += rond(cx + (r() - .5) * R * 1.7, cy + (r() - .5) * R * 1.7, 2 + r() * 5, '#ffd98a', 'opacity=".55"');
  s += `<g clip-path="url(#b${a.type})">${g}</g>`;
  const oeuf = (x, y, t) => `<g transform="translate(${x} ${y}) rotate(${t})"><ellipse rx="35" ry="28" fill="#d8b48a"/><ellipse rx="32" ry="25" fill="#fff6e6"/><circle r="15" fill="#ff9a1f"/><circle cx="-4" cy="-5" r="5" fill="#ffc65c"/></g>`;
  s += oeuf(cx + 62, cy - 52, 20) + oeuf(cx + 92, cy + 12, 70);
  if (miso) {
    for (let i = 0; i < 42; i++) { const t = r() * 6.3, q = Math.sqrt(r()) * 50; s += `<rect x="${n1(cx - 72 + Math.cos(t) * q)}" y="${n1(cy - 50 + Math.sin(t) * q * .8)}" width="11" height="9" rx="4" fill="${i % 3 ? '#ffd12e' : '#ffe06b'}"/>`; }
    s += `<rect x="${cx - 18}" y="${cy + 26}" width="42" height="34" rx="5" fill="#fff1a8" transform="rotate(-12 ${cx} ${cy + 40})"/>`;
    for (let i = 0; i < 9; i++) s += trait(`M${cx - 110 + i * 9} ${cy + 74 - i * 2}q16 -26 34 -6`, '#fffbe9', 5) + rond(cx - 110 + i * 9, cy + 74 - i * 2, 4.5, '#ffe98a');
  } else {
    s += forme(`M${cx - 142} ${cy - 128}l70 -18l24 84l-72 18z`, '#16362c') + forme(`M${cx - 116} ${cy - 118}l66 2l-8 82l-66 -6z`, '#1f4a3b');
    for (const [x, y] of [[-70, 54], [-20, 78]]) s += `<g transform="translate(${cx + x} ${cy + y}) rotate(-14)"><ellipse rx="48" ry="34" fill="#b9694a"/><ellipse rx="42" ry="28" fill="#e2a184"/><path d="M-30 4q14 -20 30 -4t30 -6" stroke="#f9dccb" stroke-width="6" fill="none" stroke-linecap="round"/></g>`;
  }
  for (let i = 0; i < 16; i++) { const x = cx + 12 + (r() - .5) * 92, y = cy + 2 + (r() - .5) * 60; s += `<circle cx="${n1(x)}" cy="${n1(y)}" r="5.5" fill="none" stroke="${i % 2 ? '#5fae4b' : '#9bd06a'}" stroke-width="3.4"/>`; }
  s += `<g transform="rotate(9 ${cx} ${h - 70})">${rect(50, h - 84, l - 100, 8, miso ? '#e9d3a6' : '#241a18', 4)}${rect(50, h - 64, l - 100, 8, miso ? '#e9d3a6' : '#241a18', 4)}</g>`;
  return svg(l, h, s);
};

/* --- Carnet de Nell : traits d'encre un peu tremblés --- */
D.croquis = ({ a }) => {
  const e = '#2b3350', t = (d, w = 2.4) => trait(d, e, w);
  const hachure = (x, y, l, h, n) => Array.from({ length: n }, (_, i) => t(`M${n1(x + i * l / n)} ${y + h}l${n1(l / n * 1.6)} ${-h}`, 1)).join('');
  const s = {
    saxo: forme('M118 30l16 -6l34 92c10 26 36 26 38 -4l4 -34l36 -10c4 60 -14 106 -58 104c-28 -2 -40 -20 -48 -46z', '#f3c14b', 'opacity=".75"') + t('M100 24l22 2l12 -4l36 96c10 24 34 22 36 -6l4 -36l38 -12c4 64 -14 110 -60 106c-28 -2 -40 -22 -48 -46l-30 -90') + [0, 1, 2, 3].map((i) => `<circle cx="${140 + i * 8}" cy="${58 + i * 20}" r="6" fill="#fbf4e2" stroke="${e}" stroke-width="2"/>`).join('') + t('M282 60q12 -18 24 0t24 0M290 100q12 -18 24 0t24 0') + t('M60 60v34M60 60l22 -6v32M72 88', 2) + `<ellipse cx="54" cy="95" rx="7" ry="5" fill="${e}"/><ellipse cx="76" cy="88" rx="7" ry="5" fill="${e}"/>`,
    porte: rect(136, 16, 96, 164, '#b9c7b4', 2, 'opacity=".7"') + t('M134 182l2 -168l96 2l2 166M20 183q90 -5 340 1') + t('M146 28l76 1l0 60l-76 0zM146 102l76 1l0 66l-76 0z', 1.6) + `<circle cx="222" cy="98" r="4" fill="${e}"/>` + [[58, 70], [282, 72]].map(([x, y]) => t(`M${x} ${y}l44 -1l1 58l-45 1z`) + `<circle cx="${x + 22}" cy="${y + 22}" r="13" fill="none" stroke="${e}" stroke-width="2"/>` + t(`M${x + 22} ${y + 22}l7 -7M${x + 8} ${y + 44}h28`, 1.6)).join('') + hachure(240, 150, 60, 30, 9) + hachure(30, 150, 80, 30, 11) + t('M262 26q26 -14 40 4l-52 22M250 52l12 -4M250 52l4 -12', 2),
    boite: forme('M118 74l70 -44l74 42l0 88l-144 2z', '#8fb878', 'opacity=".8"') + t('M104 78l84 -54l88 52M118 72l0 90l144 -2l0 -88M150 104l78 -1l0 10l-78 1z') + t('M188 24v-16M180 8h18', 2.4) + t('M168 138q20 14 44 0', 1.6) + `<text x="190" y="92" text-anchor="middle" font-family="Caveat" font-size="24" fill="${e}">pour personne</text>` + t('M60 130q16 -30 30 -4M300 120q14 -24 30 2', 1.4),
  }[a.type];
  return svg(380, 190, s);
};
D.plan_passage = ({ l, h }) => {
  const e = '#2b3350', t = (d, w = 2.4, p = '') => trait(d, e, w, p), mot = (x, y, m, s = 25, r = 0) => `<text x="${x}" y="${y}" font-family="Caveat" font-size="${s}" fill="${e}" text-anchor="middle" transform="rotate(${r} ${x} ${y})">${m}</text>`;
  let s = rect(0, 0, l, h, '#f3e8cf');
  s += forme(`M86 132h112v96h-112z`, '#d9c5b0') + forme(`M284 126h118v106h-118z`, '#c7d3cf') + forme(`M80 420h110v150h-110z`, '#d9d3b0') + forme(`M294 424h112v140h-112z`, '#d6bfc4') + forme(`M150 286h184v92h-184z`, '#bcd3a6');
  s += t('M86 132l113 -2l-1 98l-112 0zM284 126l118 1l1 106l-119 -1zM80 420l110 1l0 150l-111 0zM294 424l112 -1l0 142l-112 0z') + t('M150 286l184 -1l1 94l-185 -1z');
  s += t('M241 228V286M241 378V600', 3, 'stroke-dasharray="3 11"') + t('M231 588l10 14l11 -13', 3) + t('M30 92q200 -10 420 2M30 636q200 10 420 -2', 3);
  s += mot(142, 188, 'laverie') + mot(343, 186, 'ateliers') + mot(135, 502, 'pressing') + mot(135, 526, '(saxo !)', 20) + mot(350, 500, 'boulangerie', 24) + mot(241, 338, 'cour aux boîtes', 27) + mot(84, 116, 'rue des Radios', 23, -2) + mot(360, 665, 'la Tordue', 26, 2) + mot(300, 262, 'porte !', 23, -6) + t('M272 256l-22 -14M250 242l4 10M250 242l10 0', 2);
  s += t(`M410 330l0 50M410 330l-8 14M410 330l8 14`, 2.4) + mot(410, 322, 'N', 22) + rond(170, 306, 9, '#7fae62') + rond(316, 360, 11, '#7fae62') + rond(188, 362, 7, '#8fbd70') + mot(241, 60, 'LE PASSAGE', 38, -1);
  return svg(l, h, s);
};

/* --- Atlas --- */
const LIGNES = {
  1: { c: '#e23b3b', d: [[60, 440], [140, 440], [220, 360], [300, 360], [380, 280], [380, 200], [460, 120], [620, 120]], s: ['Port', 'Marée', 'Grands Quais', 'Halles Basses', 'Halles', 'Verriers', 'Miroir', 'Jardin Haut', 'Colline', 'Vigie', 'Terminus'] },
  2: { c: '#12a5a8', d: [[60, 160], [220, 160], [300, 240], [380, 240], [460, 320], [620, 320]], s: ['Quai Neuf', 'Sirènes', 'Plage', 'Grand Large', 'Verriers', 'Tour Est', 'Tour Ouest', 'Radios', 'Hangars'] },
  3: { c: '#efae1c', d: [[200, 120], [480, 120], [560, 200], [560, 360], [480, 440], [200, 440], [120, 360], [120, 200], [200, 120]], s: ['Ateliers', 'École', 'Rotonde', 'Colline', 'Stade', 'Hangars', 'Marché', 'Grands Quais', 'Sirènes', 'Musée'] },
  4: { c: '#7d55c7', d: [[340, 60], [340, 200], [260, 280], [260, 400], [340, 480]], s: ['Nord', 'École', 'Miroir', 'Verriers', 'Tribunal', 'Halles Basses', 'Pont Vieux', 'Sud'] },
};
const chemin = (p) => { let s = `M${p[0]}`; for (let i = 1; i < p.length - 1; i++) { const [a, b, c] = [p[i - 1], p[i], p[i + 1]], v = (u, w) => { const q = Math.hypot(w[0] - u[0], w[1] - u[1]); return [n1(u[0] + (w[0] - u[0]) * 16 / q), n1(u[1] + (w[1] - u[1]) * 16 / q)]; }; s += `L${v(b, a)}Q${b} ${v(b, c)}`; } return `${s}L${p.at(-1)}`; };
const surLigne = (p, n, boucle) => { const L = p.slice(1).map((b, i) => Math.hypot(b[0] - p[i][0], b[1] - p[i][1])), T = L.reduce((a, b) => a + b); return Array.from({ length: n }, (_, k) => { let q = T * k / (boucle ? n : n - 1), i = 0; while (i < L.length - 1 && q > L[i]) q -= L[i++]; const [a, b] = [p[i], p[i + 1]]; return [a[0] + (b[0] - a[0]) * q / L[i], a[1] + (b[1] - a[1]) * q / L[i], a[1] === b[1]]; }); };
D.reseau = ({ l, h }) => {
  let s = rect(0, 0, l, h, '#eef3f4') + forme(`M0 ${h}V400q70 10 120 60t110 72z`, '#bfe0ea') + forme(`M520 0q30 60 100 70t80 60V0z`, '#d5e6c8');
  for (const k of [3, 1, 2, 4]) { const { c, d, s: st } = LIGNES[k]; s += trait(chemin(d), c, 11) + surLigne(d, st.length, k === '3' || k === 3).map(([x, y]) => rond(x, y, 3.4, '#fff')).join(''); }
  for (const [x, y] of [[380, 240], [340, 120], [204, 160], [560, 320], [260, 360]]) s += rond(x, y, 10, '#fff', 'stroke="#20242c" stroke-width="4"');
  s += Object.entries(LIGNES).map(([k, { c }], i) => rond(34 + i * 36, 34, 14, c) + `<text x="${34 + i * 36}" y="40" text-anchor="middle" font-family="Barlow" font-weight="600" font-size="18" fill="#fff">${k}</text>`).join('');
  return svg(l, h, s);
};
D.ligne = ({ l, h, a }) => {
  const { c, d, s: st } = LIGNES[a.n], boucle = a.n === '3';
  let s = rect(0, 0, l, h, '#fbfbf8');
  for (let x = 0; x < l; x += 40) s += trait(`M${x} 0V${h}`, '#e6ebea', 1); for (let y = 0; y < h; y += 40) s += trait(`M0 ${y}H${l}`, '#e6ebea', 1);
  for (const k of [1, 2, 3, 4]) if (String(k) !== a.n) s += trait(chemin(LIGNES[k].d), '#d5dbdb', 6);
  s += trait(chemin(d), c, 15);
  surLigne(d, st.length, boucle).forEach(([x, y, plat], i, t) => {
    const bout = !boucle && (i === 0 || i === t.length - 1);
    s += rond(x, y, bout ? 9 : 6, '#fff', bout ? 'stroke="#20242c" stroke-width="4"' : '');
    const dessus = boucle ? y < 200 : plat && i && !t[i - 1][2] ? y < t[i - 1][1] : i % 2 === 0; // après une oblique, du côté libre
    const [tx, ty, an] = plat ? [x, y + (dessus ? -19 : 32), 'middle'] : [x + (boucle && x < 300 || x > l - 90 ? -17 : 17), y + 5, boucle && x < 300 || x > l - 90 ? 'end' : 'start'];
    s += `<text x="${n1(tx)}" y="${n1(ty)}" text-anchor="${an}" font-family="Barlow" font-weight="600" font-size="15" fill="#20242c" stroke="#fbfbf8" stroke-width="4" paint-order="stroke">${st[i]}</text>`;
  });
  s += rond(48, 48, 25, c) + `<text x="48" y="59" text-anchor="middle" font-family="Barlow" font-weight="600" font-size="31" fill="#fff">${a.n}</text>`;
  return svg(l, h, s);
};

/* --- Chats --- */
const CHATS = [
  { p: '#e98b3a', o: '#c96b1f', y: '#6fae3f', fond: '#cfe6ea', raie: 1 }, { p: '#262535', o: '#15141f', y: '#ffd23f', fond: '#7d8fc7' },
  { p: '#8e98a8', o: '#6f7989', y: '#e0a52b', fond: '#ead9c4', plastron: 1 }, { p: '#f3dcb4', o: '#dcbd8c', y: '#5a9bd0', fond: '#f5b9a0' },
  { p: '#fbf4ea', o: '#dfd3c4', y: '#6fae3f', fond: '#b9a5ea', taches: 1 }, { p: '#4c4a55', o: '#383641', y: '#f0a62b', fond: '#f2cf7a', vieille: 1 },
];
/** Chat assis de face, 200 × 230. */
function chat({ p, o, y, raie, plastron, taches, vieille }) {
  const e = 'stroke="#1d1b28" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"';
  let s = trait('M146 206c44 2 50 -34 34 -58', '#1d1b28', 21) + trait('M146 206c44 2 50 -34 34 -58', p, 15) + trait('M184 160q-1 -8 -4 -12', o, 15);
  s += forme('M58 214C40 158 70 112 100 112S160 158 142 214Z', p, e);
  if (plastron) s += forme('M80 128q20 12 40 0q8 48 -20 66q-28 -18 -20 -66z', '#fff');
  if (taches) s += forme('M126 128c22 18 26 50 18 84h-26c-8 -30 0 -60 8 -84z', '#e98b3a') + forme('M62 170c14 -4 20 20 10 42h-12c-6 -14 -6 -30 2 -42z', '#33303f');
  if (raie) s += trait('M64 160q12 2 16 8M61 180q12 0 18 7M136 160q-12 2 -16 8M139 180q-12 0 -18 7', o, 6);
  s += forme('M58 214C40 158 70 112 100 112S160 158 142 214Z', 'none', e) + trait('M100 178v34', '#1d1b28', 2.5) + `<ellipse cx="84" cy="213" rx="17" ry="9" fill="${plastron ? '#fff' : p}" ${e}/><ellipse cx="117" cy="213" rx="17" ry="9" fill="${plastron ? '#fff' : p}" ${e}/>`;
  s += forme('M48 74L46 22Q48 16 54 20L86 42Q100 38 114 42L146 20Q152 16 154 22L152 74Q156 124 100 126Q44 124 48 74Z', p, e);
  if (taches) s += forme('M114 43L146 21Q152 17 153 24L151 74Q148 88 130 88Q108 76 114 43Z', '#33303f') + forme('M50 72L48 24Q50 18 55 22L84 42Q88 62 70 78Q56 84 50 72Z', '#e98b3a');
  s += forme('M56 48L54 31L70 42ZM144 48L146 31L130 42Z', '#f2a9a0');
  if (raie) s += trait('M100 44v16M88 46l3 12M112 46l-3 12M50 84h12M150 84h-12M52 96l12 -3M148 96l-12 -3', o, 5);
  if (plastron) s += forme('M100 74q26 18 24 36q-24 18 -48 0q-2 -18 24 -36z', '#fff');
  const yeux = vieille ? trait('M66 82q11 7 22 0M112 82q11 7 22 0', '#1d1b28', 4) + trait('M66 72l20 4M134 72l-20 4', o, 4) : [77, 123].map((x) => `<ellipse cx="${x}" cy="80" rx="11.5" ry="12.5" fill="${y}" stroke="#1d1b28" stroke-width="2.5"/><ellipse cx="${x}" cy="80" rx="4.6" ry="10" fill="#1d1b28"/><circle cx="${x + 3.5}" cy="75" r="3.2" fill="#fff"/>`).join('');
  s += yeux + forme('M94 96h12q-1 8 -6 8t-6 -8z', '#e87c7c') + trait('M100 104q-2 8 -11 6M100 104q2 8 11 6', p === '#262535' ? '#8b88a5' : '#1d1b28', 2.5) + trait('M58 98l-26 -5M58 104l-26 4M142 98l26 -5M142 104l26 4', p === '#262535' ? '#a3a0ba' : '#1d1b28', 1.6);
  return s;
}
const lieuChat = [
  (l) => rect(60, 150, l - 120, 70, '#d9534a', 22) + rect(110, 112, l - 220, 60, '#d9534a', 20) + rect(126, 124, l - 252, 40, '#e9f6fa', 10) + rond(116, 220, 22, '#2b2a38') + rond(l - 116, 220, 22, '#2b2a38') + rond(84, 176, 9, '#ffe9a3') + rond(l - 84, 176, 9, '#ffe9a3'),
  (l) => rond(l - 90, 58, 34, '#fff3c4') + ville({ l, sol: 240, haut: 120, mur: '#4d5a91', lum: '#ffd98a', graine: 6, part: .25 }) + rect(0, 212, l, 40, '#2b3057'),
  (l) => [0, 1, 2, 3, 4].map((i) => rect(60 + i * 74, 20, 32, 150, '#f8efe2') + rect(54 + i * 74, 14, 44, 10, '#fffaf0')).join('') + rect(0, 170, l, 24, '#d8c2a6') + rect(0, 194, l, 24, '#c9b092') + rect(0, 218, l, 30, '#b99d7d'),
  (l) => rect(40, 24, l - 80, 170, '#fff4e4', 10) + [0, 1, 2].map((i) => `<ellipse cx="${92 + i * 24}" cy="${168 - i}" rx="24" ry="13" fill="${i % 2 ? '#d98d45' : '#e6a45b'}" stroke="#a8642a" stroke-width="2"/>`).join('') + [0, 1, 2].map((i) => `<ellipse cx="${l - 130 + i * 24}" cy="168" rx="24" ry="13" fill="${i % 2 ? '#e6a45b' : '#d98d45'}" stroke="#a8642a" stroke-width="2"/>`).join('') + rect(0, 194, l, 60, '#b76a4c'),
  (l) => [50, l - 130].map((x, i) => rect(x, 30, 80, 200, i ? '#2a9fb0' : '#e0558d', 10) + rect(x + 10, 50, 60, 52, '#1c1a30', 6) + rect(x + 18, 60 + i * 8, 12, 12, '#ffd23f') + rect(x + 42, 78, 12, 12, '#6ff0d2') + rect(x + 6, 116, 68, 14, '#1c1a30', 4) + rond(x + 26, 123, 4, '#ffd23f')).join('') + rect(0, 214, l, 40, '#5d4a9c'),
  (l) => rect(40, 60, 130, 160, '#c65f3a', 6) + [0, 1, 2, 3, 4].map((i) => rect(50 + i * 24, 70, 14, 140, '#dd7a50', 7)).join('') + trait(`M170 90H${l - 60}V0M170 130H${l - 110}V0`, '#b88f3d', 12) + rect(0, 214, l, 40, '#a8773a'),
];
D.chat = ({ a }) => { const c = CHATS[a.n]; return svg(400, 250, `<defs><clipPath id="ch${a.n}">${rect(0, 0, 400, 250, '#000', 18)}</clipPath></defs><g clip-path="url(#ch${a.n})">${rect(0, 0, 400, 250, c.fond)}${lieuChat[a.n](400)}<g transform="translate(100 10)">${chat(c)}</g></g>`); };
D.queues = () => svg(400, 200, rect(0, 0, 400, 200, '#cfe6ea', 18) + [['M30 140q-26 -4 -22 -86q2 -16 16 -12', 'content'], ['M30 140q-30 -40 -20 -96', 'curieux'], ['M30 140q-34 2 -40 14', 'inquiet'], ['M30 140q-44 -10 -26 -44t4 -44', 'agacé']].map(([d, m], i) => `<g transform="translate(${46 + i * 96} 16)">${trait(d, '#1d1b28', 17)}${trait(d, '#e98b3a', 12)}<ellipse cx="42" cy="132" rx="24" ry="20" fill="#e98b3a" stroke="#1d1b28" stroke-width="2.5"/><text x="24" y="174" text-anchor="middle" font-family="Bricolage Grotesque" font-weight="600" font-size="17" fill="#1d1b28">${m}</text></g>`).join(''));

/* --- MK-7 --- */
D.drone = () => {
  const e = '#23303a', t = (d, w = 2) => trait(d, e, w); let s = '';
  for (const [x, y] of [[70, 60], [330, 60], [70, 190], [330, 190]]) s += t(`M200 125L${x} ${y}`, 13) + trait(`M200 125L${x} ${y}`, '#dfe6e9', 8) + rond(x, y, 15, '#fff', `stroke="${e}" stroke-width="2.5"`) + `<ellipse cx="${x}" cy="${y}" rx="54" ry="54" fill="none" stroke="#e8632b" stroke-width="1.6" stroke-dasharray="4 5"/><path transform="translate(${x} ${y}) rotate(${(x + y) % 90})" d="M-50 0q24 -10 50 0q26 10 50 0q-24 -8 -50 0q-26 8 -50 0z" fill="#23303a"/>` + rond(x, y, 5, '#e8632b');
  s += rect(146, 74, 108, 102, '#fff', 20, `stroke="${e}" stroke-width="2.5"`) + rect(162, 86, 76, 34, '#e8632b', 8) + rond(200, 148, 15, '#23303a') + rond(200, 148, 7, '#7fd0e8') + rond(236, 164, 5, '#2f7fe0') + t('M170 176v18h60v-18M184 194v10M216 194v10', 3);
  for (const [n, x, y, a, b] of [[1, 384, 22, 366, 38], [2, 122, 38, 88, 54], [3, 200, 30, 200, 96], [4, 24, 125, 184, 148], [5, 200, 232, 200, 204], [6, 376, 125, 242, 164]]) s += trait(`M${x} ${y}L${a} ${b}`, '#e8632b', 1.5) + rond(x, y, 12, '#e8632b') + `<text x="${x}" y="${y + 5}" text-anchor="middle" font-family="IBM Plex Mono" font-weight="600" font-size="14" fill="#fff">${n}</text>`;
  return svg(400, 250, s);
};
D.colis = () => svg(400, 150, [0, 1].map((k) => { const x = 105 + k * 190, dx = k * 24, c = k ? '#d8452f' : '#2f9e62'; return trait(`M${x - 34} 14h68M${x - 26} 14v24M${x + 26} 14v24`, '#23303a', 4) + rect(x - 34 + dx, 40, 68, 58, '#dcb98a', 3, 'stroke="#23303a" stroke-width="2.5"') + rect(x - 6 + dx, 40, 12, 58, '#c79b62') + trait(`M${x} 6V112`, c, 1.6, 'stroke-dasharray="5 4"') + trait(k ? `M${x - 9} 124l18 18M${x + 9} 124l-18 18` : `M${x - 11} 133l8 9l15 -18`, c, 4); }).join(''));

/* --- NUIT --- */
D.neon = ({ l, h }) => {
  const [f, d] = degrade(['#0c0a1d', '#231345', '#4a1650']);
  const tube = (p, c, w = 5) => trait(p, c, w * 4, 'opacity=".16"') + trait(p, c, w * 2.2, 'opacity=".35"') + trait(p, c, w) + trait(p, '#fff', w * .35, 'opacity=".85"');
  let s = `<defs>${d}</defs>${rect(0, 0, l, h, f)}` + ville({ l, sol: h - 60, haut: h * .75, mur: '#150f2e', lum: '#ff9ad5', graine: 31, part: .12 }) + rect(0, h - 60, l, 60, '#0c0a1d');
  s += rect(90, 110, 130, 330, '#1b1438', 10) + tube('M104 124h102v302h-102z', '#ff3f9e', 4) + tube('M130 160h50v46h-50zM155 206v44M130 228h50', '#4ff0ff') + tube('M130 280c0 -22 50 -22 50 0v26h-50zM138 330h34M155 330v44M136 392h38', '#ffd23f');
  s += rect(270, 200, 150, 90, '#1b1438', 10) + tube('M282 212h126v66h-126z', '#4ff0ff', 3) + tube('M300 262v-32l20 32v-32M334 230v24q8 14 18 0v-24M366 230v32M380 230h20M390 230v32', '#ff3f9e', 4);
  s += forme(`M60 ${h - 60}L20 ${h}H200L170 ${h - 60}z`, '#ff3f9e', 'opacity=".25"') + forme(`M290 ${h - 60}L270 ${h}H440L400 ${h - 60}z`, '#4ff0ff', 'opacity=".22"');
  s += forme(`M330 ${h - 40}v-90q22 -26 44 0v90z`, '#0a0817') + rond(352, h - 154, 17, '#0a0817') + trait(`M374 ${h - 118}q20 20 8 44`, '#0a0817', 9);
  return svg(l, h, s);
};
D.silhouettes = ({ l, h }) => {
  let s = rect(0, 0, l, h, '#ff5a3c') + rond(l / 2, h * .42, 170, '#ffd9c9');
  const perso = (x, v, c, lg) => { const y = h - 60; return `<g transform="translate(${x} ${y})">${rect(-24, -140, 19, 130, '#16141f', 6)}${rect(5, -140, 19, 130, '#16141f', 6)}${rect(-32, -14, 30, 14, '#fff', 6)}${rect(2, -14, 30, 14, '#fff', 6)}${forme(`M-38 -270q38 -26 76 0l${lg ? 16 : 4} ${lg ? 190 : 118}h${lg ? -108 : -84}z`, v)}${trait('M-36 -256q-22 50 -12 100M36 -256q22 50 12 100', v, 24)}${trait('M0 -276V-150', c, 3)}${rect(-20, -290, 40, 22, c, 10)}${rond(0, -312, 27, '#f3c9a5')}${forme('M-30 -310q-4 -40 30 -42t30 42q-8 -20 -26 -20t-34 20z', '#16141f')}</g>`; };
  s += perso(l * .3, '#1d2a52', '#ffd23f', true) + perso(l * .7, '#f5f1ea', '#1d2a52', false) + rect(0, h - 60, l, 60, '#16141f');
  return svg(l, h, s);
};
D.lune = ({ l, h }) => {
  const [f, d] = degrade(['#0e1230', '#2a2f6b', '#a34b7d', '#ff9a6b']);
  return svg(l, h, `<defs>${d}</defs>${rect(0, 0, l, h, f)}${etoiles(l, h * .5, 90, '#fff', 12)}${rond(l / 2, h * .36, 92, '#fff1cf')}${rond(l / 2 - 26, h * .34, 16, '#f0dcae')}${rond(l / 2 + 30, h * .4, 22, '#f0dcae')}${rond(l / 2 + 8, h * .29, 9, '#f0dcae')}${ville({ l, sol: h, haut: h * .42, mur: '#3b2558', lum: '#ffb27a', graine: 41, part: .2 })}${ville({ l, sol: h, haut: h * .24, mur: '#150f2b', lum: '#ffd98a', graine: 43, part: .3 })}`);
};

/* --- Poèmes : trait fin, une seule couleur --- */
D.balcon = ({ l, h, c }) => {
  const e = c.encre, y = h * .66, t = (d, w = 2.2) => trait(d, e, w); let s = rond(l * .7, h * .3, 46, c.accent, 'opacity=".9"');
  s += t(`M50 ${y - 130}H${l - 50}M50 ${y}H${l - 50}M50 ${y + 12}H${l - 50}`) + Array.from({ length: 20 }, (_, i) => t(`M${n1(58 + i * (l - 116) / 19)} ${y - 130}V${y}`, 1.6)).join('');
  s += t(`M120 ${y - 2}l44 -96M176 ${y - 2}l-52 -84M118 ${y - 88}h54M164 ${y - 98}l16 -84M176 ${y - 160}l-6 30`, 3) + t(`M330 ${y - 50}h56l-7 48h-42z`, 2.6);
  for (const [dx, dy, a] of [[0, -20, -150], [0, -20, -30], [4, -44, -140], [2, -44, -40], [0, -66, -120], [0, -66, -60], [0, -74, -90]]) s += feuille(358 + dx, y - 46 + dy, 32, a, '#5d8a5a', .34);
  return svg(l, h, s + t(`M358 ${y - 50}v-72`));
};
D.tasse = ({ l, h, c }) => svg(l, h, `<ellipse cx="${l / 2}" cy="${h * .47}" rx="92" ry="92" fill="none" stroke="${c.accent}" stroke-width="9" opacity=".75" stroke-dasharray="330 14 160 9"/><ellipse cx="${l / 2 + 4}" cy="${h * .472}" rx="82" ry="83" fill="none" stroke="${c.accent}" stroke-width="2" opacity=".6"/>${rond(l / 2 + 112, h * .56, 5, c.accent, 'opacity=".7"')}${rond(l / 2 + 124, h * .585, 2.5, c.accent, 'opacity=".7"')}`);

/* --- Botanique --- */
D.plante = ({ l, h, a }) => {
  const nom = { pissenlit: 'Taraxacum', cymbalaire: 'Cymbalaria muralis', fougere: 'Asplenium trichomanes', buddleia: 'Buddleja davidii' }[a.n], cx = l / 2, sol = h * .8, r = hasard(a.n.length * 7);
  let s = '';
  const fissure = () => rect(40, sol, l - 80, 46, '#c3c1b8', 4) + trait(`M${cx - 60} ${sol}l22 14l30 -8l28 16l40 -12`, '#8d8b82', 3) + trait(`M40 ${sol}H${l - 40}`, '#8d8b82', 2);
  if (a.n === 'pissenlit') {
    s += fissure();
    for (let i = 0; i < 9; i++) { const an = -168 + i * 19.5, t = 120 + r() * 40; let d = 'M0 0', b = ''; for (let k = 1; k <= 5; k++) { const x = t * k / 5.6; d += `L${n1(x - 13)} ${n1(-7 - k * 1.6)}L${n1(x)} ${n1(-15 - k)}`; b = `L${n1(x)} ${n1(15 + k)}L${n1(x - 13)} ${n1(7 + k * 1.6)}${b}`; } s += `<path transform="translate(${cx} ${sol + 2}) rotate(${n1(an)})" d="${d}L${n1(t)} 0${b}Z" fill="${i % 2 ? '#5b8c4a' : '#6fa257'}" stroke="#3f6a38" stroke-width="1.2"/>`; }
    s += trait(`M${cx} ${sol}q-20 -140 -62 -230`, '#8fae6a', 7) + trait(`M${cx} ${sol}q30 -170 70 -300`, '#8fae6a', 7) + trait(`M${cx + 4} ${sol}q60 -60 96 -140`, '#8fae6a', 6);
    for (let k = 3; k > 0; k--) for (let i = 0; i < 26; i++) s += `<rect transform="translate(${cx - 62} ${sol - 234}) rotate(${n1(i * 13.85 + k * 5)})" x="0" y="-3" width="${k * 14 + 6}" height="6" rx="2" fill="${['#ffe25a', '#ffcf2e', '#f5b615'][k - 1]}"/>`;
    for (let i = 0; i < 60; i++) { const q = i * 2.4, R = 18 + 34 * Math.sqrt(i / 60), x = cx + 70 + Math.cos(q) * R, y = sol - 304 + Math.sin(q) * R; s += trait(`M${cx + 70} ${sol - 304}L${n1(x)} ${n1(y)}`, '#b9b7a8', .8) + rond(x, y, 5.5, '#ffffff', 'stroke="#c9c7b8" stroke-width="1"'); }
    s += rond(cx + 70, sol - 304, 7, '#8a7a55') + `<ellipse cx="${cx + 102}" cy="${sol - 146}" rx="11" ry="17" fill="#6fa257" stroke="#3f6a38" stroke-width="1.5"/>`;
    for (const [x, y] of [[156, -390], [186, -350], [140, -440]]) s += trait(`M${cx + x} ${sol + y}v18`, '#8a8878', 1.2) + trait(`M${cx + x - 9} ${sol + y - 6}l9 6l9 -6M${cx + x} ${sol + y}v-9`, '#b9b7a8', 1.4);
  } else if (a.n === 'cymbalaire') {
    for (let j = 0; j < 9; j++) for (let i = -1; i < 5; i++) s += rect(40 + i * 92 + (j % 2) * 46, 90 + j * 52, 88, 48, ['#c98a6c', '#bd7b5e', '#d39a7c'][(i * 2 + j + 3) % 3], 3);
    s = `<g><clipPath id="mur">${rect(40, 88, l - 80, 470, '#000', 6)}</clipPath><g clip-path="url(#mur)">${rect(40, 88, l - 80, 470, '#a9a08f')}${s}</g></g>`;
    for (let i = 0; i < 9; i++) { const x0 = cx - 40 + i * 10, dx = (i - 4) * 32, L = 250 + r() * 130, P = (t) => [x0 + dx * t + Math.sin(t * 6 + i) * 11, 150 + L * t - 60 * t * (1 - t)]; s += trait(`M${Array.from({ length: 14 }, (_, k) => P(k / 13).map(n1)).join('L')}`, '#7a5a72', 2); for (let k = 1; k < 10; k++) { const [x, y] = P(k / 9.5); if ((k + i) % 4) s += `<path transform="translate(${n1(x)} ${n1(y)}) rotate(${n1(r() * 70 - 35)}) scale(${n1(.9 + r() * .4)})" d="M0 -3L-9 -11L-13 -2L-9 8L0 12L9 8L13 -2L9 -11Z" fill="${k % 2 ? '#5f9a56' : '#4d8548'}" stroke="#376537" stroke-width="1" stroke-linejoin="round"/>`; else s += `<g transform="translate(${n1(x)} ${n1(y)})"><ellipse cx="-5" cy="-8" rx="4" ry="6.5" fill="#b795e0"/><ellipse cx="5" cy="-8" rx="4" ry="6.5" fill="#b795e0"/><ellipse cx="-7" cy="3" rx="5" ry="5.5" fill="#cdb2ee"/><ellipse cx="7" cy="3" rx="5" ry="5.5" fill="#cdb2ee"/><ellipse cx="0" cy="6" rx="5" ry="6" fill="#cdb2ee"/><ellipse cx="0" cy="0" rx="4.5" ry="3.6" fill="#ffd84a"/></g>`; } }
  } else if (a.n === 'fougere') {
    s += fissure();
    for (let i = 0; i < 9; i++) { const an = (-90 + (i - 4) * 19) * Math.PI / 180, L = 300 - Math.abs(i - 4) * 26, P = (t) => [cx + Math.cos(an) * L * t, sol + Math.sin(an) * L * t + 90 * t * t * Math.abs(Math.cos(an))]; s += trait(`M${Array.from({ length: 12 }, (_, k) => P(k / 11).map(n1)).join('L')}`, '#3a2620', 3); for (let k = 3; k < 26; k++) { const [x, y] = P(k / 26), [x2, y2] = P(k / 26 + .01), q = Math.atan2(y2 - y, x2 - x) * 180 / Math.PI, t = 10 * Math.sin(Math.PI * Math.min(1, (27 - k) / 20 + .12)) + 4; for (const c of [-1, 1]) s += `<ellipse transform="translate(${n1(x)} ${n1(y)}) rotate(${n1(q + c * 78)})" cx="${n1(t * .8)}" cy="0" rx="${n1(t * .85)}" ry="${n1(t * .55)}" fill="${(k + i) % 2 ? '#4f8a4d' : '#63a05c'}" stroke="#356136" stroke-width=".8"/>`; } }
  } else {
    s += rect(40, sol + 14, l - 80, 10, '#8f8a86', 2) + Array.from({ length: 9 }, (_, i) => rect(54 + i * 43, sol + 24, 26, 16, '#7a5f4b', 2)).join('') + Array.from({ length: 70 }, () => rond(44 + r() * (l - 88), sol + 12 - r() * 12, 5 + r() * 5, ['#b5b2ab', '#a29f98', '#c6c3bb'][Math.floor(r() * 3)])).join('');
    for (let i = 0; i < 7; i++) { const an = (-90 + (i - 3) * 15) * Math.PI / 180, L = 300 - Math.abs(i - 3) * 18, P = (t) => [cx + Math.cos(an) * L * t, sol + Math.sin(an) * L * t + 46 * t * t * Math.abs(i - 3) / 2]; s += trait(`M${Array.from({ length: 10 }, (_, k) => P(k / 9).map(n1)).join('L')}`, '#8a6a4c', 4); for (let k = 2; k < 9; k++) { const [x, y] = P(k / 12), q = an * 180 / Math.PI; s += feuille(x, y, 54, q - 48, k % 2 ? '#6f9a6a' : '#5b8658', .16) + feuille(x, y, 54, q + 48, k % 2 ? '#5b8658' : '#7da877', .16); } for (let k = 0; k < 46; k++) { const t = .72 + .34 * k / 46, [x, y] = P(t), w = 15 * (1 - (k / 46) ** 1.6) + 2; s += rond(x + (r() - .5) * 2 * w, y + (r() - .5) * 8, 4.6, ['#8d5bc4', '#a676d8', '#7546ad', '#c39ae8'][k % 4]); } }
    const pap = (x, y, k) => `<g transform="translate(${x} ${y}) scale(${k}) rotate(-14)"><path d="M0 0C-10 -26 -34 -24 -30 -4C-30 10 -12 12 0 2C12 12 30 10 30 -4C34 -24 10 -26 0 0Z" fill="#f08a2e" stroke="#2b1d14" stroke-width="2.5"/><circle cx="-20" cy="-9" r="4" fill="#ffe3a3"/><circle cx="20" cy="-9" r="4" fill="#ffe3a3"/><path d="M0 -7V9" stroke="#2b1d14" stroke-width="4" stroke-linecap="round"/></g>`;
    s += pap(cx + 130, sol - 400, 1.1) + pap(cx - 150, sol - 330, .8);
  }
  s += `<text x="${cx}" y="${h - 44}" text-anchor="middle" font-family="EB Garamond" font-style="italic" font-size="23" fill="#3c4a3a">${nom}</text>`;
  return svg(l, h, s);
};

/* --- Contes et histoire --- */
/** Grue à tour : pied en (x, sol). */
function grue(x, sol, t, c, k = 1) {
  const H = 330 * k, B = 210 * k, w = 11 * k, y = sol - H; let d = `M${x - w} ${sol}V${y}M${x + w} ${sol}V${y}`;
  for (let i = 0; i < 12; i++) d += `M${x - w} ${n1(sol - i * H / 12)}L${x + w} ${n1(sol - (i + 1) * H / 12)}`;
  d += `M${n1(x - 80 * k)} ${y}H${n1(x + B)}M${n1(x - 80 * k)} ${n1(y - 14 * k)}H${n1(x + B - 14 * k)}L${n1(x + B)} ${y}M${x} ${n1(y - 14 * k)}V${n1(y - 60 * k)}L${n1(x + B * .72)} ${n1(y - 14 * k)}M${x} ${n1(y - 60 * k)}L${n1(x - 74 * k)} ${n1(y - 14 * k)}`;
  for (let i = 0; i < 14; i++) d += `M${n1(x - 80 * k + i * 20.5 * k)} ${y}l${n1(10 * k)} ${-14 * k}l${n1(10 * k)} ${14 * k}`;
  return trait(d, c, t) + rect(x - 82 * k, y, 30 * k, 26 * k, c, 2) + rect(x + w, y + 2, 20 * k, 24 * k, c, 3) + rect(x + w + 5 * k, y + 6 * k, 11 * k, 11 * k, '#ffe7a3', 1);
}
const crochet = (x, y, y2, c) => trait(`M${x} ${y}V${y2}m0 0q-9 12 0 17q10 3 10 -8`, c, 3);
D.grue = ({ l, h }) => {
  const [f, d] = degrade(['#16224a', '#2f4a86', '#e39a5e']);
  let s = `<defs>${d}</defs>${rect(0, 0, l, h, f)}${etoiles(l, h * .45, 70, '#ffe9b0', 5)}${rond(330, 150, 50, '#ffefc2')}${ville({ l, sol: h - 70, haut: 190, mur: '#24386b', lum: '#ffcf7a', graine: 17, part: .3 })}`;
  s += rect(0, h - 70, l, 70, '#0f1838') + Array.from({ length: 9 }, (_, i) => rect(i * 57, h - 50 + (i % 3) * 14, 34, 2.5, '#5f83c4', 1)).join('') + rect(60, h - 84, 220, 16, '#0f1838');
  s += grue(150, h - 80, 3, '#0f1838', 1.25) + crochet(330, h - 492, h - 160, '#0f1838') + rect(290, h - 146, 84, 7, '#0f1838', 3) + trait(`M331 ${h - 145}l-38 0M331 ${h - 146}`, '#0f1838', 3);
  for (const [x, c] of [[302, '#ff8a5c'], [331, '#ffd23f'], [360, '#6fd3c7']]) s += rect(x - 8, h - 168, 16, 24, c, 6) + rond(x, h - 176, 8, '#f3c9a5') + rect(x - 6, h - 140, 4, 13, c) + rect(x + 2, h - 140, 4, 13, c);
  return svg(l, h, s);
};
D.immeuble = ({ l, h }) => {
  const [f, d] = degrade(['#8fd0e6', '#fdf0d2']);
  let s = `<defs>${d}</defs>${rect(0, 0, l, h, f)}${rect(0, h * .56, l, 60, '#3a8fc0')}${forme(`M0 ${h * .62}q120 -60 240 -8t240 -20V${h}H0z`, '#7fb069')}${ville({ l, sol: h, haut: 200, mur: '#d98b6b', lum: '#ffe7b8', graine: 23, part: .5 })}`;
  s += rect(150, 90, 180, h, '#f7e3c0', 6) + rect(142, 80, 196, 16, '#c9604a', 4);
  for (let j = 0; j < 9; j++) for (let i = 0; i < 3; i++) { const x = 172 + i * 50, y = 120 + j * 62; s += rect(x, y, 26, 36, j || i !== 1 ? '#5a87a8' : '#ffe48a', 2) + rect(x - 9, y, 8, 36, '#3f8f84') + rect(x + 27, y, 8, 36, '#3f8f84') + rect(x - 3, y + 37, 32, 4, '#c9a878'); }
  s += rond(235, 140, 9, '#f3c9a5') + forme('M225 140q0 -14 10 -14t10 14q-4 -8 -10 -8t-10 8z', '#5a3320') + rect(226, 148, 18, 9, '#e0432e', 3);
  return svg(l, h, s);
};
D.glycine = ({ l, h }) => {
  const [f, d] = degrade(['#ffe0c2', '#f8c4c9', '#b9a5dc']); const r = hasard(3), y = h - 80, k = 1.2;
  let s = `<defs>${d}</defs>${rect(0, 0, l, h, f)}${rond(110, 190, 56, '#fff6e0')}${ville({ l, sol: y, haut: 150, mur: '#a58cc6', graine: 19 })}${rect(0, y, l, 80, '#4b3a6e')}${grue(170, y, 3.4, '#3a2c5c', k)}`;
  for (let i = 0; i < 26; i++) { const t = r(), x = 170 + (r() - .5) * 70 * (1.4 - t), y0 = y - t * 300; s += feuille(x, y0, 24, r() * 360, '#6fa257', .4); for (let j = 0; j < 12; j++) s += rond(x + (r() - .5) * (17 - j), y0 + j * 5.5, 5 - j * .25, ['#8b62c9', '#a884dd', '#c7abee'][j % 3]); }
  s += trait(`M352 ${y - 396}V${y - 60}M388 ${y - 396}V${y - 60}`, '#3a2c5c', 3) + rect(342, y - 62, 56, 8, '#c9604a', 3) + rond(370, y - 112, 13, '#f3c9a5') + forme(`M356 ${y - 112}q0 -20 14 -20t14 20q-6 -10 -14 -10t-14 10z`, '#2c2140') + rect(357, y - 98, 26, 38, '#2ab3b0', 9) + trait(`M364 ${y - 56}l-12 22M376 ${y - 56}l-8 24`, '#2c2140', 7);
  return svg(l, h, s);
};
D.epoque = ({ l, h, a }) => {
  const [c1, c2, c3, c4] = { 1: ['#f2e3c4', '#d9b98a', '#8a6a4a', '#3f7186'], 2: ['#ecd2b4', '#c98a5e', '#6b3f34', '#3a2626'], 3: ['#d8ecf2', '#8fc0d6', '#33607f', '#173049'] }[a.n], y = h * .7;
  let s = rect(0, 0, l, h, c1) + rond(l * .74, h * .22, 44, a.n === '3' ? '#ffffff' : '#f7f0dc');
  if (a.n === '1') {
    s += forme(`M0 ${y - 90}q${l / 4} -90 ${l / 2} -30t${l / 2} -50V${y}H0z`, c2) + rect(0, y, l, h - y, c4);
    for (let i = 0; i < 6; i++) { const x = 24 + i * 72, b = 44 + (i * 37 % 26); s += rect(x, y - b, 58, b, i % 2 ? c3 : '#a4835c') + forme(`M${x - 7} ${y - b}l36 -30l36 30z`, '#5d4433') + rect(x + 22, y - 28, 14, 28, '#3a2b20') + rect(x + 7, y - b + 10, 10, 10, '#f7dc9a'); }
    s += rect(0, y - 2, l, 10, '#5d4433') + Array.from({ length: 12 }, (_, i) => rect(12 + i * 42, y + 6, 6, 32, '#5d4433')).join('');
    for (const [x, k] of [[90, 1], [310, 1.35]]) s += `<g transform="translate(${x} ${y + 70}) scale(${k})"><path d="M-46 0h92q-8 24 -26 24h-44q-16 0 -22 -24z" fill="#4a3226"/><path d="M0 -4V-94" stroke="#4a3226" stroke-width="4"/><path d="M4 -90q52 40 44 82h-44zM-4 -78q-36 34 -36 70h36z" fill="#f7efdc"/></g>`;
    for (let i = 0; i < 12; i++) s += rect((i * 97) % l, y + 60 + (i * 31) % (h - y - 70), 40, 3, '#ffffff', 1, 'opacity=".4"');
  } else if (a.n === '2') {
    for (const [x, b] of [[60, 250], [150, 310], [330, 280], [420, 230]]) { s += forme(`M${x - 13} ${y}l4 ${-b}h18l4 ${b}z`, c3) + rect(x - 12, y - b - 6, 24, 9, c4); for (let i = 0; i < 5; i++) s += rond(x + 12 + i * 20, y - b - 22 - i * 17, 13 + i * 6, '#fff', `opacity="${.6 - i * .1}"`); }
    for (let i = 0; i < 7; i++) s += rect(i * 82 - 4, y - 104, 84, 106, i % 2 ? c2 : '#b5734c') + forme(`M${i * 82 - 4} ${y - 104}v-32l42 32v-32l42 32z`, c3) + [0, 1, 2].map((k) => rect(i * 82 + 8 + k * 24, y - 84, 15, 30, '#ffdf9a', 1) + rect(i * 82 + 8 + k * 24, y - 42, 15, 22, '#7a4a38', 1)).join('');
    s += rect(0, y, l, h - y, '#9a8468') + trait(`M0 ${y + 96}H${l}M0 ${y + 116}H${l}`, c4, 4) + rect(40, y + 38, 120, 50, '#2f4b52', 6) + rect(48, y + 20, 34, 22, '#2f4b52', 3) + rect(130, y + 12, 14, 28, '#2f4b52') + [0, 1].map((k) => rect(176 + k * 128, y + 32, 116, 56, '#a8412f', 6) + [0, 1, 2, 3].map((i) => rect(186 + k * 128 + i * 25, y + 42, 17, 18, '#ffe9b8', 2)).join('')).join('') + [60, 98, 140, 200, 266, 328, 394].map((x) => rond(x, y + 90, 12, c4) + rond(x, y + 90, 4, '#c9b08a')).join('');
  } else {
    s += ville({ l, sol: h, haut: h * .5, mur: '#b7d8e4', graine: 51 });
    for (const [x, w, b, c] of [[30, 82, 470, c3], [140, 66, 560, '#25506f'], [234, 92, 420, '#3f7494'], [350, 78, 520, c3]]) { s += rect(x, h - b, w, b, c, 5); for (let j = 0; j < b / 24 - 1; j++) s += rect(x + 9, h - b + 14 + j * 24, w - 18, 11, (j * 7 + x) % 5 ? '#a8d8ea' : '#ffe08a', 1, 'opacity=".75"'); }
    s += rect(100, h - 330, 44, 12, '#e0432e') + rect(200, h - 290, 40, 12, '#e0432e') + rect(320, h - 360, 36, 12, '#e0432e') + trait(`M173 ${h - 560}v-46M389 ${h - 520}v-34`, c4, 4) + forme(`M0 ${h}v-60q${l / 4} -26 ${l / 2} -6t${l / 2} -10V${h}z`, '#4f8f6a');
    for (let i = 0; i < 9; i++) s += rond(24 + i * 56, h - 62 - (i % 3) * 6, 22, i % 2 ? '#5fa67b' : '#437d5c');
  }
  return svg(l, h, s);
};

export { chat, CHATS, ville, etoiles, grue, crochet, feuille, rect, rond, trait, forme, svg, degrade, LIGNES, chemin };
export function dessin(nom, attributs, l, h, couleurs) {
  if (!D[nom]) throw new Error(`Dessin inconnu : ${nom}`);
  return D[nom]({ l, h, a: attributs, c: couleurs });
}
