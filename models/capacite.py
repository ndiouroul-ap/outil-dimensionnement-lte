"""Dimensionnement en capacité."""
import math


def debit_secteur(bande_mhz, eff_spectrale):
    """Débit moyen d'un secteur (Mbit/s)."""
    return bande_mhz * eff_spectrale


def debit_site(bande_mhz, eff_spectrale, nb_secteurs=3):
    """Débit moyen d'un site (Mbit/s)."""
    return debit_secteur(bande_mhz, eff_spectrale) * nb_secteurs


def trafic_total(abonnes, debit_abonne_kbps):
    """Trafic total à l'heure chargée (Mbit/s)."""
    return abonnes * debit_abonne_kbps / 1000


def nb_sites_capacite(trafic_mbps, debit_site_mbps, charge_max=0.7):
    return math.ceil(trafic_mbps / (debit_site_mbps * charge_max))
