"""Textures raccordables : écorces, roches, mousse, terre, etc. python ecorces.py [noms] -> tex/T_<nom>_{C,N,O}.png
C = couleur, N = normale OpenGL, O = occlusion (R), rugosité (G), métal (B)."""
import sys, numpy as np
from bruit import *
S = 1024; T = {}
def t(f): T[f.__name__] = f; return f
def grain(g, f0=60, p=1.0): return fft(S, g, f0, p)


def fissures(g, nb=70, ay=5., larg=.012, tors=26):
    """plaques d'écorce allongées, séparées par des fissures verticales sinueuses"""
    a, b, c = cellules(S, nb, g, 1, ay); f = b - a
    x, y = (fft(S, g + 1, 3, 1.6) - .5) * tors * 2, (fft(S, g + 2, 3, 1.6) - .5) * tors * 2
    x2 = (fft(S, g + 3, 14, 1.4) - .5) * tors * .7; f = tordre(f, x + x2, y); return marche(f, 0, larg * 4), tordre(c.astype(float), x, y)


@t
def ecorce_chene():
    f, _ = fissures(3, 60, 6, .011, 34); f2, _ = fissures(9, 220, 4, .007, 18); s = fft(S, 5, 10, 1.3, 1, .22); h = .62 * f + .18 * f2 + .2 * s
    c = rampe(h, (0, '#2c231d'), (.35, '#5b4a3c'), (.7, '#8d7863'), (1, '#b7a58c')); c = melange(c, c * [.86, .98, .84], marche(fft(S, 6, 3), .55, .9) * .7); return c, h, 26, .9
@t
def ecorce_pin():
    a, b, k = cellules(S, 46, 21, 1, 2.0); w = (fft(S, 22, 4, 1.5) - .5) * 60; f = tordre(marche(b - a, 0, .035), w, w[::-1]); et = tordre((k * 7919 % 97) / 97., w, w[::-1])
    l = fft(S, 25, 7, 1.5, .5, 1); h = .7 * f + .12 * et * f + .18 * np.round(l * 6) / 6 * f
    c = rampe(h, (0, '#2a1a15'), (.3, '#5c3626'), (.65, '#96583a'), (1, '#c98d62')); c = melange(c, [.62, .53, .47], marche(et * f, .55, 1) * .55); return c, h, 26, .88
@t
def ecorce_sapin():
    a, b, k = cellules(S, 260, 31, 1, 1.2); w = (fft(S, 32, 6, 1.5) - .5) * 34; f = tordre(marche(b - a, 0, .017), w, w.T); e = tordre((k * 7919 % 97) / 97., w, w.T); h = .55 * f + .25 * e * f + .2 * grain(33, 24)
    c = rampe(h, (0, '#2d2622'), (.4, '#5e5049'), (.8, '#8f7f74'), (1, '#b0a398')); return c, h, 18, .9
@t
def ecorce_bouleau():
    n = fft(S, 41, 3, 1.6, .5, 1); h = np.full((S, S), .6) + .08 * n; c = rampe(n, (0, '#d6cfc6'), (.5, '#ece7df'), (1, '#f8f5ef')); g = np.random.default_rng(42)
    fin = fft(S, 43, 9, 1.4, .12, 1); c = melange(c, [.72, .62, .54], marche(fin, .78, .95) * .5); h = h + .1 * marche(fin, .7, .95)
    y, x = np.mgrid[:S, :S]; m = np.zeros((S, S))
    for _ in range(120):  # lenticelles
        cx, cy, L, e = g.random() * S, g.random() * S, g.uniform(14, 70), g.uniform(1.6, 4.2); dx = (x - cx + S / 2) % S - S / 2; dy = (y - cy + S / 2) % S - S / 2 + dx * g.uniform(-.05, .05); m = np.maximum(m, 1 - marche((dx / L) ** 2 + (dy / e) ** 2, .5, 1.3))
    tr = np.zeros((S, S))
    for _ in range(9):  # plaies noires en losange
        cx, cy, L, e = g.random() * S, g.random() * S, g.uniform(50, 130), g.uniform(16, 44); dx = (x - cx + S / 2) % S - S / 2; dy = (y - cy + S / 2) % S - S / 2; tr = np.maximum(tr, 1 - marche(np.abs(dx) / L + np.abs(dy) / e + (n - .5) * .5, .75, 1.05))
    c = melange(c, [.25, .21, .20], np.clip(m * .85 + tr * .95, 0, 1)); r = grain(44, 30); c *= .95 + .05 * r[..., None]; return c, h - .18 * m - .35 * tr * (.5 + .5 * r), 16, .62
