"""Outils pour les petites plantes, les champignons, les roches et le bois mort, plus le registre des modèles."""
import numpy as np
from kitv import *
from feuilles import case
MODELES = {}
F_ = lambda t, **k: {'tex': t, 'genre': 'feuille', **k}
O_ = lambda t, **k: {'tex': t, 'genre': 'opaque', **k}
K_ = lambda t, **k: {'tex': t, 'genre': 'coque', **k}
PL = {'zone_1': F_('plantes'), 'zone_2': F_('petales', trans=.45), 'zone_3': F_('petales', trans=.2)}
RECT = {'tige': (.80, .55, .84, .70), 'chap': (0, .5, .5, 1), 'chap_ec': (.5, .5, 1, 1), 'lam': (0, 0, .5, .5), 'pied': (.503, .003, .997, .497), 'uni': case('uni', serre=False)}
RECT['tige'] = (lambda c: (c[0] + .105, c[1] + .02, c[0] + .137, c[1] + .15))(case('brin', serre=False))


def modele(id, nom, lieux, variantes, mats, fam=None, vent=1., pose='sol', larg=None, **k):
    """variantes : [(id, nom, [zone_1, zone_2, zone_3])] ; la fonction reçoit (niveau de détail, générateur) et renvoie une Plante"""
    def d(f):
        assert id not in MODELES, id
        MODELES[id] = {'id': 'vegetation_' + id, 'nom': nom, 'lieux': lieux if isinstance(lieux, list) else [lieux], 'famille': fam or nom.split()[0], 'variantes': variantes, 'mats': mats, 'f': f, 'vent': vent, 'pose': pose, **k}; return f
    return d


def graine(s): import zlib; return zlib.crc32(s.encode())
def niv(lod, *v): return v[min(lod, len(v) - 1)]
def vers(part, rect, norm=True):
    """range les UV d'une pièce dans une case de la planche"""
    U = part[2]
    if norm: lo, hi = U.min(0), U.max(0); U = (U - lo) / np.maximum(hi - lo, 1e-9)
    r = case(rect, serre=False) if isinstance(rect, str) and rect not in RECT else RECT[rect] if isinstance(rect, str) else rect; part[2] = np.array(r[:2]) + U * (np.array(r[2:]) - r[:2]); return part


def tige(m, P, r, co=5, mat='zone_1', rect='tige', ph=0., fl=(0, .5), ao=1., bosse=0., g=0): m.tube(P, r, co, mat, 60, ph, fl, bosse=bosse, ao=ao, graine=g); return vers(m.parts[-1], rect)
def arc(p, d, l, plie, n=5, vers_=None):
    """ligne qui part de p dans la direction d et s'incline de `plie` radians vers l'extérieur"""
    d = unit(d); o = np.array([d[0], d[1], 0]); o = unit(o) if np.linalg.norm(o) > 1e-3 else np.array([1., 0, 0]); e = np.arcsin(np.clip(d[2], -1, 1)); t = np.linspace(0, 1, n); a = e - plie * t; D = o[None] * np.cos(a)[:, None] + Z3 * np.sin(a)[:, None]; return np.r_[[np.zeros(3)], np.cumsum((D[1:] + D[:-1]) / 2 * l / (n - 1), 0)] + p, D[-1]


