"""Capacité des canaux et qualité de service (Erlang B appliqué à une cellule LTE)."""
import math
from models.erlang import erlang_b, canaux_necessaires, canaux_approximation


def qos_cellule(r, p):
    nb_cellules = r["n_sites"] * p["nb_secteurs"]
    abonnes_cellule = p["abonnes"] / nb_cellules
    trafic_erl = abonnes_cellule * p["activite"]           # utilisateurs actifs simultanés
    canaux = math.floor(r["debit_secteur"] / p["debit_cible"])  # « canaux » = places au débit cible
    blocage = erlang_b(canaux, trafic_erl)
    return {
        "nb_cellules": nb_cellules,
        "prb_cellule": r["nb_prb_dl"],
        "abonnes_cellule": abonnes_cellule,
        "trafic_erl": trafic_erl,
        "canaux": canaux,
        "blocage": blocage,
        "canaux_requis": canaux_necessaires(trafic_erl, p["blocage_cible"]),
        "canaux_approx": canaux_approximation(trafic_erl, p["blocage_cible"]) if trafic_erl > 0 else 0,
        "qos_ok": blocage <= p["blocage_cible"],
    }
