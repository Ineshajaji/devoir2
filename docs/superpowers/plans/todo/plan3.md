# Plan 3 : repondu



Dans code/state_machine.py, remplacer le raise NotImplementedError de repondu.

Garder la ligne self._exiger au debut. Changer d'etat avec self._aller.

Ne pas modifier test/.



Lire la reponse avec interpreter_reponse(). Il faut traiter SORTIE et INDECIS d'abord, avant l'etat courant.

* SORTIE : Etat.ARRET, "Mot de sortie entendu. Au revoir."
* INDECIS : on reste dans le meme etat, "Répondez par oui ou par non."
* En CONFIRMATION_COMMANDE :

&#x20; si oui : passer a Etat.INTERPRETATION, "Commande confirmée. Interprétation en cours."

&#x20; si non : vider self.commande, puis passer a Etat.ECOUTE, "Commande annulée. Répétez."

* En CONFIRMATION_ACTION :

&#x20; si oui : passer a Etat.EXECUTION, "Plan confirmé. Exécution."

&#x20; si non : mettre self.plan a None, garder la commande, puis passer a Etat.INTERPRETATION, "Plan refusé. Nouvelle interprétation."



Tests : test_refus_en_confirmation_commande_renvoie_a_ecoute_jamais_a_interpretation,

test_refus_en_confirmation_action_renvoie_a_interpretation_jamais_a_ecoute

