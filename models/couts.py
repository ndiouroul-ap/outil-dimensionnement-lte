"""Évaluation économique : CAPEX, OPEX et coût total (millions de FCFA).
Les prix unitaires sont des hypothèses de travail modifiables dans l'interface."""

PRIX_DEFAUT = {
    "genie_civil": 25.0,      # pylône, terrain, clôture, shelter (par site)
    "enodeb": 10.0,           # bande de base eNodeB (par site)
    "secteur": 3.5,           # radio (RRU) + antenne (par secteur)
    "transmission": 6.0,      # faisceau hertzien ou fibre (par site)
    "installation": 2.0,      # ingénierie, installation, mise en service (par site)
    "licence_mhz": 30.0,      # licence de spectre (par MHz, une fois)
    "energie": 3.5,           # électricité et carburant (par site et par an)
    "loyer": 2.0,             # location du terrain (par site et par an)
    "maintenance_pct": 8.0,   # maintenance (% du CAPEX équipements par an)
    "duree": 5,               # durée d'étude (années)
}


def evaluer_couts(n_sites, nb_secteurs, bande_mhz, abonnes, surface_km2, prix=None):
    c = dict(PRIX_DEFAUT, **(prix or {}))
    capex = {
        "Génie civil (pylône, terrain)": n_sites * c["genie_civil"],
        "eNodeB (bande de base)": n_sites * c["enodeb"],
        "Secteurs (radio et antennes)": n_sites * nb_secteurs * c["secteur"],
        "Transmission": n_sites * c["transmission"],
        "Installation et mise en service": n_sites * c["installation"],
        "Licence de spectre": bande_mhz * c["licence_mhz"],
    }
    capex_total = sum(capex.values())
    equipements = capex["eNodeB (bande de base)"] + capex["Secteurs (radio et antennes)"] + capex["Transmission"]
    opex = {
        "Énergie": n_sites * c["energie"],
        "Location des terrains": n_sites * c["loyer"],
        "Maintenance": equipements * c["maintenance_pct"] / 100,
    }
    opex_annuel = sum(opex.values())
    total = capex_total + c["duree"] * opex_annuel
    return {
        "capex": capex, "capex_total": capex_total, "opex": opex, "opex_annuel": opex_annuel,
        "duree": c["duree"], "cout_total": total,
        "cout_par_abonne_fcfa": total * 1e6 / abonnes,
        "cout_par_km2": total / surface_km2,
        "capex_par_site": capex_total / n_sites,
    }
