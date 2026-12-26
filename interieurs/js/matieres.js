/* Matières et ombrage des lieux : textures neutres répétables, lumière cuite, reflets de la pièce et du sol. THREE vient de lib/three.min.js. */
const THREE = window.THREE;

const VS = `
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D tableMat; uniform float maxi;
#if defined(MEUBLE)
  in vec4 pos; in vec4 nor; in vec2 tex; in float base;
  uniform sampler2D lumiere; uniform float echelle;
#elif defined(LIVRE)
  in vec3 coin, dec; in vec3 nor; in vec3 zone; // zone : sorte, u, v
  in vec4 taille; in vec4 teinteL; in vec4 bas, haut; // taille : e, p, h, numéro
#elif defined(ARTICLE)
  in vec4 bas, haut; uniform vec4 bornes; uniform vec4 teinteA;
#elif defined(CARTE)
  in vec3 nor; in vec2 tex, uvl; in vec2 mt;
#else
  in vec3 nor; in vec3 teinte; in vec4 aspect;
#endif
centroid out vec3 vP, vN, vL, vC; centroid out vec2 vT, vU; flat out vec4 vM; flat out vec4 vI; flat out float vS;
void main() {
  mat4 M = modelMatrix;
  #ifdef USE_INSTANCING
    M = M * instanceMatrix;
  #endif
  #ifdef ARTICLE
    vec3 nor = normal;
  #endif
  vec3 p, n = nor.xyz; vU = vec2(0.); vI = vec4(0.); vL = vec3(1.); vS = 0.;
  #if defined(MEUBLE)
    p = pos.xyz * echelle; int m = int(pos.w + .5); vT = tex / 2048.; vC = vec3(1. + nor.w * 1.27);
    int k = int(base + .5) + gl_VertexID; vec3 l = texelFetch(lumiere, ivec2(k % 2048, k / 2048), 0).rgb; vL = l * l * maxi;
  #elif defined(CARTE)
    p = position; int m = int(mt.x + .5); vT = tex; vU = uvl; vC = vec3(mt.y);
  #elif defined(LIVRE)
    p = coin * taille.xyz * vec3(.5, 1., .5) + dec; p = vec3(p.x, p.y, p.z); int m = 0; vS = zone.x; vT = zone.yz; vC = teinteL.rgb;
    vL = mix(bas.rgb, haut.rgb, clamp(coin.y, 0., 1.)); vL = vL * vL * maxi * (nor.z > .5 ? 1. : nor.y > .5 ? .8 : .55); vI = vec4(taille.w, teinteL.w, taille.xy);
  #elif defined(ARTICLE)
    p = position; int m = 0; vT = uv; vC = vec3(1.); vL = mix(bas.rgb, haut.rgb, clamp((p.y - bornes.x) / bornes.y, 0., 1.)); vL = vL * vL * maxi * (.62 + .38 * max(n.z, 0.) + .22 * max(n.y, 0.));
  #else
    p = position; vec3 a = abs(n); vT = (a.x > a.y && a.x > a.z ? p.yz : a.y > a.z ? p.xz : p.yx) / .9; vC = teinte; vS = aspect.w;
  #endif
  #if defined(MEUBLE) || defined(CARTE)
    vec4 c = texelFetch(tableMat, ivec2(0, m), 0); vC *= c.rgb; vM = texelFetch(tableMat, ivec2(1, m), 0); vI = texelFetch(tableMat, ivec2(2, m), 0); vS = c.a;
  #elif defined(LIVRE)
    vM = vec4(.5, 0., 0., 1.);
  #elif defined(ARTICLE)
    vM = vec4(teinteA.yz, 0., teinteA.w);
  #else
    #ifdef VITRE
      vM = vec4(aspect.y, aspect.z, aspect.x, .16);
    #else
      vM = vec4(aspect.y, aspect.z, aspect.x, 1.);
    #endif
  #endif
  vec4 w = M * vec4(p, 1.); vP = w.xyz; vN = mat3(M) * n; gl_Position = projectionMatrix * viewMatrix * w;
}`;

