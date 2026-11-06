# Plan 2 : signer



Dans code/state_machine.py, remplacer le raise NotImplementedError de signer.

Ne pas modifier test/.



Idee : les vitesses recues sont positives, on ne fait que choisir leur signe.

* lineaire : positive si is_forward, sinon negative ;
* angulaire : negative si is_clockwise (droite), sinon positive (gauche), selon REP-103.

Rendre le tuple (lineaire, angulaire).



Tests a faire passer : test_signer_is_forward_vrai_rend_une_vitesse_lineaire_positive,

test_signer_is_clockwise_vrai_rend_une_vitesse_angulaire_negative.


Les tests existent deja dans test/. Ne pas creer ni modifier de fichier de test.