def fleur(m, g, p, d, r, np_=13, w=.30, sp='petale_long', coeur='disque_fin', rc=.26, ouv=.12, rangs=1, tombe=.25, lod=0, mat='zone_2', matc='zone_3', ph=0., fl=.6, pli=.12, creux=.0, bombe=.45, serre=.0, hc=0.):
    """corolle : pétales en couronne, coeur bombé. ouv : 0 à plat, 1 fermée"""
    d = unit(np.asarray(d, float)); a, b = repere(d); q = niv(lod, 1, .7, .45); n = max(4, int(np_ * q)); se = niv(lod, 4, 2, 1)
    for k in range(rangs):
        f0 = g.uniform(0, 6); o = ouv + serre * k
        for i in range(n): f = f0 + (i + g.uniform(-.12, .12)) * 2 * pi / n; u = a * np.cos(f) + b * np.sin(f); m.lame(p + u * r * rc * .7 + d * r * .03 * k, u * np.cos(o * 1.5) + d * np.sin(o * 1.5), d * np.cos(o * 1.5) - u * np.sin(o * 1.5), r * (1 - rc * .7) * (1 - .22 * k) * g.uniform(.93, 1.05), r * w * 2 / q ** .8, mat, case(sp), se, tombe * g.uniform(.6, 1.4), pli, None, ph, (fl, fl + .1), (.72, 1), g.uniform(-.2, .2), creux)
    if coeur:
        t = np.linspace(0, 1, niv(lod, 5, 3, 2)); c = np.c_[r * rc * (1 - t), r * rc * bombe * (1 - (1 - t) ** 2) + hc * r * t][::1]; R = np.c_[a, b, d]; m.tour(c[::-1] * [1, 1], niv(lod, 14, 8, 5), matc, p, R, fl=fl, ph=ph); vers(m.parts[-1], coeur, False); k = m.parts[-1]; k[1] = unit(k[1] * np.sign((k[1] @ d) + 1e-9)[:, None]); k[4] = k[4][:, ::-1]


def dome(r, h, n, t0=0., bord=.0): t = np.linspace(t0, 1, n) * pi / 2; return np.c_[r * np.sin(t), h * np.cos(t)]


