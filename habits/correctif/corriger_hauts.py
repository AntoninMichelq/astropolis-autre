#!/usr/bin/env python3
"""corriger_hauts.py : corrige les hauts Astropolis traversés par le pantalon sous une veste, directement dans les FBX.

Usage :  python corriger_hauts.py  DOSSIER_FBX  [hauts_correctif.bin]

- Python 3.7 ou plus, sans rien installer (marche aussi avec le Python d'Unreal ou de Blender).
- À lancer AVANT l'import dans Unreal, sur le dossier qui contient les SK_*.fbx (sous-dossiers compris).
- Ne change que les morph targets sous_veste et rentre_sous_veste. Maille, poids, matières et noms restent identiques.
- Peut être relancé sans risque : un fichier déjà corrigé, ou inattendu, n'est pas touché.
"""
import sys,os,struct,zlib,array,hashlib,json
MAGIE=b'Kaydara FBX Binary  \x00\x1a\x00'
class Erreur(Exception):pass
# ------------------------------------------------------------ lecture et écriture du FBX binaire (version 7400)
def _taille(b,p):
    t=b[p:p+1]
    if t in b'fdlibc':n,c,l=struct.unpack_from('<III',b,p+1);return 13+l
    if t in b'SR':return 5+struct.unpack_from('<I',b,p+1)[0]
    try:return {b'Y':3,b'C':2,b'I':5,b'F':5,b'D':9,b'L':9}[t]
    except KeyError:raise Erreur('propriété inconnue')
def _noeud(b,p):
    fin,n,l,k=struct.unpack_from('<IIIB',b,p)
    if fin==0:return None,p+13
    nom=b[p+13:p+13+k];q=p+13+k;props=[]
    for _ in range(n):t=_taille(b,q);props.append(b[q:q+t]);q+=t
    enf=[];bloc=q<fin
    while q<fin:
        e,q=_noeud(b,q)
        if e is None:break
        enf.append(e)
    return [nom,props,enf,bloc],fin
def lire(b):
    if b[:23]!=MAGIE:raise Erreur('pas un FBX binaire')
    if struct.unpack_from('<I',b,23)[0]>=7500:raise Erreur('version de FBX inattendue')
    p=27;R=[]
    while True:
        e,p=_noeud(b,p)
        if e is None:break
        R.append(e)
    return R,b[p:]
def _ecrit(e,pos,S):
    nom,props,enf,bloc=e;d=b''.join(props);q=pos+13+len(nom)+len(d);T=[]
    for x in enf:q=_ecrit(x,q,T)
    if bloc:T.append(b'\0'*13);q+=13
    S.append(struct.pack('<IIIB',q,len(props),len(d),len(nom))+nom+d);S.extend(T);return q
def ecrire(R,tete,pied):
    S=[tete];p=27
    for e in R:p=_ecrit(e,p,S)
    p+=13;return b''.join(S)+b'\0'*13+_pied(pied,p)
