"""Feuilles, pétales et aiguilles isolés, en teinte neutre (la couleur du coloris les multiplie).
sprite(nom) -> (rgba float N x N, relief). Base de la feuille en bas au milieu, pointe en haut."""
import numpy as np, os
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from bruit import marche, fft, baver
N = 512; K = 2; F = {}
def f_(nom, **k):
    def d(g): F[nom] = (g, k); return g
    return d


def contour(prof, n=160, dents=0, amp=0., pointe=1.):
    """demi-largeur prof(t) -> polygone (x, y) dans [0,1]² ; dents = nombre de dents par côté"""
    t = np.linspace(0, 1, n); w = prof(t)
    if dents: s = (t * dents) % 1; w = w * (1 - amp * s ** 1.5 * marche(t, .04, .12)) if amp > 0 else w * (1 + amp * (.5 + .5 * np.cos(t * dents * 2 * np.pi)) * marche(t, .03, .1))
    return np.r_[np.c_[.5 - w, t], np.c_[.5 + w, t][::-1]]


def nervures(prof, nb, angle=.55, courbe=.25, t0=.08, t1=.9):
    """nervure centrale et nervures latérales arquées vers la pointe"""
    L = [([(.5, 0), (.5, .97)], .016)]
    for a in np.linspace(t0, t1, nb):
        for s in (-1, 1):
            q = np.linspace(0, 1, 9); w = float(prof(np.array([min(a + angle * .3, .97)]))[0]) * 1.02
            L.append((np.c_[.5 + s * w * q, a + angle * w * q + courbe * w * q ** 2 * 1.2], .0065))
    return L


def rendre(poly, veines, pli=.09, tige=.0, bruit_=1, bord=.05, clair=.12, base=.80):
    """remplit le contour et peint : dégradé, moitié à l'ombre, nervures claires, liseré"""
    n = N * K; P = lambda q: [(x * .94 * n + .03 * n, (1 - (y * .94 + .03)) * n) for x, y in q]; polys = poly if isinstance(poly, list) else [poly]
    A = Image.new('L', (n, n)); d = ImageDraw.Draw(A)
    for q in polys: d.polygon(P(q), fill=255)
    V = Image.new('L', (n, n)); dv = ImageDraw.Draw(V)
    for q, e in veines:
        q = P(q)
        for i in range(len(q) - 1): dv.line([q[i], q[i + 1]], fill=255, width=max(1, int(e * n * (1 - .6 * i / max(len(q) - 1, 1)))))
    if tige: d.line(P([(.5, -.02), (.5, .5)]), fill=255, width=int(tige * n))
    a = np.asarray(A.resize((N, N), Image.BOX), 'f4') / 255; v = nd.gaussian_filter(np.asarray(V.resize((N, N), Image.BOX), 'f4') / 255, .8); vl = nd.gaussian_filter(v, 9)
    y, x = np.mgrid[:N, :N] / N; t = 1 - y; e = nd.distance_transform_edt(a > .5) / N
    L = base - .10 + .17 * marche(t, 0, .9) - pli * marche(x, .485, .515) + clair * v - .06 * np.clip(vl * 2.4, 0, 1) * (1 - v) + bord * (1 - marche(e, .003, .016))
    L += bruit_ * (.05 * (fft(N, 7, 4, 1.8) - .5) + .035 * (fft(N, 8, 40, 1) - .5)); L = np.clip(L, .3, 1); k = marche(L, .62, .98)
    c = np.stack([L * (.90 + .13 * k), L, L * (.96 - .16 * k)], -1); h = .5 * np.clip(e / .07, 0, 1) ** .5 - .5 * vl * 1.6 - .25 * v
    return np.dstack([baver(np.clip(c, 0, 1), a), a]), h


