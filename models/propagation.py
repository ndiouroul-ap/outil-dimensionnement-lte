"""Modèles de propagation : Okumura-Hata (f < 1500 MHz) et COST-231 Hata (f >= 1500 MHz)."""
import math

ENVIRONNEMENTS = ["urbain_dense", "urbain", "suburbain", "rural"]


def a_hm(f, hm, grande_ville):
    """Correction liée à la hauteur du mobile (dB)."""
    if grande_ville:
        return 3.2 * (math.log10(11.75 * hm)) ** 2 - 4.97
    return (1.1 * math.log10(f) - 0.7) * hm - (1.56 * math.log10(f) - 0.8)


def nom_modele(f):
    return "Okumura-Hata" if f < 1500 else "COST-231 Hata"


def affaiblissement(d_km, f, hb, hm, env):
    """Affaiblissement de parcours (dB).
    d_km : distance (km), f : fréquence (MHz), hb/hm : hauteurs eNodeB/UE (m)."""
    dense = env == "urbain_dense"
    if f < 1500:
        A, B, Cm = 69.55, 26.16, 0
    else:
        A, B, Cm = 46.3, 33.9, (3 if dense else 0)
    L = (A + B * math.log10(f) - 13.82 * math.log10(hb) - a_hm(f, hm, dense)
         + (44.9 - 6.55 * math.log10(hb)) * math.log10(d_km) + Cm)
    if env == "suburbain":
        L += -2 * (math.log10(f / 28)) ** 2 - 5.4
    elif env == "rural":
        L += -4.78 * (math.log10(f)) ** 2 + 18.33 * math.log10(f) - 40.94
    return L
