"""Conifères, palmiers, bambous, cyprès."""
from kitv import *


class Conifere:
    """tronc droit, verticilles de branches garnies de grandes cartes de rameau"""
    def __init__(s, graine, h=1200, rt=20, z0=.08, rx=260, pas=42, nv=6, chute=-.18, releve=.35, profil=.85, carte=95, ecorce='ecorce_sapin', courbe=.012, pied=.6, dens=1., tuile=60, irr=.12, pointe=.0, croise=True, dens_ao=.45, etage=0, bas=1.):
        g = s.g = np.random.default_rng(graine); s.__dict__.update({k: v for k, v in locals().items() if k not in ('s', 'g')}); f = g.uniform(0, 6); z = np.linspace(0, h * .985, 26); s.T = np.c_[np.sin(z / h * 4 + f) * courbe * h * z / h, np.cos(z / h * 5 + f) * courbe * h * z / h, z]; s.T -= s.T[0]; s.rT = rt * (1 - z / h) ** .85 + .8
        s.B = []; zz = h * z0
        while zz < h * .97:
            q = (zz / h - z0) / (1 - z0); n = max(3, int(round(nv * (1 - .35 * q)))); a0 = g.uniform(0, 6)
            for i in range(n):
                L = rx * ((1 - q) ** profil * (1 - pointe) + pointe * np.sqrt(max(0, 1 - q))) * min(1, bas + q * 5) * g.uniform(1 - irr * 1.6, 1 + irr) + 14; a = a0 + (i + g.uniform(-.25, .25)) * 2 * pi / n; z1 = zz + g.uniform(-.4, .4) * pas; e = chute * (1 - q) + releve * q * 1.3 + g.uniform(-.08, .08)
                if g.random() > dens: continue
                u = np.array([np.cos(a), np.sin(a), 0]); t = np.linspace(0, 1, 7); P = np.stack([np.interp(z1, z, s.T[:, k]) for k in range(3)]) + u * (L * t)[:, None] + Z3 * (L * (e * t + (releve - e * .3) * t ** 2.4 * .6))[:, None]; P[:, :2] += np.c_[-u[1], u[0]] * (np.sin(t * 2) * L * g.uniform(-.1, .1))[:, None]; s.B.append((P, L, q, g.random()))
            zz += pas * (1 - .45 * q) * g.uniform(.85, 1.15) + (etage if g.random() < .5 else 0)
        c = np.concatenate([P[2:] for P, *_ in s.B]); s.nuage = (c, np.full(len(c), carte ** 2 * .35))

    def mailler(s, lod=0):
        m = Plante(1); g = np.random.default_rng(5); k = [slice(None), slice(None, None, 2), slice(None, None, 4), slice(None, None, 8)][lod]; T = np.r_[s.T[k], s.T[-1:]]; r = np.r_[s.rT[k], s.rT[-1:]]; ao = densite_ao(*s.nuage, T, 60, .2, 5) * .7 + .3; m.tube(T, r, [14, 8, 5, 4][lod], 'ecorce', s.tuile, 0, (T[:, 2] / s.h) ** 2 * .5, s.pied, .03 if lod < 2 else 0, ao=ao, graine=3)
        pas = [1, 1, 2, 3][lod]; K = [[], [], [], [], [], [], []]; c = s.carte
        for i, (P, L, q, ph) in enumerate(s.B):
            if i % pas and q < .93: continue
            if lod < 2 and L > 60: m.tube(P[::[1, 3][lod]], np.linspace(.9 + L * .008, .5, len(P[::[1, 3][lod]])), [5, 3][lod], 'ecorce', s.tuile, ph, (.15, .5), ao=.55)
            t0 = max(.0, min(.45, 40 / L)) if L > 90 else 0; tc = c * [1, 1.25, 2.05, 3.1][lod] * min(1, .45 + L / s.rx * .75); n = max(1, int(np.ceil(L * (1 - t0) / (tc * [.36, .55, .75, 1.1][lod])))); d = unit(np.gradient(P, axis=0))
            for j in range(n):
                t = t0 + (1 - t0) * (j + .35) / n; x = t * 6; i0 = min(int(x), 5); p = P[i0] + (P[i0 + 1] - P[i0]) * (x - i0); dd = d[i0]; cote = np.cross(dd, Z3); r = 1 - .5 * t
                for m_ in ((0,) if j == n - 1 and lod else (-1, 1, 0) if lod == 0 else (-1, 1)) if lod < 3 else (0, 2):
                    a = m_ * g.uniform(.55, .95); dc = unit(dd * np.cos(a) + cote * np.sin(a) + Z3 * g.uniform(-.12, .10)); dc = dd if m_ == 2 else dc; hh = cote * g.choice([-1, 1]) + Z3 * .5 if m_ == 2 else Z3 + cote * m_ * .25 + g.normal(0, .22 if lod < 2 else .5, 3) + (cote * g.choice([-1, 1]) * 1.4 if s.croise and m_ == 0 and lod == 0 else 0); K[0].append(p - dc * tc * .1); K[1].append(dc); K[2].append(hh); K[3].append(tc * r * g.uniform(.85, 1.12) + 8); K[4].append(g.integers(0, 3) if lod < 2 else 3); K[5].append(ph); K[6].append(.2 + .55 * t)
        p, d, h, t, case, ph, fl = map(np.array, K)
        # flèche au sommet
        top = s.T[-1]; n = 4 if lod < 2 else 2; a = np.arange(n) * pi / n; p = np.r_[p, np.repeat(top[None] - [0, 0, s.carte * .55], n, 0)]; d = np.r_[d, np.repeat(Z3[None], n, 0)]; h = np.r_[h, np.c_[np.cos(a), np.sin(a), a * 0]]; t = np.r_[t, np.full(n, s.carte * .75)]; case = np.r_[case, np.zeros(n, int)]; ph = np.r_[ph, np.zeros(n)]; fl = np.r_[fl, np.full(n, .5)]
        mi = p + d * t[:, None] * .5; ao = densite_ao(*s.nuage, mi, s.carte * .6, s.dens_ao); lo, hi = np.quantile(ao, [.04, .96]); ao = .42 + .58 * np.clip((ao - lo) / (hi - lo), 0, 1); dehors = np.hypot(mi[:, 0], mi[:, 1]) / s.rx; ao *= .8 + .2 * np.clip(dehors * 2.2, 0, 1)
        m.cartes(p, d, h, t, case, 'zone_1', np.c_[p[:, 0] * 0, p[:, 1] * 0, p[:, 2] - s.rx * .45], .55, ao, ph, fl, plie=.16, seg=[2, 1, 1, 1][lod]); return m.fini()


