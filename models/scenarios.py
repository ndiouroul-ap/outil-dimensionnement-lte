"""Valeurs par défaut et scénarios prédéfinis."""

COMMUN = {
    "bande_mhz": 20, "p_enb": 46.0, "p_ue": 23.0, "g_enb": 18.0, "g_ue": 0.0,
    "pertes_cables": 2.0, "nf_enb": 2.0, "nf_ue": 7.0, "sinr_ul": -3.0, "sinr_dl": -1.0,
    "prb_ul": 4, "shadowing": 8.0, "interf_ul": 2.0, "interf_dl": 4.0, "pertes_corps": 3.0,
    "hb": 30.0, "hm": 1.5, "eff_spectrale": 1.8, "nb_secteurs": 3, "charge_max": 0.7,
    "g_div": 0.0, "pertes_coupleur": 0.0, "coef_surface": 1.95,
    "debit_cible": 1.0, "activite": 0.02, "blocage_cible": 0.02,
    "motif": 1, "exposant": 3.5, "spectre_dispo": 20.0, "critere_qos": False,
}

SCENARIOS = {
    "A - Dakar Plateau (urbain dense)": dict(COMMUN, freq=1800.0, env="urbain_dense",
        penetration=18.0, surface=15.0, lat=14.6720, lon=-17.4380, abonnes=150000, debit_abonne=20.0),
    "B - Pikine (urbain)": dict(COMMUN, freq=1800.0, env="urbain",
        penetration=15.0, surface=30.0, lat=14.7520, lon=-17.3900, abonnes=200000, debit_abonne=15.0),
    "C - Thiès (suburbain)": dict(COMMUN, freq=1800.0, env="suburbain",
        penetration=12.0, surface=70.0, lat=14.7910, lon=-16.9260, abonnes=100000, debit_abonne=15.0),
    "D - Zone rurale (Kaffrine)": dict(COMMUN, freq=800.0, env="rural", bande_mhz=10, hb=40.0,
        penetration=8.0, spectre_dispo=10.0, surface=500.0, lat=14.1000, lon=-15.5500, abonnes=10000, debit_abonne=10.0),
}