const FS = `
precision highp float; precision highp int; precision highp sampler3D; precision highp sampler2DArray; precision highp samplerCube;
uniform sampler2DArray fils; uniform sampler3D volume, sens; uniform vec3 coinV, tailleV; uniform float maxi, miroir, envForce, reflet, opaciteG; uniform vec2 ecran;
uniform samplerCube env; uniform vec3 envPos, bMin, bMax; uniform sampler2D images, sol, dos, couv;
#ifdef CARTE
  uniform sampler2D carte;
#endif
#ifdef ARTICLE
  uniform sampler2D etiquette, orm, relief; uniform vec3 fond;
#endif
centroid in vec3 vP, vN, vL, vC; centroid in vec2 vT, vU; flat in vec4 vM; flat in vec4 vI; flat in float vS;
out vec4 sortie;
vec3 lin(vec3 c) { return c * (c * (c * .305306011 + .682171111) + .012522878); }
vec3 tourner(vec3 n, vec2 d) { // normale de texture, sans tangentes
  vec3 q0 = dFdx(vP), q1 = dFdy(vP); vec2 s0 = dFdx(vT), s1 = dFdy(vT);
  vec3 a = cross(q1, n), b = cross(n, q0), T = a * s0.x + b * s1.x, B = a * s0.y + b * s1.y; float k = max(dot(T, T), dot(B, B)); return k < 1e-16 ? n : normalize(n - (T * d.x + B * d.y) * inversesqrt(k));
}
void main() {
  if (miroir > .5 && vP.y < .004) discard;
  bool face = gl_FrontFacing; if (miroir > .5) face = !face;
  vec3 v = normalize(cameraPosition - vP), n = normalize(vN);
  #if defined(VITRE) && (defined(MEUBLE) || defined(ARTICLE))
    if (!face) discard; // une vitre a deux faces : une seule couche suffit
    vec3 plan = normalize(cross(dFdx(vP), dFdy(vP))); if (dot(plan, v) < 0.) plan = -plan; if (dot(n, plan) < .85) n = plan; // vitre plate aux bords arrondis
  #endif
  #ifdef CARTE
    if (!face) discard;
  #else
    if (dot(n, v) < 0. && !face) n = -n;
  #endif
  float ru = vM.x, me = vM.y, em = vM.z, op = vM.w; vec3 c = vC, l = vL; vec3 n0 = n;
  #if defined(LIVRE)
    float num = vI.x;
    if (vS > .5 && vS < 1.5) { vec2 u = (vec2(mod(num, 32.), floor(num / 32.)) + clamp(vT, .01, .99)) / vec2(32., 4.); c = lin(texture(dos, vec2(u.x, u.y)).rgb); }
    else if (vS > 1.5 && vS < 2.5) { vec2 u = (vec2(mod(num, 16.), floor(num / 16.)) + clamp(vT, .004, .996)) / vec2(16., 8.); c = lin(texture(couv, u).rgb); }
    else if (vS > 2.5) { float r = fract(sin(floor(vT.x * 46.) * 12.9) * 43758.5); c = vec3(.86, .80, .68) * (.80 + .2 * r); ru = .9; }
    if (vI.y > .5 && vS < 2.5) { vec4 t = texture(fils, vec3(vT * vec2(.12, .5), 6.)); n = tourner(n, (t.ba - .5) * 1.1); c *= t.r * 1.59; ru = .4; }
  #elif defined(ARTICLE)
    #ifdef ETIQUETTE
      c = lin(texture(etiquette, vT).rgb) * fond; vec4 t = texture(orm, vT); ru = clamp(t.g, .08, 1.); me = t.b; c *= mix(1., t.r, .6);
      #ifdef RELIEF
        vec4 r = texture(relief, vT); n = tourner(n, vec2(r.r - .5, .5 - r.g) * 2.);
      #endif
    #else
      c = fond;
    #endif
  #else
    if (vS < -.5) { c = lin(texture(images, vI.xy + clamp(vT, 0., 1.) * vI.zw).rgb); }
    else { vec4 t = texture(fils, vec3(vT, vS)); float k = min(t.r * 1.594, 1.6); c *= k; ru = clamp(ru + (t.g - .5), .04, 1.); n = tourner(n, (t.ba - .5) * 2.); }
  #endif
  vec3 q = (vP + n0 * .14 - coinV) / tailleV; q = vec3(q.x, 1. - q.z, q.y); vec4 vs = texture(sens, q); vec3 dv = vs.rgb * 2. - 1.; float fo = clamp(length(dv), 0., 1.); vec3 D = dv / max(fo, .01);
  vec3 lv = texture(volume, q).rgb; lv = lv * lv * maxi;
  #ifdef CARTE
    l = texture(carte, vU).rgb; l = l * l * maxi;
    #ifdef SANSCARTE
      l = vec3(.5);
    #endif
  #elif defined(VOLUME)
    l = lv * (.55 + .9 * fo * max(dot(n0, D), 0.) + .15 * n0.y);
  #endif
  float a0 = .5 + .5 * dot(n0, D), a1 = .5 + .5 * dot(n, D); l *= mix(1., (.25 + a1) / (.25 + a0), .5 + .5 * fo);
  vec3 dif = c * (1. - me) * l;
  ru = sqrt(clamp(ru * ru + min(dot(fwidth(n), fwidth(n)) * .5, .25), 0., 1.));
  // reflets : la pièce vue depuis son centre, corrigée par ses murs
  vec3 R = reflect(-v, n), rp = vP; float nv = max(dot(n, v), .001); vec3 F0 = mix(vec3(.04), c, me);
  vec3 t1 = (bMin - rp) / R, t2 = (bMax - rp) / R, tm = max(t1, t2); float dist = min(min(tm.x, tm.y), tm.z); vec3 E = textureLod(env, rp + R * dist - envPos, sqrt(ru) * 6.5).rgb;
  float ll = dot(l, vec3(.33)), occ = clamp(ll / max(dot(lv, vec3(.33)), .02), 0., 1.15); E *= mix(1., occ, .75) ;
  float vernis = 0.;
  #ifdef CARTE
    if (reflet > 0. && n0.y > .9 && vP.y < .03 && vS > -.5) { vec2 u = gl_FragCoord.xy / ecran + (n.xz - n0.xz) * .10; vec4 g = vec4(0.); float lo = ru * 7.5; for (int i = 0; i < 5; i++) { float a = float(i) * 2.4 + 6.28 * fract(52.98 * fract(dot(gl_FragCoord.xy, vec2(.0671, .00584)))); g += textureLod(sol, u + vec2(cos(a), sin(a)) * sqrt(float(i) / 5.) * ru * .035, lo); } g /= 5.; E = mix(E, g.rgb, reflet); vernis = reflet; }
  #endif
  vec4 k4 = ru * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a4 = min(k4.x * k4.x, exp2(-9.28 * nv)) * k4.x + k4.y; vec2 AB = vec2(-1.04, 1.04) * a4 + k4.zw; vec3 S = F0 * AB.x + AB.y; S = S * (1. + 1.6 * vernis) + .035 * vernis * (1. - ru);
  vec3 col = dif * (1. - S * (1. - me)) + E * S * envForce;
  vec3 h = normalize(v + D); float al = max(ru * ru, .02), nh = max(dot(n, h), 0.), dd = nh * nh * (al * al - 1.) + 1.; col += lv * fo * min(al * al / (dd * dd) * .25, 6.) * max(dot(n, D), 0.) * mix(F0, vec3(1.), .04) * occ * .55;
  if (em > 0.) col = vS < -.5 ? c * em * 1.5 : mix(c, vec3(1.), .06) * em * 1.0;
  if (op < .99) { vec3 re = min(E, vec3(1.6)) * S * envForce; sortie = vec4(col * op * .35 + re, clamp(dot(S, vec3(.33)) + op * .5, 0., 1.)); if (envForce < .01) sortie = vec4(0.); }
  else sortie = vec4(col, 1.);
  sortie.rgb = min(sortie.rgb, vec3(9.));
}`;

