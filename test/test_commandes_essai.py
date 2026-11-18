"""
Tests avec mes propres enregistrements : avancer, reculer, tourner a droite,
tourner a gauche et confirmer avec « oui ».

Fait sur le modele de test_enregistrements_enseignant.py. Les cinq fichiers
audio sont dans le dossier humainrobot:

  Avancer.m4a   « Avance tout droit. »
  Reculer.m4a   « Recule. »
  Droite.m4a    « Tourne a droite. »
  Gauche.m4a    « Tourne a gauche. »
  Oui.m4a       « Oui. »

J'ai evite les chiffres dans les phrases parce que Whisper ecrivait « 1m » et
« 45° » au lieu de « 1 metre » et « 45 degres ». La distance et l'angle sont
donc ceux par defaut dans la configuration.

Deux types de tests :
  - sans materiel : on part du texte attendu et on verifie que la commande
    passe par la machine d'etats et que la tortue bouge dans le bon sens ;
  - avec materiel (-m hardware) : Whisper transcrit les vrais fichiers et on
    compare avec le texte attendu. Ces tests sont sautes si un fichier manque.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ihr_ros.turtle_io import open_turtle

from faux_ollama import FauxOllama
from llm_interpreter import LlmInterpreter
from state_machine import Etat, MachineDialogue, Reponse, interpreter_reponse
from voice import ScriptedInput, SortieVocale
from voice_turtle import boucle

_RACINE_DEPOT = Path(__file__).resolve().parent.parent.parent

#: Texte obtenu avec Whisper 'small' en francais (mesure au labo le 18/11/2026).
#: Whisper ne met pas de point final et met parfois une minuscule au debut.
AVANCER = "avance tout droit"
RECULER = "Recule"
DROITE = "tourne à droite"
GAUCHE = "tourne à gauche"
CONFIRMATION = "Oui"

ENREGISTREMENTS = {
    "Avancer.m4a": AVANCER,
    "Reculer.m4a": RECULER,
    "Droite.m4a": DROITE,
    "Gauche.m4a": GAUCHE,
    "Oui.m4a": CONFIRMATION,
}


def _plan(action: str, is_forward: bool, is_clockwise: bool) -> str:
    """Reponse JSON que le LLM rendrait pour une commande simple."""
    return json.dumps({
        "action": action,
        "distance_m": 1.0,
        "angle_deg": 90.0,
        "is_forward": is_forward,
        "is_clockwise": is_clockwise,
    })


#: (phrase dictee, reponse du LLM, action attendue, signe lineaire, signe angulaire)
#: signe : +1 positif, -1 negatif, 0 nul. REP-103 : gauche (antihoraire) positif.
COMMANDES = [
    pytest.param(AVANCER, _plan("avancer", True, False), "avancer", +1, 0, id="avancer"),
    pytest.param(RECULER, _plan("reculer", False, False), "reculer", -1, 0, id="reculer"),
    pytest.param(DROITE, _plan("tourner", True, True), "tourner", 0, -1, id="droite"),
    pytest.param(GAUCHE, _plan("tourner", True, False), "tourner", 0, +1, id="gauche"),
]


def _signe(valeur: float) -> int:
    if valeur > 1e-9:
        return +1
    if valeur < -1e-9:
        return -1
    return 0


def _nouvelle_machine(cfg) -> MachineDialogue:
    return MachineDialogue(
        mots_accord=cfg["affirmative_words"],
        mots_refus=cfg["negative_words"],
        mots_sortie=cfg["quit_words"],
    )


# --------------------------------------------------------------------- la confirmation dictee

def test_la_confirmation_dictee_est_un_accord(cfg):
    """« Oui. », tel que dicte par l'etudiante, vaut ACCORD."""
    resultat = interpreter_reponse(CONFIRMATION, cfg["affirmative_words"],
                                   cfg["negative_words"], cfg["quit_words"])

    assert resultat is Reponse.ACCORD


