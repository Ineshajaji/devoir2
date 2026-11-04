# Audit

## plan3.md
Le plan a été révisé et aucun problème n'a été trouvé.

## plan4.md
Le plan a été révisé et aucun problème n'a été trouvé.

## Batch 1 (fichiers sources généraux)

1. **`code/llm_interpreter.py`** (ligne ~360, dans `interpreter`): Les valeurs `temperature: 0.0` et `seed: 1` sont des littéraux en dur dans l'appel `generate()`. **Problème**: Violation de R0 (pas de valeurs numériques en dur) et R19 (reproductibilité). Bien que la détermination soit l'objectif, ces paramètres de comportement du modèle devraient être lisibles depuis la configuration (`settings`) pour permettre l'ajustement sans modification du code, conformément à l'esprit de R0 et R4 (provenance des valeurs).
2. **`code/diagnostic_micro.py`** (ligne ~220, dans `essayer_bissection`): La boucle d'attente `for _ in range(20): ... time.sleep(0.1)` est une attente arbitraire et non configurable. **Problème**: Violation de R0 (valeurs en dur pour le timeout/retry) et R10 (timeout explicite). Si l'écriture du fichier prend plus de 2 secondes, le code continue sans erreur explicite, ce qui peut mener à une lecture de fichier incomplet (repli silencieux, R8).
3. **`code/dialogue_manager_node.py`** (ligne ~310, dans `_publier_intention`): L'accès `self._machine.plan.etapes[0]` suppose implicitement que le plan n'est pas vide. **Problème**: Manque de chemin d'erreur explicite (R8). Bien que `Plan` lève une erreur à la construction si vide, une vérification défensive ici avec un message d'erreur clair serait plus robuste si l'état de la machine changeait. De plus, la simplification ne publiant que la première étape n'est pas signalée dans le message publié, ce qui peut induire en erreur l'opérateur (R8 : pas de repli silencieux sur le comportement).
4. **`code/arcs.py`** (ligne ~150, dans `echantillonner_arc`): L'utilisation de la constante `1e-9` pour les comparaisons d'arrondi (`t <= duree_etape + 1e-9`). **Problème**: Valeur magique (R0). Cette tolérance dépend de la précision numérique de l'intégration et devrait être un paramètre nommé ou dérivé de la résolution `resolution_s` pour être transparente et ajustable.
5. **`code/grille_view.py`** (ligne ~100, dans `occupation_disque`): Le type de retour est déclaré `Any` alors que la fonction retourne un `numpy.ndarray`. **Problème**: Manque de précision typique, ce qui rend le code moins lisible et plus sujet aux erreurs d'usage par l'appelant. L'import local de `numpy` est acceptable mais devrait être cohérent avec la gestion des dépendances du projet.

