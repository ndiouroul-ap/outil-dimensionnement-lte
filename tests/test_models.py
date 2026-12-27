"""Tests unitaires - lancer avec : pytest"""
import math
from models.bilan_liaison import pire, sensibilite, mapl
from models.propagation import affaiblissement
from models.couverture import rayon_cellule, nb_sites_couverture
from models.capacite import debit_site, trafic_total, nb_sites_capacite
from models.dimensionnement import dimensionner
from models.scenarios import SCENARIOS

A = SCENARIOS["A - Dakar Plateau (urbain dense)"]


def test_pire():
    assert pire(46, 18, 2) == 62


def test_sensibilite_1prb():
    # -174 + 10log(180000) = -121,45 dBm
    assert abs(sensibilite(1, 0, 0) - (-121.45)) < 0.01


def test_mapl():
    assert mapl(62, -100, 0, 0, 30) == 132


def test_rayon_inverse_affaiblissement():
    # Au rayon trouvé, l'affaiblissement doit être égal au MAPL
    R = rayon_cellule(130, 1800, 30, 1.5, "urbain")
    assert abs(affaiblissement(R, 1800, 30, 1.5, "urbain") - 130) < 1e-6


def test_nb_sites_couverture():
    assert nb_sites_couverture(19.5, 1) == 10  # 1,95 km² par site


def test_capacite():
    assert debit_site(20, 2, 3) == 120
    assert trafic_total(1000, 1000) == 1000
    assert nb_sites_capacite(700, 100, 0.7) == 10


def test_coherence_puissance():
    faible = dimensionner(dict(A, p_enb=40.0, p_ue=20.0))
    forte = dimensionner(dict(A, p_enb=46.0, p_ue=23.0))
    assert forte["rayon"] > faible["rayon"]


def test_coherence_frequence():
    assert dimensionner(dict(A, freq=800.0))["rayon"] > dimensionner(dict(A, freq=2600.0))["rayon"]


def test_coherence_environnement():
    assert dimensionner(dict(A, env="rural"))["rayon"] > dimensionner(dict(A, env="urbain_dense"))["rayon"]


def test_coherence_abonnes():
    assert dimensionner(dict(A, abonnes=500000))["n_cap"] > dimensionner(A)["n_cap"]


def test_resultat_final_est_le_maximum():
    r = dimensionner(A)
    assert r["n_sites"] == max(r["n_couv"], r["n_cap"])


# ---- Validation sur le cours et le TD ----
from models.erlang import erlang_b, trafic_max, canaux_approximation
from models.validation_td import td_bilan, lignes_validation, conforme
from models.frequences import rapport_d_r, analyse_frequences
from models.qos import qos_cellule


def test_td_bilan_cas1_equilibre():
    r = td_bilan(1)
    assert r["L_DL"] == 153 and r["L_UL"] == 153 and r["equilibree"]


def test_td_bilan_cas2_rayons():
    r = td_bilan(2)
    assert r["L_UL"] == 150 and not r["equilibree"]
    assert abs(r["R_DL"] - 2.85) < 0.01 and abs(r["R_UL"] - 2.34) < 0.01


def test_erlang_table_cours():
    assert abs(trafic_max(14, 0.02) - 8.2003) < 0.001   # exemple du chapitre 3
    assert abs(trafic_max(53, 0.01) - 40.602) < 0.001   # table de l'annexe du TD


def test_erlang_b_coherent():
    assert erlang_b(0, 5) == 1.0 and erlang_b(10, 0) == 0.0
    assert erlang_b(20, 10) < erlang_b(10, 10)


def test_approximation_erlang():
    assert canaux_approximation(1600, 0.01) == 1680


def test_toutes_validations_td():
    assert all(conforme(l[2], l[3]) for l in lignes_validation())


def test_reutilisation_frequences():
    assert abs(rapport_d_r(7) - 21 ** 0.5) < 1e-9
    f = analyse_frequences(3, 3.5, 1.0, 20, 20, 30)
    assert f["spectre_requis_mhz"] == 60 and not f["faisable"]


def test_qos_scenario_a():
    q = qos_cellule(dimensionner(A), A)
    assert q["canaux"] == 36 and q["qos_ok"]


def test_coefficient_surface():
    assert dimensionner(dict(A, coef_surface=7.8))["n_couv"] < dimensionner(A)["n_couv"]


# ---- Qualité de service intégrée et coûts ----
from models.couts import evaluer_couts

C_ = SCENARIOS["C - Thiès (suburbain)"]


def test_critere_qos_desactive_par_defaut():
    assert dimensionner(C_)["n_sites"] == 20


def test_critere_qos_active():
    r = dimensionner(dict(C_, critere_qos=True))
    assert r["n_qos"] == 25 and r["n_sites"] == 25 and r["facteur_limitant"] == "qualité de service"


def test_couts_scenario_a():
    c = evaluer_couts(54, 3, 20, 150000, 15)
    assert abs(c["capex_total"] - (54 * (25 + 10 + 6 + 2) + 162 * 3.5 + 20 * 30)) < 1e-6
    assert abs(c["cout_total"] - (c["capex_total"] + 5 * c["opex_annuel"])) < 1e-6


def test_couts_croissent_avec_les_sites():
    assert evaluer_couts(60, 3, 20, 1000, 10)["cout_total"] > evaluer_couts(30, 3, 20, 1000, 10)["cout_total"]
