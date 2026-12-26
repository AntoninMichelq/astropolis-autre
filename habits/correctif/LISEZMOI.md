# Correctif des hauts Astropolis

680 hauts (homme et femme) pouvaient être traversés par le pantalon quand une veste à manches est portée. Ce correctif répare les FBX déjà téléchargés, sans les retélécharger.

1. Mettre `corriger_hauts.py` et `hauts_correctif.bin` dans le même dossier.
2. Lancer, avant l'import dans Unreal : `python corriger_hauts.py CHEMIN_DU_DOSSIER_FBX` (les sous-dossiers sont parcourus)
3. Le script affiche combien de fichiers ont été corrigés. Il peut être relancé sans risque.

Il faut Python 3.7 ou plus, sans rien installer. Seuls les morph targets `sous_veste` et `rentre_sous_veste` changent.

**Limite :** un FBX de haut téléchargé seul depuis le site garde le défaut tant que ce correctif n'est pas passé dessus.

Restent possibles : de petits points de tissu qui percent un manteau long, surtout avec le pull très long chez la femme.