ov = lambda l, a=.55, b=.9: (lambda t: l * (t ** a * (1 - t) ** b) / ((a / (a + b)) ** a * (b / (a + b)) ** b))
def simple(l, a, b, nb, dents=0, amp=0., angle=.55, **k): p = ov(l, a, b); return rendre(contour(p, 400, dents, amp), nervures(p, nb, angle), **k)
def polaire(lobes, creux_=.45, dents=0, amp=.08, large=1., centre=(.5, .28), bout=1.6):
    """lobes : [(angle depuis le haut en degrés, longueur, largeur angulaire)]"""
    a = np.linspace(-np.pi, np.pi, 900); r = np.full_like(a, .10)
    for g, l, w in lobes: d = np.abs((a - np.radians(g) + np.pi) % (2 * np.pi) - np.pi) / np.radians(w); r = np.maximum(r, l * np.clip(1 - d ** bout * (1 - creux_), 0, 1) * (d < 1.6))
    r = nd.gaussian_filter1d(r, 4, mode='wrap')
    if dents: r = r * (1 - amp * (((np.abs(a) / np.pi * dents) % 1) - .5))
    q = np.c_[centre[0] + r * np.sin(a) * large, centre[1] + r * np.cos(a)]; V = [([(.5, 0), centre], .016)]
    for g, l, w in lobes:
        e = np.array([np.sin(np.radians(g)) * large, np.cos(np.radians(g))]); c = np.array(centre); V.append(([c, c + e * l * .5, c + e * l * .93], .013))
        for s in np.linspace(.25, .8, 5):
            for m in (-1, 1): u = np.radians(g + m * 42); V.append(([c + e * l * s, c + e * l * s + np.array([np.sin(u) * large, np.cos(u)]) * l * .24 * (1.1 - s)], .005))
    return q, V


f_('ovale')(lambda: simple(.29, .6, .85, 8)); f_('hetre')(lambda: simple(.31, .62, .72, 9, 9, -.05, clair=.14)); f_('charme')(lambda: simple(.27, .5, .85, 12, 26, .13)); f_('orme')(lambda: simple(.31, .5, .7, 11, 22, .16)); f_('laurier')(lambda: simple(.17, .65, .8, 9, clair=.08, bord=.09))
f_('cerisier')(lambda: simple(.24, .55, .95, 8, 30, .10)); f_('saule')(lambda: simple(.085, .5, .9, 10, angle=.9, clair=.10)); f_('olivier')(lambda: simple(.10, .6, .7, 4, clair=.08, bord=.08)); f_('eucalyptus')(lambda: simple(.11, .35, 1., 9, angle=.8)); f_('magnolia')(lambda: simple(.25, .8, .6, 9)); f_('lance')(lambda: simple(.13, .45, .95, 9))
f_('bambou')(lambda: simple(.085, .3, 1.05, 0, clair=.10)); f_('chataignier')(lambda: simple(.18, .5, .85, 15, 16, .22, angle=.9)); f_('bouleau')(lambda: simple(.31, .38, 1.0, 6, 18, .18)); f_('buis')(lambda: simple(.30, .6, .45, 4, clair=.07, bord=.10)); f_('houx')(lambda: rendre(contour(ov(.30, .6, .7), 500, 5, -.42), nervures(ov(.2, .6, .7), 5), bord=.13))
@f_('tilleul')
def _(): p = lambda t: .42 * np.clip(t + .012, 0, 1) ** .28 * np.clip(1 - t, 0, 1) ** .78 * 1.3; return rendre(contour(p, 500, 24, .09), nervures(p, 7, .5))
@f_('peuplier')
def _(): p = lambda t: .40 * np.clip(t + .01, 0, 1) ** .3 * np.clip(1 - t, 0, 1) ** .95 * 1.4; return rendre(contour(p, 500, 14, -.05), nervures(p, 6, .5))
@f_('rond')
def _(): p = lambda t: .46 * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)); return rendre(contour(p, 400, 12, -.06), nervures(p, 5, .5))
@f_('chene')
def _(): e = ov(.30, .85, .5); p = lambda t: e(t) * (.79 + .21 * np.sin(t * 4.6 * 2 * np.pi - 1.2)); return rendre(contour(p, 500), nervures(e, 5, .75, t0=.12, t1=.82))
@f_('chene_rouge')
def _(): e = ov(.42, .8, .55); p = lambda t: e(t) * (.55 + .45 * np.abs(np.sin(t * 3.6 * np.pi - .5)) ** .7); return rendre(contour(p, 600, 13, .18), nervures(e, 4, .9))
f_('erable')(lambda: rendre(*polaire([(0, .70, 27), (52, .60, 25), (-52, .60, 25), (108, .36, 26), (-108, .36, 26)], .40, 22, .24, .98)))
f_('erable_japon')(lambda: rendre(*polaire([(0, .70, 15), (36, .64, 14), (-36, .64, 14), (74, .52, 13), (-74, .52, 13), (116, .33, 13), (-116, .33, 13)], .22, 40, .14, 1., bout=1.1)))
f_('platane')(lambda: rendre(*polaire([(0, .66, 36), (58, .58, 34), (-58, .58, 34), (112, .34, 32), (-112, .34, 32)], .52, 17, .22, .98))); f_('vigne')(lambda: rendre(*polaire([(0, .60, 42), (64, .53, 40), (-64, .53, 40), (128, .40, 38), (-128, .40, 38)], .62, 26, .16, 1., (.5, .36)))); f_('lierre')(lambda: rendre(*polaire([(0, .64, 34), (62, .47, 34), (-62, .47, 34), (120, .30, 36), (-120, .30, 36)], .50, 0, 0, 1., (.5, .30), 1.3), clair=.20))
f_('figuier')(lambda: rendre(*polaire([(0, .66, 27), (54, .56, 26), (-54, .56, 26), (114, .32, 30), (-114, .32, 30)], .36, 9, .06, .95, bout=2.4)))
@f_('ginkgo')
def _():
    a = np.radians(np.linspace(-62, 62, 300)); r = .74 * (1 - .05 * np.sin(a * 21) ** 2 - .32 * np.exp(-(a / .035) ** 2)); q = np.c_[.5 + r * np.sin(a) * .70, .2 + r * np.cos(a)]; V = [([(.5, 0), (.5, .2)], .02)]
    for g in np.linspace(-58, 58, 23): V.append(([(.5, .2), (.5 + .7 * np.sin(np.radians(g)) * .7, .2 + .7 * np.cos(np.radians(g)))], .005))
    return rendre(np.r_[[(.5, .2)], q], V, tige=.022, pli=0)
