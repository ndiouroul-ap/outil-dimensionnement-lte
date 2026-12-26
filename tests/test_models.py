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
