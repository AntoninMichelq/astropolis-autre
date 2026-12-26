"""Lit chaque FBX brut, sans l'importer, et note tout ce qui sert à Unreal.

Usage : python3 -I audit.py <dossier des fbx> <fichier audit_*.json à écrire> [filtre]
Les animations (A_*.fbx) sont lues par audit_animations.py.
Demande le module Python bpy (4.2), pour son lecteur de FBX.
"""
import sys,os,json,collections,warnings,numpy as np
import bpy,addon_utils
sys.path.insert(0,addon_utils.paths()[0]);from io_scene_fbx import parse_fbx
def lis(f):return parse_fbx.parse(f)[0]
def ch(e,n):return [x for x in e.elems if x and x.id==n]
from multiprocessing import Pool
warnings.filterwarnings('ignore')
nom=lambda p:p.split(b'\x00')[0].decode('utf8','replace')
def arr(e,n,d=None):
    x=ch(e,n);return np.asarray(x[0].props[0]) if x else d
def lcl(o):
    r={'T':(0,0,0),'R':(0,0,0),'S':(1,1,1)};autres=[]
    for pr in ch(o,b'Properties70'):
        for q in pr.elems:
            k=q.props[0]
            if k==b'Lcl Translation':r['T']=q.props[4:7]
            elif k==b'Lcl Rotation':r['R']=q.props[4:7]
            elif k==b'Lcl Scaling':r['S']=q.props[4:7]
            elif k in(b'PreRotation',b'PostRotation',b'RotationPivot',b'ScalingPivot',b'GeometricTranslation',b'GeometricRotation',b'GeometricScaling') and any(abs(v)>1e-6 and abs(v-1)>1e-6 for v in q.props[4:7]):autres.append(k)
    return r,autres
