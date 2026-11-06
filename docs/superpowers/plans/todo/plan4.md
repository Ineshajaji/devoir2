# Plan 4 : echantillonner_arc



Dans code/arcs.py, remplacer le raise NotImplementedError de echantillonner_arc.

Ne pas modifier test/.



But : faire avancer la tortue petit a petit et trouver la premiere collision.



* Partir de pose_depart.
* Avant chaque pas, tester la collision. Si collision, la noter et arreter.
* Sinon, garder la position dans les echantillons.
* Prendre les vitesses avec evaluer sur les deux profils, multipliees par leur sens.
* Avancer d'un pas resolution_s avec le modele unicycle, par Euler explicite.
* Arreter a la fin de duree_etape.
* Retourner ResultatArc avec les echantillons et la collision (ou None).



Tests : test_arc_dont_le_segment_etait_libre_est_refuse, test_arc_entre_dans_l_obstacle_est_detecte,

test_arc_frole_l_obstacle_sans_le_toucher


Les tests existent deja dans test/. Ne pas creer ni modifier de fichier de test.