@pytest.mark.parametrize("phrase", [AVANCER, RECULER, DROITE, GAUCHE])
def test_une_commande_dictee_n_est_pas_prise_pour_une_confirmation(cfg, phrase):
    """Une commande de mouvement n'est ni un accord ni un refus : elle ne valide rien."""
    resultat = interpreter_reponse(phrase, cfg["affirmative_words"],
                                   cfg["negative_words"], cfg["quit_words"])

    assert resultat is Reponse.INDECIS


# --------------------------------------------------------------------- le sens du mouvement

@pytest.mark.parametrize("phrase,reponse_llm,action,signe_lin,signe_ang", COMMANDES)
def test_la_commande_dictee_donne_le_bon_sens(cfg, phrase, reponse_llm, action,
                                              signe_lin, signe_ang):
    """
    La phrase dictee devient UNE action, avec le bon signe : avancer positif,
    reculer negatif, droite (horaire) negatif, gauche (antihoraire) positif.
    """
    interprete = LlmInterpreter(cfg, client=FauxOllama([reponse_llm]))

    resultat = interprete.interpreter(phrase)

    assert resultat.ok is True
    assert len(resultat.plan) == 1
    etape = resultat.plan.etapes[0]
    assert etape.nom == action
    assert _signe(etape.linear) == signe_lin
    assert _signe(etape.angular) == signe_ang


# --------------------------------------------------------------------- le parcours complet

@pytest.mark.parametrize("phrase,reponse_llm,action,signe_lin,signe_ang", COMMANDES)
def test_la_commande_dictee_traverse_la_machine_jusqu_a_l_execution(
        cfg, phrase, reponse_llm, action, signe_lin, signe_ang):
    """
    Commande dictee, puis « Oui. » pour la transcription, puis « Oui. » pour le
    plan : l'action part vers la tortue et la session se termine normalement.
    """
    machine = _nouvelle_machine(cfg)
    entree = ScriptedInput([phrase, CONFIRMATION, CONFIRMATION],
                           phrase_de_fin="Quitter.")
    voix = SortieVocale(actif=False)
    interprete = LlmInterpreter(cfg, client=FauxOllama([reponse_llm]))
    turtle = open_turtle("sim", with_window=False, announce=None)

    try:
        resume = boucle(machine, entree, voix, interprete, turtle, cfg,
                        max_tours=20, sleep=lambda _: None)
    finally:
        turtle.close()

    assert resume["etat_final"] == Etat.ARRET.value
    assert resume["echecs_interpretation"] == []
    assert resume["actions_executees"] == [action]


# --------------------------------------------------------------------- l'etage materiel

@pytest.mark.hardware
@pytest.mark.parametrize("nom,attendu", sorted(ENREGISTREMENTS.items()))
def test_les_transcriptions_de_l_etudiante_disent_la_verite(cfg, nom, attendu):
    """
    Retranscrit le vrai fichier avec le vrai moteur et le compare a la constante.
    Sauté si le fichier est absent ; lancer avec :

        ..\\.venv\\Scripts\\python.exe -m pytest test/test_commandes_essai.py -m hardware -v
    """
    chemin = _RACINE_DEPOT / nom
    if not chemin.is_file():
        pytest.skip(f"{nom} absent de {_RACINE_DEPOT}")

    from voice import _ajouter_repertoires_dll_cuda, charger_modele_whisper

    peripherique = cfg["speech_device"]
    _ajouter_repertoires_dll_cuda(peripherique)
    modele = charger_modele_whisper(cfg["speech_model_size"],
                                    cfg["speech_compute_type"], peripherique)

    segments, _ = modele.transcribe(str(chemin),
                                    language=str(cfg["speech_language"]).split("-")[0])
    obtenu = " ".join(s.text for s in segments).strip()

    assert obtenu == attendu, (
        f"{nom} se transcrit {obtenu!r} et non {attendu!r}. "
        "Mettre a jour la constante de ce fichier."
    )