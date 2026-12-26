"""Dimensionnement en couverture : rayon de cellule et nombre de sites."""
import math
from models.propagation import affaiblissement

FACTEUR_SITE_TRISECTORIEL = 1.95  # S_site = 1,95 x R^2


def rayon_cellule(mapl_db, f, hb, hm, env):
    """Rayon R (km) tel que L(R) = MAPL."""
    L1 = affaiblissement(1, f, hb, hm, env)
    pente = 44.9 - 6.55 * math.log10(hb)
    return 10 ** ((mapl_db - L1) / pente)


def surface_site(R_km):
    return FACTEUR_SITE_TRISECTORIEL * R_km ** 2


def nb_sites_couverture(surface_zone_km2, R_km):
    return math.ceil(surface_zone_km2 / surface_site(R_km))