def composee(une, paires, l, larg, ang=62, bout=True, t0=.16, forme=None, rac=.012):
    """feuille composée : folioles tamponnées le long d'un rachis"""
    forme = forme or (lambda t: 1 - .55 * abs(t - .4) ** 1.2)
    s, h = sprite(une); O = np.zeros((N, N, 4), 'f4'); H = np.zeros((N, N), 'f4'); R = Image.new('L', (N, N)); ImageDraw.Draw(R).line([(N / 2, N), (N / 2, N * (.03 + .8 * l * forme(.9)))], fill=255, width=max(2, int(rac * N))); r = np.asarray(R, 'f4') / 255
    O[..., :3] = [.80, .82, .66]; O[..., 3] = r; T = np.linspace(t0, .93, paires); W = [(t, s_ * ang * (1 - .35 * t)) for t in T for s_ in (-1, 1)] + ([(.90, 0)] if bout else [])
    haut = .97 - l * forme(.9) * (.9 if bout else .55)
    for i, (t, g) in enumerate(W):
        L = l * forme(t); a = np.radians(g); y, x = np.mgrid[:N, :N]; X = x / N - .5; Y = (1 - y / N) - t / .93 * haut; u = X * np.cos(a) - Y * np.sin(a); v = X * np.sin(a) + Y * np.cos(a)
        cx, cy = (u / (L * larg * 2) + .5) * N, (1 - v / L) * N; q = np.stack([nd.map_coordinates(s[..., k], [cy, cx], order=1, cval=0) for k in range(4)], -1); hh = nd.map_coordinates(h, [cy, cx], order=1, cval=0); m = q[..., 3:]; q[..., :3] *= .94 + .06 * np.sin(i * 7.3)
        O[..., :3] = O[..., :3] * (1 - m) + q[..., :3] * m; O[..., 3] = np.maximum(O[..., 3], m[..., 0]); H = H * (1 - m[..., 0]) + hh * m[..., 0]
    return np.dstack([baver(O[..., :3], O[..., 3]), O[..., 3]]), H
