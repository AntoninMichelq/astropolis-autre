"""Fait tourner importer_astropolis.py sur une imitation du module unreal.

Usage : STUB=<unreal.py du stub> python3 essai_import.py <dossier des audits> <dossier des fbx> [tout]
Sans « tout » : l'essai, les deux importeurs et les pannes simulées. Avec « tout » : tous les assets. Les deux peuvent tourner en même temps.
"""
import sys,json,importlib.util
import os;ICI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,ICI);import faux_unreal as F
for q in('habits','meubles','exterieur','portes','livres','produits','aliments','animaux','vegetation','interieurs','persos'):F.AUD.update(json.load(open(f'{sys.argv[1]}/audit_{q}.json')))
s=importlib.util.spec_from_file_location('imp',ICI+'/../importer_astropolis.py');M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
for n,f in json.load(open(ICI+'/../donnees_unreal.json'))['assets'].items():
    if 'duree' in f:F.ANIM[n]=f['duree']
def go(*a):
    r=M.principal(list(a));print(a[0],a[2:],{k:(v if not isinstance(v,dict) else dict(list(v.items())[:4])) for k,v in r.items()},'\n');return r
A=sys.argv[2]
E=json.load(open(ICI+'/../donnees_unreal.json'));ha=next(n for n in E['essai'] if E['assets'][n].get('cles') and n.startswith('SK_Femme_haut'));sm=next(n for n in E['essai'] if E['assets'][n].get('prises'));sk=next(n for n in E['essai'] if E['assets'][n].get('mobiles'))
if 'tout' not in sys.argv:
    r=go('essai',A);assert not r['defauts'] and not r['reglages_absents'],r
    r0=(r['hauts_corriges'],r['hauts_non_corriges'])
    r=go('verifier',A);assert not r['defauts']
    assert r0==(0,[]) or r0[0]==680,r0
    M.corriger_hauts=lambda fbx,bilan:None  # contrôlé une fois : relire les 792 hauts à chaque essai est long
    F.D.clear();M._textures.clear();M._instances.clear();M._meres.clear();r=go('essai',A,'ancien','lod');assert not r['defauts'] and not r['reglages_absents']
    # pannes simulées : chacune doit être vue
    for p,n,mot in(('echelle',sm,'taille'),('cles',ha,'morph'),('armature',sk,'os en trop'),('refus',ha,'refusé'),('prises',sm,None),('nom',sm,None),('echelle',ha,'taille'),('duree','A_livre_dernier_metro_Ouvrir_Debut','durée'),('nom','A_livre_dernier_metro_Fermer_Fin',None)):
        F.D.clear();M._textures.clear();M._instances.clear();M._meres.clear();F.PANNES={p:{n}};r=M.principal(['essai',A]);d=r['defauts'];print('PANNE',p,n,d,r['prises_creees']);assert (not d if mot is None else list(d)==[n] and mot in d[n][0]),d
else:
    M.corriger_hauts=lambda fbx,bilan:None  # contrôlé dans l'autre partie
    F.D.clear();M._textures.clear();M._instances.clear();M._meres.clear()
    r=go('stable',A);assert tuple(r)==M.STABLE and all(not x['defauts'] and not x['fbx_introuvables'] for x in r.values())
    assert r['interieurs']['niveaux']==len(E['pieces']) and r['interieurs']['instances']==sum(len(x['poses']) for p in E['pieces'].values() for x in p['rangees'])
    r=go('verifier',A);assert not r['defauts'] and r['sans_defaut']==len(E['assets'])
    r=go('habits',A);assert r['importes']==0
    f=E['assets'][sm];M.lib.set_metadata_tag(M.charger(f),M.TRACE,'ancien');r=go(f['genre'],A);assert r['importes']==r['fbx_changes']==1 and not r['defauts']
print('TOUT EST BON')
