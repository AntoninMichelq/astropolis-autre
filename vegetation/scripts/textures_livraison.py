"""Prépare les textures livrées : couleur en PNG quand il y a un masque, sinon JPG ; relief et ORM en JPG (relief des feuilles en 1024)."""
import glob, os, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
D = '/home/user/w/liv/textures'
def un(f):
    n, k = os.path.basename(f)[2:-4].rsplit('_', 1); s = f'{D}/T_vegetation_{n}_{k}'; i = Image.open(f); feu = n.startswith('feuilles_') or n in ('plantes', 'petales')
    if k == 'C' and i.mode == 'RGBA': i.save(s + '.png', compress_level=9); return
    if k == 'N' and feu: i = i.resize((1024, 1024), Image.LANCZOS)
    i.convert('RGB').save(s + '.jpg', quality=93, subsampling=0)
if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    with ProcessPoolExecutor(2) as e: list(e.map(un, sorted(glob.glob('../tex/T_*.png'))))
