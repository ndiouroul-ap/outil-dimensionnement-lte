"""Bilan de liaison LTE : PIRE, sensibilité du récepteur, MAPL."""
import math

# Nombre de PRB selon la largeur de canal (MHz)
PRB_PAR_BANDE = {1.4: 6, 3: 15, 5: 25, 10: 50, 15: 75, 20: 100}
BRUIT_THERMIQUE = -174  # dBm/Hz
LARGEUR_PRB_HZ = 180e3  # 12 sous-porteuses x 15 kHz


def pire(p_tx_dbm, g_tx_dbi, pertes_cables_db):
    """Puissance Isotrope Rayonnée Equivalente (dBm)."""
    return p_tx_dbm + g_tx_dbi - pertes_cables_db


def sensibilite(nb_prb, nf_db, sinr_db):
    """Sensibilité du récepteur (dBm) = -174 + 10log(B) + NF + SINR."""
    bande_hz = nb_prb * LARGEUR_PRB_HZ
    return BRUIT_THERMIQUE + 10 * math.log10(bande_hz) + nf_db + sinr_db


def mapl(pire_dbm, sens_dbm, g_rx_dbi, pertes_rx_db, marges_db, g_div_db=0.0):
    """Affaiblissement maximal autorisé (dB).
    marges_db = shadowing + interférence + pénétration + pertes corporelles.
    g_div_db = gain de diversité en réception (eNodeB, voie montante)."""
    return pire_dbm - sens_dbm + g_rx_dbi + g_div_db - pertes_rx_db - marges_db


def rayon_loi_puissance(mapl_db, a, b):
    """Rayon (km) pour une loi d'atténuation L = a + b·log10(R) (TD, partie 1)."""
    return 10 ** ((mapl_db - a) / b)