f_('frene')(lambda: composee('charme', 5, .34, .72)); f_('noyer')(lambda: composee('ovale', 4, .38, .62)); f_('sorbier')(lambda: composee('charme', 8, .30, .42)); f_('acacia')(lambda: composee('buis', 8, .24, .55, 75)); f_('mimosa')(lambda: composee('saule', 26, .24, 1.0, 78, t0=.05)); f_('jacaranda')(lambda: composee('acacia', 11, .30, .36, 66, t0=.08)); f_('glycine')(lambda: composee('ovale', 7, .36, .46, 60))
f_('fougere')(lambda: composee('pinnule', 22, .47, .22, 72, t0=.05, forme=lambda t: np.clip((t + .10) * 5, 0, 1) * (1 - t) ** .75 + .03)); f_('pinnule')(lambda: composee('buis', 15, .20, 1.15, 74, t0=.03, forme=lambda t: (1 - t) ** .5 * .9 + .08, rac=.03)); f_('fougere_dentee')(lambda: composee('chataignier', 20, .42, .44, 76, t0=.05, forme=lambda t: np.sin(np.pi * np.clip(t * .85 + .16, 0, 1)) ** .8))
f_('palme')(lambda: composee('bambou', 34, .52, 1.0, 58, t0=.06, forme=lambda t: np.sin(np.pi * np.clip(t * .78 + .16, 0, 1)) ** .6, rac=.02)); f_('persil')(lambda: composee('erable_japon', 5, .46, .9, 60, t0=.2))
@f_('trefle')
def _():
    s, h = sprite('coeur'); O = np.zeros((N, N, 4), 'f4'); O[..., :3] = .8; y, x = np.mgrid[:N, :N]
    for g in (0, 118, -118):
        a = np.radians(g); X, Y = x / N - .5, 1 - y / N - .42; u, v = X * np.cos(a) - Y * np.sin(a), X * np.sin(a) + Y * np.cos(a); q = np.stack([nd.map_coordinates(s[..., k], [(1 - v / .5) * N, (u / .5 + .5) * N], order=1, cval=0) for k in range(4)], -1); m = q[..., 3:]; O[..., :3] = O[..., :3] * (1 - m) + q[..., :3] * m; O[..., 3] = np.maximum(O[..., 3], m[..., 0])
    return np.dstack([baver(O[..., :3], O[..., 3]), O[..., 3]]), O[..., 1] * O[..., 3]
@f_('coeur')
def _():
    t = np.linspace(0, 2 * np.pi, 300); x = 16 * np.sin(t) ** 3; y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t); q = np.c_[.5 + x / 36, (y + 17) / 30 * .98]; p = ov(.4, .8, .4); return rendre(q, nervures(p, 5, .7), clair=.10)
@f_('nenuphar')
def _():
    a = np.radians(np.linspace(-170, 170, 300)); q = np.r_[[(.5, .5)], np.c_[.5 + .49 * np.sin(a), .5 + .49 * np.cos(a)]]; return rendre(q, [([(.5, .5), (.5 + .46 * np.sin(np.radians(g)), .5 + .46 * np.cos(np.radians(g)))], .007) for g in np.linspace(-160, 160, 19)], pli=0, bord=.12)
@f_('monstera')
def _():
    p = lambda t: .47 * np.clip(t + .02, 0, 1) ** .35 * np.clip(1 - t, 0, 1) ** .55 * 1.35; q = contour(p, 400); s = []; r, h = rendre(q, nervures(p, 7, .5)); y, x = np.mgrid[:N, :N] / N; t = 1 - y; X = np.abs(x - .5)
    for a in np.linspace(.18, .78, 6): d = np.abs(t - (a + X * .55)); r[..., 3] *= 1 - marche(.026 * marche(X, .13, .24) - d, 0, .006)
    return r, h