def lit(f):
    P=[];R={};r=lis(f)
    g={q.props[0]:q.props[4:] for q in ch(ch(r,b'GlobalSettings')[0],b'Properties70')[0].elems}
    if g[b'UnitScaleFactor'][0]!=1:P.append(f'unité {g[b"UnitScaleFactor"][0]}')
    if (g[b'UpAxis'][0],g[b'FrontAxis'][0],g[b'CoordAxis'][0])!=(1,2,0):P.append('axes')
    O={};par={}
    for o in ch(r,b'Objects')[0].elems:O[o.props[0]]=o
    en=collections.defaultdict(list)
    for c in ch(r,b'Connections')[0].elems:
        if c.props[0]==b'OO':en[c.props[2]].append(c.props[1]);par.setdefault(c.props[1],[]).append(c.props[2])
    M={k:(nom(o.props[1]),o.props[2].decode(),*lcl(o)) for k,o in O.items() if o.id==b'Model'}
    for k,(n,t,l,a) in M.items():
        if a:P.append(f'pivot {n} {a}')
        if max(abs(v-1) for v in l['S'])>1e-5:P.append(f'échelle {n} {l["S"]}')
        if not n.isascii():P.append(f'nom non ascii {n}')
    c=collections.Counter(v[0] for v in M.values());P+= [f'nom en double {n}' for n,q in c.items() if q>1]
    pm={k:next((M[p][0] for p in par.get(k,[]) if p in M),'') for k in M}
    R['os']={M[k][0]:(pm[k],[round(float(x),4) for x in (*M[k][2]['T'],*M[k][2]['R'])]) for k in M if M[k][1]=='LimbNode'}
    R['nuls']=[(M[k][0],pm[k],M[k][2]['T']) for k in M if M[k][1]=='Null'];R['mail']=[]
    for k in M:
        if M[k][1]!='Mesh':continue
        go=[O[x] for x in en[k] if O[x].id==b'Geometry'];mt=[nom(O[x].props[1]) for x in en[k] if O[x].id==b'Material'];G=go[0];m={'nom':M[k][0],'mats':mt}
        if len(go)!=1:P.append('géométries')
        V=arr(G,b'Vertices').reshape(-1,3);I=arr(G,b'PolygonVertexIndex').astype('i8');fin=np.nonzero(I<0)[0];I=np.where(I<0,-I-1,I);t=np.diff(np.r_[-1,fin])
        if not np.isfinite(V).all():P.append(f'NaN {m["nom"]}')
        m['som']=len(V);m['tri']=int((t-2).sum());m['ngones']=int((t>4).sum());m['min']=V.min(0).round(3).tolist();m['max']=V.max(0).round(3).tolist()
        if I.max()>=len(V):P.append('indice hors limites')
        d0=np.r_[0,fin[:-1]+1];T=np.c_[I[d0],I[d0+1],I[d0+2]];ar=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1)/2;m['degen']=int((ar<1e-6).sum())
        if not m['nom'].startswith('UCX_'):
            for L,D in((b'LayerElementNormal',b'Normals'),(b'LayerElementUV',b'UV'),(b'LayerElementColor',b'Colors')):
                e=ch(G,L);m[D.decode()]=len(e)
                for x in e:
                    v=arr(x,D)
                    if not np.isfinite(v).all():P.append(f'NaN {D}')
                    if D==b'Normals':
                        q=np.linalg.norm(v.reshape(-1,3),axis=1);
                        if (abs(q-1)>.02).any():P.append(f'normales non unitaires {int((abs(q-1)>.02).sum())}')
                    if D==b'UV':
                        q=v.reshape(-1,2);m['uv_etendue']=float(np.ptp(q,0).max())
                    if D==b'Colors':m['coul']=(float(v.reshape(-1,4)[:,:3].min()),float(v.reshape(-1,4)[:,:3].max()))
            lm=ch(G,b'LayerElementMaterial');u=np.unique(arr(lm[0],b'Materials')) if lm else [];m['mats_utilises']=[mt[i] for i in u if i<len(mt)]
            if lm and max(u)>=len(mt):P.append('matière hors liste')
            # peau
            cl=[];mo=[]
            for x in en[[y for y in en[k] if O[y].id==b'Geometry'][0]]:
                q=O[x]
                if q.id!=b'Deformer':continue
                if q.props[2]==b'Skin':
                    for z in en[x]:
                        if O[z].props[2]==b'Cluster':cl.append((O[z],next(M[y][0] for y in en[z] if y in M)))
                if q.props[2]==b'BlendShape':
                    for z in en[x]:
                        s=O[z];n=nom(s.props[1]);sh=[O[y] for y in en[z] if O[y].id==b'Geometry'][0];dv=arr(sh,b'Vertices').reshape(-1,3);mo.append((n,len(arr(sh,b'Indexes')),float(np.linalg.norm(dv,axis=1).max()) if len(dv) else 0.))
                        if not np.isfinite(dv).all():P.append(f'NaN clé {n}')
            m['cles']=mo
            if cl:
                nb=np.zeros(len(V),int);so=np.zeros(len(V))
                for e,b in cl:
                    ix=arr(e,b'Indexes');w=arr(e,b'Weights')
                    if ix is None or not len(ix):continue
                    ok=w>0;np.add.at(nb,ix[ok],1);np.add.at(so,ix,w)
                m['infl']=int(nb.max());m['infl8']=int((nb>8).sum());m['sans_poids']=int((nb==0).sum());m['somme']=(float(so.min()),float(so.max()))
        R['mail'].append(m)
    def pro(o):
        d={q.props[0].decode():q.props[4:] for z in ch(o,b'Properties70') for q in z.elems};g=lambda k,v:d.get(k,v)
        return [[round(float(x),4) for x in g('DiffuseColor',(.8,.8,.8))],round(float(g('EmissiveFactor',(0,))[0]),3),round(float(g('Opacity',(1,))[0]),3),round(float(g('ReflectionFactor',(0,))[0]),3),round(float(g('ShininessExponent',g('Shininess',(0,)))[0]),3)]
    R['matieres']={nom(o.props[1]):pro(o) for o in O.values() if o.id==b'Material'}
    R['P']=P;R['ver']=None;return R
def un(f):
    try:return f,lit(f)
    except Exception as e:return f,{'P':[f'illisible {type(e).__name__} {e}']}
if __name__=='__main__':
    d,sortie=sys.argv[1:3];F=[os.path.join(d,x) for x in sorted(os.listdir(d)) if x.endswith('.fbx') and not x.startswith('A_') and (len(sys.argv)<4 or sys.argv[3] in x)]
    with Pool(4) as p:R={os.path.basename(f):r for f,r in p.imap_unordered(un,F,4)}
    json.dump(R,open(sortie,'w'));print(len(R),'fichiers, avec alerte',sum(bool(r['P']) for r in R.values()))
