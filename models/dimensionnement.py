"""Enchaîne tous les calculs et renvoie un dictionnaire de résultats."""
from models.bilan_liaison import pire, sensibilite, mapl, PRB_PAR_BANDE
from models.propagation import nom_modele
from models.couverture import rayon_cellule, surface_site, nb_sites_couverture
from models.erlang import trafic_max
import math
from models.capacite import debit_secteur, debit_site, trafic_total, nb_sites_capacite


def dimensionner(p):
    """p : dictionnaire des paramètres saisis."""
    nb_prb_dl = PRB_PAR_BANDE[p["bande_mhz"]]
    marges_ul = p["shadowing"] + p["interf_ul"] + p["penetration"] + p["pertes_corps"]
    marges_dl = p["shadowing"] + p["interf_dl"] + p["penetration"] + p["pertes_corps"]

    # Liaison montante : UE -> eNodeB
    pertes_enb = p["pertes_cables"] + p.get("pertes_coupleur", 0.0)
    pire_ul = pire(p["p_ue"], p["g_ue"], 0)
    sens_ul = sensibilite(p["prb_ul"], p["nf_enb"], p["sinr_ul"])
    mapl_ul = mapl(pire_ul, sens_ul, p["g_enb"], pertes_enb, marges_ul, p.get("g_div", 0.0))

    # Liaison descendante : eNodeB -> UE
    pire_dl = pire(p["p_enb"], p["g_enb"], pertes_enb)
    sens_dl = sensibilite(nb_prb_dl, p["nf_ue"], p["sinr_dl"])
    mapl_dl = mapl(pire_dl, sens_dl, p["g_ue"], 0, marges_dl)

    args = (p["freq"], p["hb"], p["hm"], p["env"])
    r_ul = rayon_cellule(mapl_ul, *args)
    r_dl = rayon_cellule(mapl_dl, *args)
    rayon = min(r_ul, r_dl)
    coef = p.get("coef_surface", 1.95)
    n_couv = nb_sites_couverture(p["surface"], rayon, coef)

    d_sect = debit_secteur(p["bande_mhz"], p["eff_spectrale"])
    d_site = debit_site(p["bande_mhz"], p["eff_spectrale"], p["nb_secteurs"])
    trafic = trafic_total(p["abonnes"], p["debit_abonne"])
    n_cap = nb_sites_capacite(trafic, d_site, p["charge_max"])

    # Critère de qualité de service (Erlang B) : sites pour que le blocage reste <= cible
    canaux = math.floor(d_sect / p.get("debit_cible", 1.0))
    a_max = trafic_max(canaux, p.get("blocage_cible", 0.02)) if canaux > 0 else 0
    a_total = p["abonnes"] * p.get("activite", 0.02)
    n_qos = math.ceil(math.ceil(a_total / a_max - 1e-9) / p["nb_secteurs"]) if a_max > 0 else 0
    n_sites = max(n_couv, n_cap, n_qos) if p.get("critere_qos") else max(n_couv, n_cap)
    return {
        "modele": nom_modele(p["freq"]), "nb_prb_dl": nb_prb_dl,
        "pire_ul": pire_ul, "sens_ul": sens_ul, "marges_ul": marges_ul, "mapl_ul": mapl_ul,
        "pire_dl": pire_dl, "sens_dl": sens_dl, "marges_dl": marges_dl, "mapl_dl": mapl_dl,
        "r_ul": r_ul, "r_dl": r_dl, "rayon": rayon,
        "liaison_limitante": "Montante (UL)" if r_ul <= r_dl else "Descendante (DL)",
        "surface_site": surface_site(rayon, coef), "n_couv": n_couv,
        "debit_secteur": d_sect, "debit_site": d_site, "trafic": trafic, "n_cap": n_cap,
        "n_sites": n_sites,
        "n_qos": n_qos, "critere_qos": bool(p.get("critere_qos")),
        "facteur_limitant": ("qualité de service" if p.get("critere_qos") and n_qos > max(n_couv, n_cap)
                             else ("couverture" if n_couv >= n_cap else "capacité")),
    }