export function creerMatieres(commun) {
  const cache = new Map();
  /** sorte : MEUBLE, CARTE, LIVRE ou VOLUME. */
  return (sorte, { verre = false, propres = null, defs = {} } = {}) => {
    const cle = `${sorte}${verre}`;
    if (!propres && cache.has(cle)) return cache.get(cle);
    const m = new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3, vertexShader: VS, fragmentShader: FS, defines: { [sorte]: 1, ...(verre ? { VITRE: 1 } : {}), ...defs }, side: THREE.DoubleSide, uniforms: { ...commun, ...(propres || {}) },
      ...(verre ? { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor } : {}),
    });
    if (!propres) cache.set(cle, m);
    return m;
  };
}

const image = (url) => new Promise((ok, ko) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ko(new Error(url)); i.src = url; });
export async function texture(url, { mips = true, aniso = 8 } = {}) {
  const t = new THREE.Texture(await image(url)); t.flipY = false; t.generateMipmaps = mips; t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.anisotropy = aniso; t.needsUpdate = true; return t;
}
/** Réunit les deux planches de matières : teinte, rugosité, normale x, normale y ; une couche par matière. */
export async function filsDe(dossier) {
  const [a, b] = await Promise.all([image(`${dossier}/teinte.webp`), image(`${dossier}/normale.webp`)]), N = 512, n = a.height / N;
  const c = document.createElement('canvas'); c.width = c.height = N; const x = c.getContext('2d', { willReadFrequently: true }), D = new Uint8Array(N * N * n * 4);
  for (let k = 0; k < n; k++) {
    x.drawImage(a, 0, k * N, N, N, 0, 0, N, N); const p = x.getImageData(0, 0, N, N).data; x.drawImage(b, 0, k * N, N, N, 0, 0, N, N); const q = x.getImageData(0, 0, N, N).data;
    for (let i = 0, o = k * N * N * 4; i < p.length; i += 4, o += 4) { D[o] = p[i]; D[o + 1] = p[i + 1]; D[o + 2] = q[i]; D[o + 3] = q[i + 1]; }
  }
  const t = new THREE.DataArrayTexture(D, N, N, n); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}