def champignon(m, g, p, h, rp, rc, hc, lod=0, chapeau='chap', forme='dome', pench=.15, anneau=False, bulbe=.3, taches=0, creux_=0., lamelles=True, mat=('zone_1', 'zone_2', 'zone_3'), onde=.04, taille_tache=.10, gorge=.35):
    """pied courbé, chapeau de révolution déformé, lamelles modelées dessous, verrues en relief"""
    co = niv(lod, 24, 12, 6, 4); a = g.uniform(0, 6); t = np.linspace(0, 1, niv(lod, 8, 5, 3, 2)); P = np.c_[np.cos(a) * pench * h * t ** 1.6, np.sin(a) * pench * h * t ** 1.6, h * t] + p; R = rp * (1 - .22 * t + bulbe * np.exp(-((t - .06) / .16) ** 2) + .18 * np.exp(-((t - 1) / .08) ** 2)); tige(m, P, R, niv(lod, 14, 8, 4, 3), mat[1], 'pied', fl=(0, .12), ao=np.interp(t, [0, .15, .75, 1], [.6, 1, .95, .5]), bosse=.02 if lod == 0 else 0, g=int(g.integers(99)))
    ax = unit(P[-1] - P[-2] + [np.cos(a) * pench * .8, np.sin(a) * pench * .8, 0]); X, Y = repere(ax); M = np.c_[X, Y, ax]; top = P[-1]; n = niv(lod, 10, 6, 4, 3); u = np.linspace(0, 1, n)
    H = {'dome': lambda u: np.sqrt(np.clip(1 - u ** 2, 0, 1)), 'plat': lambda u: (1 - u ** 3.2) * .9 + .1 * np.sqrt(np.clip(1 - u ** 2, 0, 1)), 'cone': lambda u: (1 - u) ** .8 * .8 + .2 * np.sqrt(np.clip(1 - u ** 2, 0, 1)), 'cloche': lambda u: 1 - u ** 2.6, 'entonnoir': lambda u: .15 + .85 * u ** 1.5 * (1 - .25 * np.clip((u - .9) / .1, 0, 1)), 'oeuf': lambda u: (1 - u ** 2) ** .5}[forme]
    u = np.sin(u * pi / 2) if forme in ('dome', 'oeuf', 'cone') else u; prof = np.c_[u * rc, H(u) * hc]; prof[0, 0] = .001; k0 = [(m_, g.uniform(0, 6), g.uniform(.4, 1)) for m_ in (2, 3, 5)]
    def defo(P_, t_, k): e = sum(c * np.sin(m_ * t_ + f) for m_, f, c in k0); q = np.linspace(0, 1, len(P_))[:, None]; P_[..., :2] *= (1 + onde * e * q)[..., None]; P_[..., 2] += onde * rc * e * q ** 2 * .8; return P_
    m.tour(prof, co, mat[0], top - ax * hc * .12, M, 'polaire', defo, fl=.12, ao=np.interp(u, [0, .8, 1], [1, 1, .85])); c = m.parts[-1]; c[4] = c[4][:, ::-1]; c[1] = -c[1]; c[1] = c[1] * np.where((c[1] @ ax).mean() < 0, -1, 1); vers(c, chapeau, False)
    # dessous : lamelles
    z1 = H(1.) * hc; nl = niv(lod, 4, 3, 2, 2); v = np.linspace(1, 0, nl); rs = rp * .9 / rc; q = rs + (1 - rs) * v; des = np.c_[q * rc * .995, (H(q) - .13 * (1 - v)) * hc if forme == 'entonnoir' else z1 + hc * gorge * (1 - v) * .8]
    if lod == 0 and lamelles: 
        nb = co * 3; m.tour(des, nb, mat[1], top - ax * hc * .12, M, 'polaire', lambda P_, t_, k: _lam(defo(P_, t_, k), t_, hc, rc), fl=.12, ao=np.interp(v[::1], [0, .3, 1], [.45, .7, .95]))
    else: m.tour(des, co, mat[1], top - ax * hc * .12, M, 'polaire', defo, fl=.12, ao=np.interp(v, [0, .3, 1], [.5, .7, .95]))
    c = m.parts[-1]; U = c[2] - .5; l = np.linalg.norm(U, axis=1, keepdims=True); c[2] = .5 + U / np.maximum(l, 1e-6) * (.5 - l * .96); vers(c, 'lam', False); s_ = np.sign((c[1] @ ax).mean()); 
    if s_ > 0: c[1] = -c[1]; c[4] = c[4][:, ::-1]
    if anneau and lod < 2: z = .62; q = P[0] + (P[-1] - P[0]) * z; q[:2] += (np.cos(a) * pench * h * (z ** 1.6 - z), np.sin(a) * pench * h * (z ** 1.6 - z)); m.tour(np.array([(rp * .85, h * .05), (rp * 1.25, h * .02), (rp * 1.9, -h * .06), (rp * 2.0, -h * .09)]), co, mat[1], q, M, 'polaire', lambda P_, t_, k: P_ * (1 + .05 * np.sin(9 * t_)[None, :, None] * np.linspace(0, 1, 4)[:, None, None]), fl=.1); c = m.parts[-1]; vers(c, 'chap', False); dessus(c)
    if taches and lod < 2:
        for i in range(taches):
            r_ = np.sqrt((i + .6) / taches) * .93; f = i * 2.39996 + g.uniform(-.3, .3); z = H(r_) * hc; e = 1e-2; no = unit(np.array([-(H(min(r_ + e, 1)) - H(r_ - e)) * hc / (2 * e * rc), 0, 1])); no = np.array([no[0] * np.cos(f), no[0] * np.sin(f), no[2]]); s = rc * taille_tache * g.uniform(.6, 1.3) * (1.1 - .45 * r_); e_ = sum(c * np.sin(m_ * f + ff) for m_, ff, c in k0); q = M @ np.array([r_ * rc * np.cos(f) * (1 + onde * e_ * r_), r_ * rc * np.sin(f) * (1 + onde * e_ * r_), z + onde * rc * e_ * r_ ** 2 * .8]) + top - ax * hc * .12; nn = M @ no; A, B = repere(nn)
            m.tour(np.array([(.001, s * .42), (s * .55, s * .36), (s * .95, s * .08), (s, -s * .12)]), niv(lod, 7, 5), mat[2], q, np.c_[A, B, nn], 'polaire', lambda P_, t_, k: P_ * [1, 1, 1] * (1 + .16 * np.sin(3 * t_ + i) + .08 * np.sin(5 * t_ + 2 * i))[None, :, None], fl=.12); c = m.parts[-1]; c[4] = c[4][:, ::-1]; c[1] = c[1] * (1 if (c[1] @ nn).mean() > 0 else -1); vers(c, 'chap', False)
    return top, ax


def dessus(c, v=Z3):
    """tourne les faces d'une pièce vers v"""
    if (c[1] @ v).mean() < 0: c[1] = -c[1]; c[4] = c[4][:, ::-1]


def _lam(P, t, hc, rc):
    z = np.zeros(P.shape[1]); z[1::2] = 1; k = np.linspace(0, 1, len(P)); P[..., 2] -= z[None] * (hc * .16 * np.sin(pi * np.clip(k * .85 + .1, 0, 1)))[:, None]; return P