@t
def ecorce_hetre():
    n = fft(S, 51, 3, 1.7, .6, 1); f = fft(S, 52, 12, 1.3, .15, 1); h = .5 + .25 * n + .12 * f; c = rampe(n * .75 + f * .25, (0, '#77736c'), (.5, '#9d9a90'), (1, '#bdbab0')); c = melange(c, [.52, .60, .46], marche(fft(S, 53, 4), .62, .95) * .45); return c, h, 9, .7
@t
def ecorce_cerisier():
    n = fft(S, 61, 3, 1.6, .4, 1); b = fft(S, 62, 10, 1.6, .1, 1); h = .45 + .2 * n + .1 * b; c = rampe(n * .6 + b * .4, (0, '#4a2a26'), (.5, '#74443a'), (1, '#a06a58')); g = np.random.default_rng(63); y, x = np.mgrid[:S, :S]; m = np.zeros((S, S))
    for _ in range(90): cx, cy, L, e = g.random() * S, g.random() * S, g.uniform(20, 90), g.uniform(2.5, 6); dx = (x - cx + S / 2) % S - S / 2; dy = (y - cy + S / 2) % S - S / 2; m = np.maximum(m, 1 - marche((dx / L) ** 2 + (dy / e) ** 2, .4, 1.2))
    c = melange(c, [.74, .56, .45], m * .8); return c, h + .25 * m, 14, .5
@t
def ecorce_platane():
    w = (fft(S, 71, 4, 1.6) - .5) * 120; c = np.full((S, S, 3), [.80, .78, .66]); h = np.full((S, S), .2)
    for i, (k, s) in enumerate((('#b9b394', .42), ('#98916f', .58), ('#7d705a', .74), ('#5c5447', .87))):
        n = tordre(fft(S, 72 + i, 5, 2.2, 1, .7), w, w.T); m = marche(n, s, s + .012); c = melange(c, [int(k[j:j + 2], 16) / 255 for j in (1, 3, 5)], m); h = h + m * .2
    return c * (.93 + .07 * grain(79)[..., None]), h, 16, .72
@t
def ecorce_olivier():
    w = (fft(S, 81, 3, 1.6) - .5) * 150; r = tordre(fft(S, 82, 7, 1.7, 1, .18), w, w * 0); r = 1 - np.abs(r * 2 - 1); f, _ = fissures(83, 110, 5, .01, 50); h = .6 * r + .4 * f
    return rampe(h, (0, '#39332c'), (.45, '#77705f'), (.8, '#a39c89'), (1, '#c4bea9')), h, 28, .9
@t
def ecorce_sequoia():
    w = (fft(S, 91, 2, 1.7) - .5) * 90; r = tordre(fft(S, 92, 9, 1.4, 1, .07), w, w * 0); f = 1 - np.abs(r * 2 - 1) ** .7; h = .75 * f + .25 * fft(S, 93, 40, 1.1, 1, .1); return rampe(h, (0, '#3b1c13'), (.4, '#7c4029'), (.75, '#a9623f'), (1, '#cf9068')), h, 30, .92
@t
def ecorce_eucalyptus():
    w = (fft(S, 101, 3, 1.6) - .5) * 110; c = np.full((S, S, 3), [.86, .82, .75]); h = np.full((S, S), .3)
    for i, (k, s) in enumerate((('#c6c5b0', .45), ('#c9a78c', .64), ('#a3a69f', .78), ('#96705a', .9))): m = marche(tordre(fft(S, 102 + i, 4, 2, 1, .22), w, w * 0), s, s + .02); c = melange(c, [int(k[j:j + 2], 16) / 255 for j in (1, 3, 5)], m * .85); h = h + m * .13
    return c, h, 10, .6
@t
def ecorce_palmier():
    y = np.linspace(0, 1, S, False)[:, None] * 7 + (fft(S, 111, 3, 1.8, .5, 1) - .5) * .5; f = y % 1; b = marche(f, 0, .12) * (1 - marche(f, .82, 1) * .4); r = fft(S, 112, 26, 1.1, 1, .12); h = .6 * b * (.7 + .3 * f) + .4 * r
    return rampe(h, (0, '#3a3029'), (.4, '#7a6753'), (.75, '#a8937a'), (1, '#cbb99e')), h, 22, .92