def _pied(pied,pos):
    """identifiant (16) + 4 zéros + alignement + version + 120 zéros + signature"""
    v=len(pied)-140;return pied[:20]+b'\0'*(((pos+20+15)//16*16)-(pos+20) or 16)+pied[v:]
def _tab(t,a):
    if sys.byteorder=='big':a.byteswap()
    d=a.tobytes();z=zlib.compress(d,1);return t+struct.pack('<III',len(a),1,len(z))+z
def nom_objet(e):return e[1][1][5:].split(b'\0\x01')[0].decode('utf8') if len(e[1])>1 and e[1][1][:1]==b'S' else ''
def enfant(e,n):
    for x in e[2]:
        if x[0]==n:return x
def corriger(b,cor):
    """cor : {clé: (indices, déplacements x y z)} -> nouveaux octets"""
    R,pied=lire(b);ob=[e for e in R if e[0]==b'Objects'][0];fait=set()
    for e in ob[2]:
        n=nom_objet(e)
        if n not in cor:continue
        I,V=cor[n]
        if e[0]==b'Geometry' and e[1][2][5:]==b'Shape':
            enfant(e,b'Indexes')[1]=[_tab(b'i',array.array('i',I))];enfant(e,b'Vertices')[1]=[_tab(b'd',array.array('d',V))];N=enfant(e,b'Normals')
            if N:N[1]=[_tab(b'd',array.array('d',[0.]*len(V)))]
            fait.add((n,'forme'))
        elif e[0]==b'Deformer' and e[1][2][5:]==b'BlendShapeChannel':
            w=enfant(e,b'FullWeights')
            if w and struct.unpack_from('<I',w[1][0],1)[0]>1:w[1]=[_tab(b'd',array.array('d',[100.]*len(I)))]
            fait.add((n,'canal'))
    if len(fait)!=2*len(cor):raise Erreur('morph target introuvable')
    return ecrire(R,b[:27],pied)
def _entiers(p):
    n,z=struct.unpack_from('<II',p,1);a=array.array('i');a.frombytes(zlib.decompress(p[13:]) if z else p[13:]);return list(_u(a))
def deja_corrige(b,cor):
    try:
        ob=[e for e in lire(b)[0] if e[0]==b'Objects'][0];G={nom_objet(e):e for e in ob[2] if e[0]==b'Geometry' and e[1][2][5:]==b'Shape'}
        for k,(I,V) in cor.items():
            if _entiers(enfant(G[k],b'Indexes')[1][0])!=I:return False
            p=enfant(G[k],b'Vertices')[1][0];z=struct.unpack_from('<I',p,5)[0];a=array.array('d');a.frombytes(zlib.decompress(p[13:]) if z else p[13:])
            if any(abs(x-y)>.01 for x,y in zip(_u(a),V)):return False
        return True
    except (Erreur,KeyError,IndexError,TypeError,struct.error,zlib.error):return False
# ------------------------------------------------------------ correctif compact
def empreinte(b):return hashlib.sha256(b).digest()[:12]
def _u(a):
    if sys.byteorder=='big':a.byteswap()
    return a
def ouvrir(chemin):
    d=open(chemin,'rb').read()
    if d[:8]!=b'ASTROH01':raise Erreur('correctif illisible')
    n=struct.unpack_from('<I',d,8)[0];T=json.loads(zlib.decompress(d[12:12+n]).decode('utf8'));return T,d,12+n
def cles_de(T,d,base,f):
    x=T['fichiers'][f];z=zlib.decompress(d[base+x['p']:base+x['p']+x['l']]);p=0;C={}
    for k in T['cles']:
        n=struct.unpack_from('<I',z,p)[0];p+=4
        # octets rangés par plans : meilleurs à compresser
        def plan(m,t,w):
            nonlocal p
            q=z[p:p+m*w];p+=m*w;o=bytearray(m*w)
            for j in range(w):o[j::w]=q[j*m:(j+1)*m]
            a=array.array(t);a.frombytes(bytes(o));return _u(a)
        g=plan(n,'H',2);I=[];s=-1
        for v in g:s+=v+1;I.append(s)
        V=[0.]*(3*n)
        for c in range(3):V[c::3]=[v*T['pas'] for v in plan(n,'h',2)]
        C[k]=(I,V)
    return C
def corriger_dossier(dossier,correctif,dire=print):
    """rend (corrigés, déjà bons, absents, inattendus)"""
    T,d,base=ouvrir(correctif);R=([],[],[],[])
    # les sous-dossiers sont parcourus ; chaque copie d'un même FBX est corrigée
    ou={}
    for racine,_,noms in os.walk(dossier):
        for f in noms:
            if f in T['fichiers']:ou.setdefault(f,[]).append(os.path.join(racine,f))
    R[2].extend(f for f in sorted(T['fichiers']) if f not in ou)
    for f,c in [(f,c) for f in sorted(ou) for c in sorted(ou[f])]:
        x=T['fichiers'][f]
        with open(c,'rb') as h:b=h.read()
        e=empreinte(b).hex()
        cor=cles_de(T,d,base,f)
        if e!=x['avant']:R[1 if deja_corrige(b,cor) else 3].append(f);continue
        n=corriger(b,cor)
        t=c+'.tmp'
        with open(t,'wb') as h:h.write(n)
        os.replace(t,c);R[0].append(f)
    if not ou:dire('Aucun haut trouvé : vérifie le chemin du dossier '+os.path.abspath(dossier))
    dire('%d corrigés, %d déjà corrigés, %d absents, %d inattendus (non touchés)'%tuple(map(len,R)))
    return R
if __name__=='__main__':
    if len(sys.argv)<2:print(__doc__);sys.exit(1)
    R=corriger_dossier(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'hauts_correctif.bin'));sys.exit(1 if R[3] or not (R[0] or R[1]) else 0)
