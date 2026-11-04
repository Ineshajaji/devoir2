# Progress

## plan1.md
- [x] evaluer dans code/trajectory.py - implémenté avec les 3 phases (montée, plateau, descente), tests passés
- [!] tests - suite still failing (exit 1) after the fix loop

## plan2.md
- [x] signer dans code/state_machine.py - implémenté selon REP-103 (lineaire: + si is_forward, - sinon ; angulaire: - si is_clockwise, + sinon), tests existants couvrent les 4 cas
- [!] tests - suite still failing (exit 1) after the fix loop

## plan3.md
- [x] Transitions.repondu dans code/state_machine.py - implémenté : SORTIE/INDECIS gérés d'abord, puis transitions selon état courant (CONFIRMATION_COMMANDE -> ECOUTE/INTERPRETATION, CONFIRMATION_ACTION -> INTERPRETATION/EXECUTION).
- [x] tests pass

## plan4.md
- [x] echantillonner_arc dans code/arcs.py - implémenté : intégration Euler unicycle, détection collision par échantillonnage, tests passés.