CASES = [(.004, .504, .496, .996), (.504, .504, .996, .996), (.004, .004, .496, .496), (.504, .004, .996, .496)]
class Palmier:
    def __init__(s, graine, h=750, rt=15, nf=26, L=270, larg=.62, courbe=.10, tombe=1.35, ecorce='ecorce_palmier', renfle=.25, tuile=46, seches=5, noix=0, eventail=False):
        s.g = np.random.default_rng(graine); s.__dict__.update({k: v for k, v in locals().items() if k not in ('s',)})
    def mailler(s, lod=0):
        m = Plante(1); g = np.random.default_rng(s.graine); f = g.uniform(0, 6); n = [22, 12, 7, 4][lod]; z = np.linspace(0, 1, n); T = np.c_[np.cos(f) * s.courbe * s.h * z ** 1.7, np.sin(f) * s.courbe * s.h * z ** 1.7, z * s.h]; m.tube(T, s.rt * (1 + s.renfle * np.exp(-z * 9) + .18 * np.exp(-((z - 1) / .05) ** 2)) * (1 - .25 * z), [16, 9, 6, 4][lod], 'ecorce', s.tuile, 0, z ** 2 * .4, graine=2, ao=np.interp(z, [0, .06, .85, 1], [.7, 1, 1, .5])); top = T[-1]; t = np.linspace(-.2, pi / 2, [6, 4, 3, 2][lod]); m.tour(np.c_[np.cos(t) * s.rt * .92 + .01, np.sin(t) * s.rt * 1.9], [14, 9, 6, 4][lod], 'ecorce', top, uv='cyl', tuile=s.tuile, fl=.4, ao=.7)
        for i in range([5, 4, 2, 0][lod]): a = i * 2.4; u = np.array([np.cos(a), np.sin(a), 0]); e = np.radians(84 - 3 * i); m.lame(top + Z3 * s.rt * .4, u * np.cos(e) + Z3 * np.sin(e), Z3 * np.cos(e) - u * np.sin(e), s.L * (.42 + .07 * i), s.L * s.larg * (.34 + .07 * i), 'zone_1', CASES[2 if s.eventail else i % 2], [5, 3, 2][min(lod, 2)], s.tombe * .4, -.42, None, .1 * i, (.35, .9), (.5, .8, 1.), haut_n=.45)
        nf = [s.nf, s.nf, int(s.nf * .65), int(s.nf * .42)][lod]; se = [8, 5, 3, 2][lod]
        for i in range(nf + (s.seches if lod < 2 else 0)):
            sec = i >= nf; q = (i + .5) / nf if not sec else 1.; a = i * 2.39996 + g.uniform(-.2, .2); e = np.radians(82 - 88 * q ** .85) if not sec else np.radians(-52); u = np.array([np.cos(a), np.sin(a), 0]); d = u * np.cos(e) + Z3 * np.sin(e); L = s.L * (.72 + .28 * np.sin(pi * min(q + .15, 1))) * g.uniform(.9, 1.08) * (.75 if sec else 1); h = Z3 * np.cos(e) - u * np.sin(e)
            m.lame(top + d * s.rt * .3, d, h, L, L * s.larg * (1.35 if lod == 3 else 1), 'zone_3' if sec else 'zone_1', CASES[3 if sec else 2 if s.eventail else i % 2], se, s.tombe * (.55 + .55 * q) * (.4 if sec else 1), -.42, None, g.random(), (.35, 1), (.5, .8, 1.) if q < .55 else (.4, .62, .85), g.uniform(-.35, .35), haut_n=.45)
        for i in range(s.noix if lod < 3 else 0): a = i * 2.4; p = top + [np.cos(a) * s.rt * 1.35, np.sin(a) * s.rt * 1.35, -s.rt * (.5 + .5 * (i % 3))]; t = np.linspace(-pi / 2, pi / 2, [7, 5, 4][lod]); m.tour(np.c_[np.cos(t) * 9.5 + .01, np.sin(t) * 11.5], [10, 7, 5][lod], 'zone_2', p, uv='cyl', tuile=40, fl=.3, ao=.8)
        return m.fini()