@t
def bambou():
    r = fft(S, 121, 30, 1.2, 1, .03); y = np.linspace(0, 1, S, False)[:, None] * np.ones((1, S)); f = (y * 3) % 1; an = np.exp(-((f - .5) / .012) ** 2) - .8 * np.exp(-((f - .528) / .008) ** 2); bl = np.exp(-(np.clip(f - .53, 0, 1) / .05) ** 2) * (f > .53)
    c = rampe(r * .7 + .3 * fft(S, 122, 3), (0, '#c7c9b0'), (.5, '#dfe0c8'), (1, '#f4f3e0')); c = melange(c, [1, .98, .92], bl * .5); c = melange(c, [.62, .56, .42], np.clip(np.exp(-((f - .528) / .012) ** 2), 0, 1) * .8); return c, .5 + .3 * an + .06 * r, 20, .42
@t
def bois_mort():
    w = (fft(S, 131, 2, 1.7) - .5) * 80; r = tordre(fft(S, 132, 12, 1.4, 1, .06), w, w * 0); f = marche(tordre(fft(S, 133, 9, 1.8, 1, .04), w, w * 0), .08, .22); h = .55 * f + .45 * r; return rampe(h, (0, '#352d27'), (.4, '#786c5f'), (.75, '#a39785'), (1, '#c6bca9')), h, 22, .93
@t
def coupe_bois():
    """dessus de souche : cernes, à poser en disque (centre au milieu)"""
    y, x = (np.mgrid[:S, :S] - S / 2) / (S / 2); a = np.arctan2(y, x); r = np.hypot(x, y) * (1 + .05 * np.sin(a * 2 + 1) + .025 * np.sin(a * 5)) + (fft(S, 141, 4, 2) - .5) * .05
    k = r * 17 + .5 * np.sin(r * 9); c = (k % 1); c = marche(c, 0, .75) - marche(c, .8, 1); g = np.random.default_rng(142); fe = np.zeros((S, S))
    for _ in range(11): a0 = g.uniform(-np.pi, np.pi); d = np.abs((a - a0 + (fft(S, 143, 5) - .5) * .1 + np.pi) % (2 * np.pi) - np.pi) * r; L = g.uniform(.4, 1); fe = np.maximum(fe, (1 - marche(d, .002, .013)) * (r < L) * marche(r, .03, .2))
    h = .7 - .2 * c - .6 * fe + .1 * grain(144, 30); co = rampe(c, (0, '#dcb98a'), (.6, '#c79c6b'), (1, '#99683f')); co = melange(co, co * [.72, .62, .55], marche(r, .72, .95)); co = melange(co, [.20, .13, .09], fe * .9); return co, h, 12, .85
@t
def roche():
    a, b, _ = cellules(S, 26, 151); w = (fft(S, 152, 4, 1.7) - .5) * 130; f = tordre(marche(b - a, 0, .02), w, w.T); n = fft(S, 153, 3, 2.1); m = fft(S, 154, 16, 1.4); st = fft(S, 155, 5, 1.8, .25, 1); h = .5 * n + .18 * f + .16 * m + .16 * st
    c = rampe(egal(n * .5 + m * .28 + st * .22), (0, '#62656c'), (.4, '#8b8d92'), (.75, '#aeaeae'), (1, '#cfccc6')); c = melange(c, c * .55, (1 - f) * .5); c = melange(c, [.70, .66, .56], marche(fft(S, 156, 5), .72, .95) * .4); li = marche(tordre(fft(S, 157, 11, 2.2), w * .2, w.T * .2), .86, .885); c = melange(c, [.80, .82, .70], li * .65); return c, h, 34, .86
@t
def roche_strates():
    w = (fft(S, 161, 2, 1.8) - .5) * 100; y = tordre(np.linspace(0, 1, S, False)[:, None] * np.ones((1, S)), w * 0, w); s = np.interp(y.ravel() % 1, np.linspace(0, 1, 65), np.r_[(q := np.random.default_rng(162).random(64)), q[0]]).reshape(S, S); m = fft(S, 163, 14, 1.4, .5, 1); h = .7 * s + .3 * m
    return rampe(egal(h), (0, '#6d5a4b'), (.35, '#9a7f66'), (.7, '#bfa283'), (1, '#dfc9a8')), h, 34, .9
@t
def galet():
    n = fft(S, 171, 4, 1.8); m = grain(172, 90, .8); c = rampe(n, (0, '#85888d'), (.5, '#a3a5a7'), (1, '#c1c0bc')); c = melange(c, [.88, .87, .84], marche(1 - np.abs(tordre(fft(S, 173, 3, 2.4), (n - .5) * 60, n * 0) * 2 - 1), .965, .99) * .8); return c * (.92 + .08 * m[..., None]), .7 * n + .3 * m, 7, .55