# ---- roches
_ICO = {}
def ico(n):
    if n not in _ICO:
        f = (1 + 5 ** .5) / 2; V = unit(np.array([(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)], float)); F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
        for _ in range(n):
            E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, i = np.unique(E, axis=0, return_inverse=True); i = i.reshape(-1); mi = unit(V[u].mean(1)); o = len(V); k = len(F); a, b, c = i[:k] + o, i[k:2 * k] + o, i[2 * k:] + o; V = np.r_[V, mi]; F = np.concatenate([np.c_[F[:, 0], a, c], np.c_[F[:, 1], b, a], np.c_[F[:, 2], c, b], np.c_[a, b, c]])
        _ICO[n] = V, F
    return _ICO[n]


def bruit3(P, gr, f=1., oct_=4, pente=.5):
    g = np.random.default_rng(gr); s = np.zeros(len(P)); a = 1.; t = 0
    for _ in range(oct_):
        for _ in range(6): k = unit(g.normal(size=3)) * f * g.uniform(.7, 1.4); s += a * np.sin(P @ k + g.uniform(0, 6) + 1.3 * np.sin(P @ np.roll(k, 1) * .7 + g.uniform(0, 6)))
        t += a * 2.4; f *= 2.05; a *= pente
    return s / t


def rocher(m, gr, r=(60, 50, 45), c=(0, 0, 0), lod=0, coupes=14, bosse=.10, mat='roche', enfonce=.62, dur=.9, tuile=70, sub=4, strates=0., detail=.02):
    """bloc : ellipsoïde bruité dont on taille des facettes, base enfoncée dans le sol"""
    g = np.random.default_rng(gr); V, F = ico([sub, max(sub - 1, 1), max(sub - 2, 1 if sub > 3 else 0), max(sub - 3, 1 if sub > 3 else 0)][lod]); r = np.array(r, float); q = V * (1 + bosse * 2 * bruit3(V, gr, 1.6, 2))[:, None]
    for i in range(coupes): n = unit(g.normal(size=3) * [1, 1, .8]); d = g.uniform(.62, .92); s = q @ n - d; q = q - n * (np.where(s > 0, s, 0) * dur)[:, None]
    q = q + unit(q) * (detail * bruit3(q, gr + 1, 7, 3))[:, None]; q = q * r
    if strates: z = q[:, 2] / strates; q[:, :2] *= (1 + .06 * np.sin(np.floor(z) * 12.9) + .03 * np.sin(z * 2 * pi))[:, None]
    q[:, 2] -= q[:, 2].min() + enfonce * r[2]; q[:, 2] = np.where(q[:, 2] < 0, q[:, 2] * .3, q[:, 2]); A = q[F]; f = unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])); N = np.zeros_like(q); [np.add.at(N, F[:, j], f) for j in range(3)]; N = unit(N); lap = np.zeros_like(q); nb = np.zeros(len(q))
    for j in range(3): np.add.at(lap, F[:, j], q[F[:, (j + 1) % 3]] + q[F[:, (j + 2) % 3]]); np.add.at(nb, F[:, j], 2)
    cav = ((lap / nb[:, None] - q) * N).sum(1) / r.mean() * 2. ** ([sub, sub - 1, sub - 2, sub - 3][lod]) ; ao = np.clip(.88 - cav * 3.2, .45, 1) * np.interp(q[:, 2], [0, r[2] * .35], [.55, 1]) * np.clip(.85 + .2 * N[:, 2], .6, 1)
    ax = np.abs(f).argmax(1); T = np.repeat(ax, 3); W = q[F].reshape(-1, 3); U = np.where((T == 0)[:, None], W[:, [1, 2]], np.where((T == 1)[:, None], W[:, [0, 2]], W[:, [0, 1]])) / tuile; cle = F.ravel() * 3 + T; u, i0, inv = np.unique(cle, return_index=True, return_inverse=True); k = F.ravel()[i0]; return m.ajoute(q[k] + c, inv.reshape(-1, 3), U[i0], mat, N[k], ao=ao[k])
def boite_ucx(m, P, n=26):
    """enveloppe convexe simple"""
    m.ucx.append(np.asarray(P)[np.unique(np.r_[[int((P @ d).argmax()) for d in ico(1)[0]]])])