# brins, aiguilles, pétales
@f_('brin')
def _():
    p = lambda t: .10 * (1 - t) ** .55 * np.minimum(t * 12 + .5, 1); return rendre(contour(p, 200), [([(.5 + o, 0), (.5 + o * .25, .95)], .008) for o in (-.05, 0, .05)], pli=.07, clair=.08, base=.78)
f_('aiguille')(lambda: rendre(contour(lambda t: .16 * np.minimum(1, (1 - t) * 6) ** .6 * np.minimum(1, t * 10 + .4), 200), [([(.5, 0), (.5, .96)], .05)], pli=.12, clair=.16, bord=0, base=.74)); f_('ecaille')(lambda: simple(.30, .5, .6, 0, clair=.10))
def petale(q, stries=9, fond=.22, **k):
    r, h = rendre(q, [([(.5, 0), (.5 + o, .5), (.5 + o * 1.5, .92)], .004) for o in np.linspace(-.24, .24, stries)], pli=0, clair=.05, bord=.04, base=.90, **k); t = 1 - np.mgrid[:N, :N][0] / N; g = 1 - fond * (1 - marche(t, .02, .5)); r[..., :3] = np.clip(r[..., 1:2] ** .5 * 1.02, 0, 1) * np.stack([g ** .45, g, g ** .8], -1); return r, h
f_('petale_rond')(lambda: petale(contour(ov(.42, .75, .38), 300))); f_('petale_pointu')(lambda: petale(contour(ov(.27, .7, .75), 300))); f_('petale_long')(lambda: petale(contour(ov(.16, .55, .35), 300), 5)); f_('petale_coeur')(lambda: petale(np.r_[contour(ov(.42, .9, .28), 300)[:298], [(.5, .87)], contour(ov(.42, .9, .28), 300)[302:]]))
@f_('petale_frange')
def _(): a = np.radians(np.linspace(-48, 48, 240)); r = .98 - .10 * (np.arange(240) % 14 / 14); return petale(np.r_[[(.47, 0), (.53, 0)], np.c_[.5 + r * np.sin(a) * .62, r * np.cos(a)][::-1]], 11)
@f_('petale_ondule')
def _(): p = ov(.42, .7, .32); return petale(contour(lambda t: p(t) * (1 + .05 * np.sin(t * 40) * t), 300), 13)



def coeur_fleur(n, r0, sombre=.55, anneau=0.):
    y, x = (np.mgrid[:N, :N] - N / 2) / (N / 2); L = np.zeros((N, N)); i = np.arange(n) + .5; r = np.sqrt(i / n) * .93; a = i * 2.399963; from scipy.spatial import cKDTree; d, k = cKDTree(np.c_[r * np.cos(a), r * np.sin(a)]).query(np.c_[x.ravel(), y.ravel()]); d = d.reshape(N, N) * np.sqrt(n); k = k.reshape(N, N) / n; R = np.hypot(x, y); L = np.clip(1 - (d / r0) ** 2, 0, 1) ** .6; b = sombre + (1 - sombre) * marche(k, .1, .85); b = b * (1 - anneau * np.exp(-((R - .45) / .16) ** 2)); c = (.45 + .55 * L) * b; al = 1 - marche(R, .93, .97); return np.dstack([c, c * .97, c * .9, al]), L * .8
