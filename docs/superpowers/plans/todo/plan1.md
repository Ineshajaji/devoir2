# Plan 1 : evaluer



Dans code/trajectory.py, remplacer le raise NotImplementedError de evaluer.

Garder les lignes deja ecrites au debut.
Ne pas modifier test/.



La tortue accelere, roule a vitesse constante, puis freine.

On note a = profil.acceleration, t1 = profil.duree_montee, v = profil.vitesse_crete,

T = profil.duree_totale, D = profil.distance.



* si t >= T : position D, vitesse 0
* la montee (t <= t1) : vitesse a*t
* le plateau : vitesse v
* la descente : vitesse a*(T - t), avec T - t le temps restant

La position est l'aire sous la courbe de vitesse.



Rendre Echantillon(position=..., vitesse=...).



Tests : test_evaluer_ecrete_avant_le_depart_et_apres_la_fin, test_vitesse_nulle_aux_deux_bouts,

test_vitesse_maximale_respectee


Les tests existent deja dans test/. Ne pas creer ni modifier de fichier de test.
