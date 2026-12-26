/* De la scène à l'écran : reflet du sol, ombres de contact, halos des lampes, tons. */
const THREE = window.THREE;
const VS = 'out vec2 u; void main() { u = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const passe = (fs, uniforms, defines = {}) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VS, fragmentShader: `precision highp float; in vec2 u; out vec4 o;\n${fs}`, uniforms, defines, depthTest: false, depthWrite: false });
const cible = (l, h, plus = {}) => new THREE.WebGLRenderTarget(l, h, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, ...plus });
const NIVEAUX = 5;

export class Image3D {
  constructor(rendu, commun, { leger = false } = {}) {
    Object.assign(this, { rendu, commun, leger });
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.toile = new THREE.Scene(); this.toile.add(this.quad); this.oeil = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.miroir = new THREE.PerspectiveCamera(); this.miroir.matrixAutoUpdate = false;
    const v = (x = null) => ({ value: x });
    this.ombre = passe(`uniform sampler2D prof; uniform vec2 taille; uniform vec4 opt; // proche, loin, tan(fov/2), aspect
      float z(vec2 p) { float d = texture(prof, p).r; return opt.x * opt.y / (opt.y - d * (opt.y - opt.x)); }
      vec3 lieu(vec2 p) { float d = z(p); return vec3((p * 2. - 1.) * vec2(opt.z * opt.w, opt.z) * d, -d); }
      void main() {
        vec3 P = lieu(u); if (-P.z > 60.) { o = vec4(1.); return; } vec2 e = 1. / taille; vec3 a = lieu(u + vec2(e.x, 0.)) - P, a2 = P - lieu(u - vec2(e.x, 0.)), b = lieu(u + vec2(0., e.y)) - P, b2 = P - lieu(u - vec2(0., e.y));
        vec3 N = normalize(cross(abs(a.z) < abs(a2.z) ? a : a2, abs(b.z) < abs(b2.z) ? b : b2)); float s = 0., t = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.2832, R = .34, k = R / (-P.z) / opt.z * .5; k = min(k, .16);
        for (int i = 0; i < NB; i++) { float r = (float(i) + .5) / float(NB), g = t + float(i) * 2.399963; vec3 Q = lieu(u + vec2(cos(g) / opt.w, sin(g)) * r * k) - P; float d2 = dot(Q, Q), c = max(dot(Q, N) - .012 - .004 * -P.z, 0.) / sqrt(d2 + 1e-5); s += c * max(1. - d2 / (R * R), 0.); }
        o = vec4(clamp(1. - 2.1 * s / float(NB), 0., 1.), -P.z, 0., 1.);
      }`, { prof: v(), taille: v(new THREE.Vector2()), opt: v(new THREE.Vector4()) }, { NB: leger ? 8 : 16 });
    this.floue = passe(`uniform sampler2D t; uniform vec2 pas; void main() { vec4 c = texture(t, u); float s = c.r, w = 1.; for (int i = -3; i <= 3; i++) { if (i == 0) continue; vec4 q = texture(t, u + pas * float(i)); float k = exp(-abs(q.g - c.g) * 9. / (.2 + c.g * .25)) ; s += q.r * k; w += k; } o = vec4(s / w, c.g, 0., 1.); }`, { t: v(), pas: v(new THREE.Vector2()) });
    this.descend = passe(`uniform sampler2D t; uniform vec2 pas; uniform float seuil; vec3 s(vec2 d) { vec3 c = min(texture(t, u + d * pas).rgb, vec3(14.)); return c; } void main() { vec3 c = s(vec2(0.)) * 4. + (s(vec2(-1.)) + s(vec2(1.)) + s(vec2(1., -1.)) + s(vec2(-1., 1.))) * 2. + s(vec2(2., 0.)) + s(vec2(-2., 0.)) + s(vec2(0., 2.)) + s(vec2(0., -2.)); c /= 16.; float l = max(c.r, max(c.g, c.b)); if (seuil > 0.) c *= max(l - seuil, 0.) / max(l, .001); o = vec4(c, 1.); }`, { t: v(), pas: v(new THREE.Vector2()), seuil: v(0) });
    this.monte = passe(`uniform sampler2D t, g; uniform vec2 pas; void main() { vec3 c = vec3(0.); for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) c += texture(t, u + vec2(x, y) * pas).rgb * float((2 - abs(x)) * (2 - abs(y))); o = vec4(c / 16. * .85 + texture(g, u).rgb, 1.); }`, { t: v(), g: v(), pas: v(new THREE.Vector2()) });
    this.fin = passe(`uniform sampler2D t, ao, halo; uniform float force, temps; uniform vec2 taille; uniform vec4 balance;
      vec3 tons(vec3 c) { float p = .76, d = .15, x = min(c.r, min(c.g, c.b)), f = x < .08 ? x - 6.25 * x * x : .04; c -= f; float m = max(c.r, max(c.g, c.b)); if (m < p) return c; float e = 1. - p, n = 1. - e * e / (m + e - p); c *= n / m; return mix(c, vec3(n), 1. - 1. / (d * (m - n) + 1.)); }
      void main() {
        vec3 c = texture(t, u).rgb; float l = max(c.r, max(c.g, c.b)), a = mix(texture(ao, u).r, 1., smoothstep(1.1, 2.2, l)); c *= mix(vec3(.10, .06, .12), vec3(1.), a); c += texture(halo, u).rgb * force;
        c *= 1.18; float g = dot(c, vec3(.2126, .7152, .0722)); c = max(mix(vec3(g), c, 1.06 * balance.w), 0.) * balance.rgb; c = pow(c / .42, vec3(1.05)) * .42; c = tons(c); vec2 q = u - .5; c *= 1. - dot(q, q) * .28;
        c = mix(c * 12.92, 1.055 * pow(max(c, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, c)); c += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5) / 180.; o = vec4(c, 1.);
      }`, { t: v(), ao: v(), halo: v(), force: v(.09), temps: v(0), balance: v(new THREE.Vector4(1, 1, 1, 1)), taille: v(new THREE.Vector2()) });
  }
  taille(l, h) {
    if (this.l === l && this.h === h) return;
    this.l = l; this.h = h; for (const c of [this.scene, this.sol, this.a1, this.a2, ...(this.d || []), ...(this.m || [])]) c?.dispose();
    this.scene = cible(l, h, { depthBuffer: true, samples: 4, depthTexture: new THREE.DepthTexture(l, h, THREE.UnsignedIntType) });
    const k = this.leger ? 3 : 2; this.sol = cible(Math.ceil(l / k), Math.ceil(h / k), { depthBuffer: true, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    const e = this.leger ? 2 : 1.5; this.a1 = cible(Math.ceil(l / e), Math.ceil(h / e)); this.a2 = this.a1.clone(); this.d = []; this.m = [];
    for (let i = 0, x = l, y = h; i < NIVEAUX; i++) { x = Math.max(2, x >> 1); y = Math.max(2, y >> 1); this.d.push(cible(x, y)); this.m.push(cible(x, y)); }
    this.commun.ecran.value.set(l, h); this.fin.uniforms.taille.value.set(l, h);
  }
  #passe(m, vers) { this.quad.material = m; this.rendu.setRenderTarget(vers); this.rendu.render(this.toile, this.oeil); }
  /** reflet : 0 pour s'en passer. */
  rendre(scene, cam, reflet = 0) {
    const r = this.rendu, c = this.commun; r.autoClear = true;
    cam.updateMatrixWorld();
    c.reflet.value = 0;
    if (reflet > 0) {
      const m = this.miroir; m.projectionMatrix.copy(cam.projectionMatrix); m.projectionMatrixInverse.copy(cam.projectionMatrixInverse); m.matrix.makeScale(1, -1, 1).multiply(cam.matrixWorld); m.matrixWorldNeedsUpdate = true;
      c.miroir.value = 1; c.sol.value = null; r.setRenderTarget(this.sol); r.clear(); r.render(scene, m); c.miroir.value = 0; c.sol.value = this.sol.texture; c.reflet.value = reflet;
    }
    r.setRenderTarget(this.scene); r.render(scene, cam);
    const o = this.ombre.uniforms; o.prof.value = this.scene.depthTexture; o.taille.value.set(this.a1.width, this.a1.height); o.opt.value.set(cam.near, cam.far, Math.tan(cam.fov * Math.PI / 360), cam.aspect); this.#passe(this.ombre, this.a1);
    const f = this.floue.uniforms; f.t.value = this.a1.texture; f.pas.value.set(1 / this.a1.width, 0); this.#passe(this.floue, this.a2); f.t.value = this.a2.texture; f.pas.value.set(0, 1 / this.a1.height); this.#passe(this.floue, this.a1);
    const d = this.descend.uniforms; let t = this.scene; this.d.forEach((q, i) => { d.t.value = t.texture; d.pas.value.set(.5 / q.width, .5 / q.height); d.seuil.value = i ? 0 : 1.0; this.#passe(this.descend, q); t = q; });
    const m = this.monte.uniforms; for (let i = NIVEAUX - 2; i >= 0; i--) { const q = this.m[i]; m.t.value = t.texture; m.g.value = this.d[i].texture; m.pas.value.set(1 / t.width, 1 / t.height); this.#passe(this.monte, q); t = q; }
    const e = this.fin.uniforms; e.t.value = this.scene.texture; e.ao.value = this.a1.texture; e.halo.value = t.texture; this.#passe(this.fin, null);
  }
}