f_('disque_fin')(lambda: coeur_fleur(420, .95)); f_('disque_gros')(lambda: coeur_fleur(900, .92, .30, .3)); f_('disque_plat')(lambda: coeur_fleur(90, 1.0, .8))
@f_('uni')
def _(): r = fft(N, 11, 5, 1.8, 1, .1); return np.dstack([.86 + .12 * r] * 3 + [r * 0 + 1]), r * .2
_c = {}
def sprite(nom):
    if nom not in _c:
        q = f'/home/user/w/tex/sprites/{nom}.npz'
        if os.path.exists(q): z = np.load(q); _c[nom] = (z['c'].astype('f4') / 255, z['h'].astype('f4'))
        else: c, h = F[nom][0](); os.makedirs(os.path.dirname(q), exist_ok=True); np.savez_compressed(q[:-4] + f'.{os.getpid()}.npz', c=(np.clip(c, 0, 1) * 255 + .5).astype('u1'), h=h.astype('f2')); os.replace(q[:-4] + f'.{os.getpid()}.npz', q); _c[nom] = (np.clip(c, 0, 1), h)
    return _c[nom]



PLANCHES = {'plantes': ['ovale', 'lance', 'coeur', 'lierre', 'trefle', 'fougere', 'fougere_dentee', 'brin', 'nenuphar', 'rond', 'persil', 'monstera', 'bambou', 'vigne', 'charme', 'palme'],
            'petales': ['petale_rond', 'petale_pointu', 'petale_long', 'petale_coeur', 'petale_frange', 'petale_ondule', 'disque_fin', 'disque_gros', 'disque_plat', 'uni', 'pinnule', 'saule', 'erable_japon', 'olivier', 'chataignier', 'laurier']}
class Rect(tuple):
    """case d'une planche, resserrée autour du dessin ; f = part de la largeur gardée"""
_r = {}
def case(nom, m=.004, serre=True):
    k = (nom, serre)
    if k in _r: return _r[k]
    for p, l in PLANCHES.items():
        if nom in l:
            i = l.index(nom); x = np.nonzero(sprite(nom)[0][..., 3].max(0) > .05)[0]; f = max(N / 2 - x[0], x[-1] + 1 - N / 2) * 2 / N + .02 if serre else 1; f = 1 if f > .88 else f; c = i % 4 / 4 + .125; h = .125 * f - (m if f == 1 else 0)
            r = _r[k] = Rect((c - h, 1 - (i // 4 + 1) / 4 + m, c + h, 1 - i // 4 / 4 - m)); r.f = f; return r
    raise KeyError(nom)
def planches():
    from bruit import img, normale
    for p, l in PLANCHES.items():
        C, H = np.zeros((4 * N, 4 * N, 4), 'f4'), np.zeros((4 * N, 4 * N, 3), 'f4')
        for i, n in enumerate(l):
            c, h = sprite(n); y, x = divmod(i, 4); sl = (slice(y * N, y * N + N), slice(x * N, x * N + N)); q = c.copy(); q[..., :3] /= max(np.percentile(q[..., :3][q[..., 3] > .5].max(-1), 96), .3); q[..., 3] = np.clip((q[..., 3] - .1) / .8, 0, 1); C[sl] = np.clip(q, 0, 1); H[sl] = normale(nd.gaussian_filter(h, 1.2), 16) * .5 + .5
        img(C).save(f'/home/user/w/tex/T_{p}_C.png'); img(H).save(f'/home/user/w/tex/T_{p}_N.png')


if __name__ == '__main__':
    import sys, shutil
    from concurrent.futures import ProcessPoolExecutor
    if 'refaire' in sys.argv: shutil.rmtree('/home/user/w/tex/sprites', True)
    for n in ('charme', 'ovale', 'buis', 'saule', 'bambou', 'chataignier', 'coeur', 'erable_japon', 'acacia', 'pinnule'): sprite(n)
    with ProcessPoolExecutor(4) as e: list(e.map(sprite, F))
    planches(); c = 12; im = Image.new('RGB', (c * 150, -(-len(F) // c) * 150), '#26302a')
    for i, n in enumerate(F):
        s, _ = sprite(n); s = s.copy(); s[..., :3] *= [.95, .75, .85] if 'petale' in n else [.62, .85, .38]; v = Image.fromarray((np.clip(s, 0, 1) * 255).astype('u1')).resize((146, 146), Image.LANCZOS); im.paste(v, (i % c * 150 + 2, i // c * 150 + 2), v)
    im.save('/tmp/feuilles.png'); print(len(F))
