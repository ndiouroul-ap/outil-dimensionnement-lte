"""Réutilisation des fréquences (concept cellulaire, cours chapitre 2)."""
import math

MOTIFS = [1, 3, 4, 7, 9, 12]


def rapport_d_r(k):
    """D/R = √(3K) pour un motif de K cellules."""
    return math.sqrt(3 * k)


def c_sur_i_db(k, n=3.5):
    """C/I ≈ (D/R)^n / 6 (6 cellules co-canal au premier anneau), en dB."""
    return 10 * math.log10(rapport_d_r(k) ** n / 6)


def analyse_frequences(k, n, rayon_km, bande_canal_mhz, spectre_dispo_mhz, nb_cellules):
    spectre_requis = k * bande_canal_mhz
    return {
        "k": k,
        "d_r": rapport_d_r(k),
        "distance_reutilisation_km": rapport_d_r(k) * rayon_km,
        "c_i_db": c_sur_i_db(k, n),
        "spectre_requis_mhz": spectre_requis,
        "faisable": spectre_requis <= spectre_dispo_mhz + 1e-9,
        "nb_clusters": math.ceil(nb_cellules / k),
        "reutilisations_par_frequence": math.ceil(nb_cellules / k),
    }


def comparer_motifs(n, rayon_km, bande_canal_mhz, spectre_dispo_mhz, nb_cellules):
    return [analyse_frequences(k, n, rayon_km, bande_canal_mhz, spectre_dispo_mhz, nb_cellules)
            for k in MOTIFS]
