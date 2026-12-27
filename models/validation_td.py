"""Reproduction des exercices du TD 2025 (Dr FALL) avec les fonctions de l'outil."""
import math
from models.bilan_liaison import pire, mapl, rayon_loi_puissance
from models.erlang import trafic_max, canaux_necessaires, canaux_approximation


def td_bilan(cas):
    """Partie 1, exercices 1 et 2 : BTS 39 dBm, feeder 3 dB, antenne 14 dBi,
    sensibilité BTS -104 dBm, diversité 5 dB ; MS : PIRE 33 dBm (cas 1) ou 30 dBm (cas 2),
    sensibilité -103 dBm. Loi L = 137 + 35,2·log10(R)."""
    pire_ms = 33 if cas == 1 else 30
    l_dl = mapl(pire(39, 14, 3), -103, 0, 0, 0)
    l_ul = mapl(pire_ms, -104, 14, 3, 0, g_div_db=5)
    return {"L_DL": l_dl, "L_UL": l_ul, "equilibree": abs(l_dl - l_ul) < 0.5,
            "R_DL": rayon_loi_puissance(l_dl, 137, 35.2), "R_UL": rayon_loi_puissance(l_ul, 137, 35.2)}


def td_cellules(trafic_total, frequences, motif, it_reserves=3, blocage=0.01, secteurs=3):
    """Exercices 2, 3 et 6 de la partie 2 (porteuses GSM de 8 IT)."""
    porteuses = frequences // motif
    tch = porteuses * 8 - it_reserves
    a_cell = trafic_max(tch, blocage)
    cellules = math.ceil(trafic_total / a_cell - 1e-9)
    return {"porteuses": porteuses, "tch": tch, "A_cellule": a_cell, "cellules": cellules,
            "sites": math.ceil(cellules / secteurs), "canaux_total": cellules * tch}


def lignes_validation():
    """Liste (exercice, grandeur, référence, valeur outil) — référence = corrigé du TD ou
    calcul manuel avec la table d'Erlang de l'annexe du TD."""
    L = []
    c1, c2 = td_bilan(1), td_bilan(2)
    L += [("P1 – Ex. 1", "Affaiblissement max DL (dB)", 153, c1["L_DL"]),
          ("P1 – Ex. 1", "Affaiblissement max UL (dB)", 153, c1["L_UL"]),
          ("P1 – Ex. 1", "Liaison équilibrée", "Oui", "Oui" if c1["equilibree"] else "Non"),
          ("P1 – Ex. 1", "Rayon de cellule (km)", 2.85, c1["R_DL"]),
          ("P1 – Ex. 2", "Affaiblissement max DL (dB)", 153, c2["L_DL"]),
          ("P1 – Ex. 2", "Affaiblissement max UL (dB)", 150, c2["L_UL"]),
          ("P1 – Ex. 2", "Liaison équilibrée", "Non", "Oui" if c2["equilibree"] else "Non"),
          ("P1 – Ex. 2", "Rayon DL (km)", 2.85, c2["R_DL"]),
          ("P1 – Ex. 2", "Rayon UL (km)", 2.34, c2["R_UL"])]
    L += [("Cours ch. 3", "Trafic offert N = 14, B = 2 % (Erl)", 8.2003, trafic_max(14, 0.02))]
    L += [("P2 – Ex. 1", "Canaux pour 1 600 Erl à 1 % (approximation)", 1680, canaux_approximation(1600, 0.01))]
    e2 = td_cellules(1600, 63, 3)
    L += [("P2 – Ex. 2", "TCH par cellule (63 fréq., motif 3)", 165, e2["tch"]),
          ("P2 – Ex. 2", "Trafic max par cellule (Erl)", 145.97, e2["A_cellule"]),
          ("P2 – Ex. 2", "Nombre de cellules", 11, e2["cellules"])]
    e3 = td_cellules(50000 * 0.050, 63, 9)
    L += [("P2 – Ex. 3", "Canaux pour 2 500 Erl à 1 % (approximation)", 2600, canaux_approximation(2500, 0.01)),
          ("P2 – Ex. 3", "TCH par cellule (63 fréq., motif 9)", 53, e3["tch"]),
          ("P2 – Ex. 3", "Trafic max par cellule (Erl)", 40.602, e3["A_cellule"]),
          ("P2 – Ex. 3", "Nombre de cellules", 62, e3["cellules"])]
    a4 = 1000 * 0.5 * (0.5 * 0.80 + 0.6 * 0.65) * 90 / 3600
    L += [("P2 – Ex. 4", "Trafic total de la zone (Erl)", 9.875, a4),
          ("P2 – Ex. 4", "Canaux TCH nécessaires à 1 %", 18, canaux_necessaires(a4, 0.01))]
    e6 = td_cellules(1_000_000 * 0.20 * 0.032, 63, 9)
    e6b = td_cellules(1_000_000 * 0.20 * 0.032 * 1.2, 63, 9)
    L += [("P2 – Ex. 6", "Trafic total (Erl)", 6400, 1_000_000 * 0.20 * 0.032),
          ("P2 – Ex. 6", "Trafic max par cellule (Erl)", 40.602, e6["A_cellule"]),
          ("P2 – Ex. 6", "Nombre de cellules", 158, e6["cellules"]),
          ("P2 – Ex. 6", "Nombre de sites (tri-sectoriels)", 53, e6["sites"]),
          ("P2 – Ex. 6", "Cellules avec marge de mobilité de 20 %", 190, e6b["cellules"]),
          ("P2 – Ex. 6", "Sites avec marge de mobilité de 20 %", 64, e6b["sites"])]
    return L


def conforme(ref, val):
    if isinstance(ref, str):
        return ref == val
    tol = 0.01 if abs(ref) < 20 else 0.005 * abs(ref)
    return abs(ref - val) <= max(tol, 0.005)