@t
def mousse():
    """alpha = brins : sert aux coussinets posés sur les roches et les troncs"""
    a, _, k = cellules(S, 1500, 181); a = norme(a); d = 1 - marche(a, .1, .85); n = fft(S, 182, 5, 1.8); b = fft(S, 183, 70, .9); h = .5 * d + .3 * n + .2 * b; e = (k * 7919 % 97) / 97.
    c = rampe(np.clip(.55 * d + .25 * b + .25 * n + .12 * e - .08, 0, 1), (0, '#6f7a52'), (.45, '#b3bd86'), (.8, '#e2e6b4'), (1, '#fbfbd8')); al = np.clip(.35 + .75 * (egal(.6 * d + .4 * b)), 0, 1); return np.dstack([c, al]), h, 14, .95
@t
def neige():
    n = fft(S, 191, 4, 2); b = grain(192, 80, .8); return np.dstack([rampe(n, (0, '#dfe8f4'), (1, '#ffffff')), np.clip(.4 + .6 * fft(S, 193, 24, 1.4), 0, 1)]), .8 * n + .2 * b, 7, .55
@t
def terre():
    a, b, _ = cellules(S, 420, 201); n = fft(S, 202, 5, 1.6); m = grain(203, 30, 1.1); h = .4 * n + .3 * m + .3 * marche(b - a, 0, .03); return rampe(egal(h), (0, '#35271e'), (.5, '#5d4636'), (1, '#8b6d54')), h, 20, .95

def quart(k):
    y, x = (np.mgrid[:512, :512] - 255.5) / 256; return np.hypot(x, y), np.arctan2(y, x)
def bande(n, g, f=6, p=1.5): return fft(n, g, f, p)
@t
def champignon():
    """quatre cases : chapeau lisse, chapeau écailleux, lamelles, pied fibreux (teinte neutre)"""
    n = 512; r, a = quart(0); C = np.zeros((S, S, 3)); H = np.zeros((S, S)); u = (a / (2 * np.pi) % 1) * n; pol = lambda b, q: nd.map_coordinates(b, [np.clip(r, 0, 1) * n * q, u], order=1, mode='grid-wrap')
    st = pol(fft(n, 211, 24, 1.2, 1, .05), .5); b = fft(n, 212, 4, 1.8); L = .97 - .16 * r ** 2 - .10 * (1 - st) * r + .05 * (b - .5); C[:512, :512] = np.stack([L, L * (1 - .05 * r ** 2), L * (1 - .10 * r ** 2)], -1); H[:512, :512] = .3 * st * r + .2 * b
    d1, d2, k = cellules(n, 170, 213); e = pol(marche(d2 - d1, 0, .05), .9); L = .96 - .34 * (1 - e) * marche(r, .12, .5) - .10 * r + .05 * (b - .5); C[:512, 512:] = np.stack([L, L * .97, L * .92], -1); H[:512, 512:] = .7 * e
    g_ = .5 + .5 * np.cos(a * 96); g2 = .5 + .5 * np.cos(a * 192); g_ = np.where(r > .55, np.maximum(g_, g2 * .8), g_); L = .50 + .48 * g_ ** .7; L = L * (.72 + .28 * marche(r, .15, .7)); C[512:, :512] = np.stack([L, L * .97, L * .92], -1); H[512:, :512] = g_
    f = fft(n, 214, 14, 1.3, 1, .07); y = np.linspace(0, 1, n)[:, None]; L = .90 + .10 * f; C[512:, 512:] = np.stack([L, L * .98, L * .94], -1); H[512:, 512:] = f; return C, H, 5, .55


def faire(nom):
    c, h, force, rug = T[nom](); h = norme(h); o = creux(h); rgb = c[..., :3] * (.72 + .28 * o[..., None])
    n = normale(h, force); r = np.clip(rug + (.5 - h) * .12, 0, 1)
    img(np.dstack([rgb, c[..., 3]]) if c.shape[2] == 4 else rgb).save(f'../tex/T_{nom}_C.png'); img(n * .5 + .5).save(f'../tex/T_{nom}_N.png'); img(np.dstack([o, r, o * 0])).save(f'../tex/T_{nom}_O.png'); return nom


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    L = sys.argv[1:] or list(T)
    with ProcessPoolExecutor(4) as e: print(*e.map(faire, L))
    im = Image.new('RGB', (7 * 260, -(-len(L) // 7) * 260))
    for i, n in enumerate(L): im.paste(Image.open(f'../tex/T_{n}_C.png').convert('RGB').resize((256, 256), 1), (i % 7 * 260, i // 7 * 260))
    im.save('/tmp/ecorces.png')
