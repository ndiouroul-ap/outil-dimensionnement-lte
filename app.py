"""Outil de dimensionnement LTE - Interface Streamlit.
Lancement : streamlit run app.py
"""
import pandas as pd
import streamlit as st

from models.bilan_liaison import PRB_PAR_BANDE
from models.propagation import ENVIRONNEMENTS
from models.scenarios import SCENARIOS
from models.dimensionnement import dimensionner
from reports.graphiques import fig_affaiblissement, fig_comparaison, fig_evolution, fig_grille, fig_couts
from models.couts import evaluer_couts, PRIX_DEFAUT
from reports.generateur_pdf import generer_pdf
from reports.carte import carte_sites
from models.couverture import COEFFICIENTS_SURFACE
from models.qos import qos_cellule
from models.frequences import comparer_motifs, analyse_frequences, MOTIFS
from models.validation_td import lignes_validation, conforme

st.set_page_config(page_title="Dimensionnement LTE", page_icon="📡", layout="wide")
st.title("📡 Outil de dimensionnement LTE")
st.caption("Dimensionnement en couverture (bilan de liaison) et en capacité d'un réseau 4G")

# ------------------------- SAISIE (barre latérale) -------------------------
sb = st.sidebar
sb.header("Scénario")
nom_sc = sb.selectbox("Choisir un scénario prédéfini", list(SCENARIOS.keys()))
d = SCENARIOS[nom_sc]
p = {}

sb.header("1. Paramètres radio")
p["freq"] = sb.number_input("Fréquence (MHz)", value=d["freq"], step=100.0)
bandes = list(PRB_PAR_BANDE.keys())
p["bande_mhz"] = sb.selectbox("Largeur de canal (MHz)", bandes, index=bandes.index(d["bande_mhz"]))
p["p_enb"] = sb.number_input("Puissance eNodeB (dBm)", value=d["p_enb"])
p["p_ue"] = sb.number_input("Puissance UE (dBm)", value=d["p_ue"])
p["g_enb"] = sb.number_input("Gain antenne eNodeB (dBi)", value=d["g_enb"])
p["g_ue"] = sb.number_input("Gain antenne UE (dBi)", value=d["g_ue"])
p["pertes_cables"] = sb.number_input("Pertes câbles eNodeB (dB)", value=d["pertes_cables"])
p["pertes_coupleur"] = sb.number_input("Pertes coupleur eNodeB (dB)", value=d["pertes_coupleur"])
p["g_div"] = sb.number_input("Gain de diversité eNodeB en réception (dB)", value=d["g_div"])
p["nf_enb"] = sb.number_input("Facteur de bruit eNodeB (dB)", value=d["nf_enb"])
p["nf_ue"] = sb.number_input("Facteur de bruit UE (dB)", value=d["nf_ue"])
p["sinr_ul"] = sb.number_input("SINR requis UL (dB)", value=d["sinr_ul"])
p["sinr_dl"] = sb.number_input("SINR requis DL (dB)", value=d["sinr_dl"])
p["prb_ul"] = sb.number_input("PRB alloués à l'UE en bordure (UL)", value=d["prb_ul"], step=1)

sb.header("2. Marges et pertes")
p["shadowing"] = sb.number_input("Marge de shadowing (dB)", value=d["shadowing"])
p["interf_ul"] = sb.number_input("Marge d'interférence UL (dB)", value=d["interf_ul"])
p["interf_dl"] = sb.number_input("Marge d'interférence DL (dB)", value=d["interf_dl"])
p["penetration"] = sb.number_input("Pertes de pénétration (dB)", value=d["penetration"])
p["pertes_corps"] = sb.number_input("Pertes corporelles (dB)", value=d["pertes_corps"])

sb.header("3. Zone")
p["env"] = sb.selectbox("Type d'environnement", ENVIRONNEMENTS, index=ENVIRONNEMENTS.index(d["env"]))
p["surface"] = sb.number_input("Surface de la zone (km²)", value=d["surface"])
p["hb"] = sb.number_input("Hauteur antenne eNodeB (m)", value=d["hb"])
p["hm"] = sb.number_input("Hauteur UE (m)", value=d["hm"])
coefs = list(COEFFICIENTS_SURFACE.keys())
choix_coef = sb.selectbox("Surface d'un site", coefs, index=[v for v in COEFFICIENTS_SURFACE.values()].index(d["coef_surface"]))
p["coef_surface"] = COEFFICIENTS_SURFACE[choix_coef]
p["lat"] = sb.number_input("Latitude du centre de la zone", value=d["lat"], format="%.4f", step=0.01)
p["lon"] = sb.number_input("Longitude du centre de la zone", value=d["lon"], format="%.4f", step=0.01)

sb.header("4. Trafic et capacité")
p["abonnes"] = sb.number_input("Nombre d'abonnés", value=d["abonnes"], step=1000)
p["debit_abonne"] = sb.number_input("Débit moyen par abonné à l'heure chargée (kbit/s)", value=d["debit_abonne"])
p["eff_spectrale"] = sb.number_input("Efficacité spectrale moyenne (bit/s/Hz)", value=d["eff_spectrale"])
p["nb_secteurs"] = sb.number_input("Secteurs par site", value=d["nb_secteurs"], step=1)
p["charge_max"] = sb.number_input("Taux de charge maximal (0 à 1)", value=d["charge_max"], step=0.05)

sb.header("5. Qualité de service et fréquences")
p["debit_cible"] = sb.number_input("Débit cible par utilisateur actif (Mbit/s)", value=d["debit_cible"], step=0.5)
p["activite"] = sb.number_input("Taux d'activité à l'heure chargée (%)", value=d["activite"] * 100, step=0.5) / 100
p["blocage_cible"] = sb.number_input("Taux de blocage admissible (%)", value=d["blocage_cible"] * 100, step=0.5) / 100
p["motif"] = sb.selectbox("Motif de réutilisation K", MOTIFS, index=MOTIFS.index(d["motif"]))
p["exposant"] = sb.number_input("Exposant d'affaiblissement n (C/I)", value=d["exposant"], step=0.1)
p["spectre_dispo"] = sb.number_input("Spectre disponible par sens (MHz)", value=d["spectre_dispo"], step=5.0)
p["critere_qos"] = sb.checkbox("Intégrer le critère de blocage (Erlang B) au nombre de sites", value=d["critere_qos"])

sb.header("6. Coûts (millions de FCFA)")
prix = {}
with sb.expander("Prix unitaires (hypothèses modifiables)"):
    prix["genie_civil"] = st.number_input("Génie civil par site", value=PRIX_DEFAUT["genie_civil"])
    prix["enodeb"] = st.number_input("eNodeB par site", value=PRIX_DEFAUT["enodeb"])
    prix["secteur"] = st.number_input("Radio et antenne par secteur", value=PRIX_DEFAUT["secteur"])
    prix["transmission"] = st.number_input("Transmission par site", value=PRIX_DEFAUT["transmission"])
    prix["installation"] = st.number_input("Installation par site", value=PRIX_DEFAUT["installation"])
    prix["licence_mhz"] = st.number_input("Licence de spectre par MHz", value=PRIX_DEFAUT["licence_mhz"])
    prix["energie"] = st.number_input("Énergie par site et par an", value=PRIX_DEFAUT["energie"])
    prix["loyer"] = st.number_input("Location du terrain par site et par an", value=PRIX_DEFAUT["loyer"])
    prix["maintenance_pct"] = st.number_input("Maintenance (% du CAPEX équipements par an)", value=PRIX_DEFAUT["maintenance_pct"])
    prix["duree"] = int(st.number_input("Durée d'étude (années)", value=PRIX_DEFAUT["duree"], step=1, min_value=1))

if sb.button("🔢 Calculer", type="primary", width="stretch"):
    st.session_state["calcule"] = True

# ------------------------- CONTRÔLE DES SAISIES -------------------------
erreurs = []
if p["freq"] < 150 or p["freq"] > 3000:
    erreurs.append("La fréquence doit être comprise entre 150 et 3000 MHz.")
if p["hb"] <= 0 or p["hm"] <= 0:
    erreurs.append("Les hauteurs d'antenne doivent être strictement positives.")
if p["surface"] <= 0:
    erreurs.append("La surface de la zone doit être strictement positive.")
if p["abonnes"] <= 0 or p["debit_abonne"] <= 0:
    erreurs.append("Le nombre d'abonnés et le débit par abonné doivent être positifs.")
if p["eff_spectrale"] <= 0 or p["nb_secteurs"] < 1:
    erreurs.append("L'efficacité spectrale et le nombre de secteurs doivent être positifs.")
if p["debit_cible"] <= 0 or p["activite"] <= 0 or not 0 < p["blocage_cible"] < 1:
    erreurs.append("Le débit cible, le taux d'activité et le taux de blocage doivent être positifs.")
if p["spectre_dispo"] <= 0 or p["exposant"] <= 0:
    erreurs.append("Le spectre disponible et l'exposant d'affaiblissement doivent être positifs.")
if not 0 < p["charge_max"] <= 1:
    erreurs.append("Le taux de charge doit être compris entre 0 et 1.")
if p["prb_ul"] < 1 or p["prb_ul"] > PRB_PAR_BANDE[p["bande_mhz"]]:
    erreurs.append("Le nombre de PRB UL doit être entre 1 et le nombre de PRB du canal.")

if not st.session_state.get("calcule"):
    st.info("👈 Remplissez les paramètres à gauche puis cliquez sur **Calculer**.")
    st.stop()
if erreurs:
    for e in erreurs:
        st.error("❌ " + e)
    st.stop()

r = dimensionner(p)

# ------------------------- RÉSULTATS -------------------------
t1, t2, t3, t7, t4, t9, t6, t8, t5 = st.tabs(["📶 Bilan de liaison", "📐 Couverture", "👥 Capacité",
                                              "📡 Canaux et fréquences", "✅ Résultat final", "💰 Coûts",
                                              "🗺️ Carte", "🎓 Validation cours / TD", "📄 Rapport"])
couts = evaluer_couts(r["n_sites"], p["nb_secteurs"], p["bande_mhz"], p["abonnes"], p["surface"], prix)

with t1:
    st.subheader("Bilan de liaison")
    st.write(f"Modèle de propagation utilisé : **{r['modele']}** — "
             f"{r['nb_prb_dl']} PRB pour {p['bande_mhz']} MHz")
    st.dataframe(pd.DataFrame({
        "Grandeur": ["PIRE (dBm)", "Sensibilité récepteur (dBm)", "Marges totales (dB)", "MAPL (dB)"],
        "Montante (UL)": [r["pire_ul"], r["sens_ul"], r["marges_ul"], r["mapl_ul"]],
        "Descendante (DL)": [r["pire_dl"], r["sens_dl"], r["marges_dl"], r["mapl_dl"]],
    }).round(2), hide_index=True, width="stretch")
    st.pyplot(fig_affaiblissement(p, r))

with t2:
    st.subheader("Dimensionnement en couverture")
    c1, c2, c3 = st.columns(3)
    c1.metric("Rayon UL", f"{r['r_ul']:.3f} km")
    c2.metric("Rayon DL", f"{r['r_dl']:.3f} km")
    c3.metric("Rayon retenu", f"{r['rayon']:.3f} km")
    c1.metric("Surface d'un site", f"{r['surface_site']:.3f} km²")
    c2.metric("Surface de la zone", f"{p['surface']} km²")
    c3.metric("Sites (couverture)", r["n_couv"])
    st.info(f"Liaison limitante : **{r['liaison_limitante']}**")

with t3:
    st.subheader("Dimensionnement en capacité")
    c1, c2, c3 = st.columns(3)
    c1.metric("Débit par secteur", f"{r['debit_secteur']:.1f} Mbit/s")
    c2.metric("Débit par site", f"{r['debit_site']:.1f} Mbit/s")
    c3.metric("Trafic total", f"{r['trafic']:.1f} Mbit/s")
    c3.metric("Sites (capacité)", r["n_cap"])
    st.pyplot(fig_evolution(p, r))

with t7:
    st.subheader("Capacité des canaux et qualité de service (Erlang B)")
    q = qos_cellule(r, p)
    st.write("Chaque cellule est vue comme un ensemble de « canaux » : une place correspond à un "
             f"utilisateur servi à son débit cible de {p['debit_cible']} Mbit/s. Le trafic offert est le "
             "nombre moyen d'utilisateurs actifs simultanés, et la loi d'Erlang B donne la probabilité de blocage.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Cellules (secteurs)", q["nb_cellules"])
    c2.metric("PRB par cellule", q["prb_cellule"])
    c3.metric("Abonnés par cellule", f"{q['abonnes_cellule']:.0f}")
    c4.metric("Trafic offert", f"{q['trafic_erl']:.2f} Erl")
    c1.metric("Canaux disponibles", q["canaux"])
    c2.metric("Canaux requis (Erlang B)", q["canaux_requis"])
    c3.metric("Canaux requis (N = A + k√A)", q["canaux_approx"])
    c4.metric("Blocage obtenu", f"{q['blocage'] * 100:.3f} %")
    if q["qos_ok"]:
        st.success(f"Qualité de service respectée : blocage de {q['blocage'] * 100:.3f} % "
                   f"≤ {p['blocage_cible'] * 100:.1f} % admissible.")
    else:
        st.error(f"Qualité de service non respectée : blocage de {q['blocage'] * 100:.2f} % "
                 f"> {p['blocage_cible'] * 100:.1f} %. Il faut plus de sites ou plus de bande.")

    st.subheader("Répartition des fréquences (motif de réutilisation)")
    fr = analyse_frequences(p["motif"], p["exposant"], r["rayon"], p["bande_mhz"], p["spectre_dispo"], q["nb_cellules"])
    st.write("Selon le concept cellulaire du cours, les fréquences sont réparties sur un motif de K cellules, "
             "puis réutilisées à la distance D = R·√(3K). Le rapport porteuse sur interférence vaut "
             "C/I ≈ (D/R)ⁿ / 6. En LTE, on utilise le plus souvent K = 1 : chaque cellule utilise toute la bande.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Motif K", fr["k"])
    c2.metric("Distance de réutilisation D", f"{fr['distance_reutilisation_km']:.2f} km")
    c3.metric("C/I estimé", f"{fr['c_i_db']:.1f} dB")
    c4.metric("Spectre requis par sens", f"{fr['spectre_requis_mhz']:.0f} MHz")
    if fr["faisable"]:
        st.success(f"Plan de fréquences faisable : {fr['spectre_requis_mhz']:.0f} MHz requis ≤ "
                   f"{p['spectre_dispo']:.0f} MHz disponibles. Chaque fréquence est réutilisée environ "
                   f"{fr['reutilisations_par_frequence']} fois.")
    else:
        st.error(f"Plan de fréquences impossible : {fr['spectre_requis_mhz']:.0f} MHz requis > "
                 f"{p['spectre_dispo']:.0f} MHz disponibles.")
    comp = comparer_motifs(p["exposant"], r["rayon"], p["bande_mhz"], p["spectre_dispo"], q["nb_cellules"])
    st.dataframe(pd.DataFrame({
        "Motif K": [c["k"] for c in comp],
        "D/R": [round(c["d_r"], 2) for c in comp],
        "D (km)": [round(c["distance_reutilisation_km"], 2) for c in comp],
        "C/I (dB)": [round(c["c_i_db"], 1) for c in comp],
        "Spectre requis (MHz)": [c["spectre_requis_mhz"] for c in comp],
        "Faisable": ["✅" if c["faisable"] else "❌" for c in comp],
    }), hide_index=True, width="stretch")

with t8:
    st.subheader("Validation sur les exercices du cours et du TD")
    st.write("Les exercices du TD 2025 et l'exemple du chapitre 3 sont recalculés avec les fonctions "
             "de l'outil (bilan de liaison et loi d'Erlang B). La référence est le corrigé du TD ou le "
             "calcul manuel avec la table d'Erlang de l'annexe du TD.")
    lignes = lignes_validation()
    fmt = lambda v: v if isinstance(v, str) else (f"{v:.0f}" if float(v).is_integer() else f"{v:.3f}".rstrip("0"))
    df_val = pd.DataFrame({
        "Exercice": [l[0] for l in lignes], "Grandeur": [l[1] for l in lignes],
        "Référence": [fmt(l[2]) for l in lignes], "Outil": [fmt(round(l[3], 3)) if not isinstance(l[3], str) else l[3] for l in lignes],
        "Conforme": ["✅" if conforme(l[2], l[3]) else "❌" for l in lignes]})
    nb_ok = sum(conforme(l[2], l[3]) for l in lignes)
    st.metric("Résultats conformes", f"{nb_ok} / {len(lignes)}")
    st.dataframe(df_val, hide_index=True, width="stretch", height=38 * (len(lignes) + 1))

with t4:
    st.subheader("Résultat final")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Sites couverture", r["n_couv"])
    c2.metric("Sites capacité", r["n_cap"])
    c3.metric("Sites qualité de service", r["n_qos"])
    c4.metric("SITES NÉCESSAIRES", r["n_sites"])
    if r["critere_qos"]:
        st.caption("Critère de blocage activé : N = max(N_couverture, N_capacité, N_QoS).")
    else:
        st.caption("Critère de blocage non activé : N = max(N_couverture, N_capacité). "
                   "Le nombre de sites QoS est affiché à titre indicatif.")
    st.success(f"Il faut **{r['n_sites']} sites** (eNodeB). "
               f"Le réseau est limité par la **{r['facteur_limitant']}**.")
    g1, g2 = st.columns(2)
    g1.pyplot(fig_comparaison(r))
    g2.pyplot(fig_grille(r))

with t6:
    st.subheader("Carte du déploiement")
    st.write(f"Zone d'étude de **{p['surface']} km²** (carré orange) et **{r['n_sites']} sites** "
             f"(points rouges) disposés en maillage hexagonal. Les cercles bleus représentent "
             f"la portée de chaque cellule (R = {r['rayon']:.2f} km).")
    deck, sites = carte_sites(r, p)
    st.pydeck_chart(deck, height=520)
    st.caption("Position indicative des sites : elle ne remplace pas une planification radio "
               "sur le terrain. Une connexion Internet est nécessaire pour le fond de carte.")
    with st.expander("Coordonnées des sites"):
        tab = pd.DataFrame(sites)[["nom", "lat", "lon"]].round(5)
        tab.columns = ["Site", "Latitude", "Longitude"]
        st.dataframe(tab, hide_index=True, width="stretch")
        st.download_button("📥 Télécharger les coordonnées (CSV)", tab.to_csv(index=False).encode("utf-8"),
                           file_name="sites_lte.csv", mime="text/csv")

with t9:
    st.subheader("Évaluation économique du réseau")
    st.write(f"Coûts estimés pour **{r['n_sites']} sites** tri-sectoriels et une licence de "
             f"**{p['bande_mhz']} MHz**, en millions de FCFA. Les prix unitaires sont des hypothèses "
             "de travail, modifiables dans la rubrique « 6. Coûts » de la barre latérale.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("CAPEX total", f"{couts['capex_total']:,.0f} M FCFA".replace(",", " "))
    c2.metric("OPEX annuel", f"{couts['opex_annuel']:,.0f} M FCFA".replace(",", " "))
    c3.metric(f"Coût total sur {couts['duree']} ans", f"{couts['cout_total']:,.0f} M FCFA".replace(",", " "))
    c4.metric("Coût par abonné", f"{couts['cout_par_abonne_fcfa']:,.0f} FCFA".replace(",", " "))
    g1, g2 = st.columns(2)
    g1.dataframe(pd.DataFrame({"Poste CAPEX": list(couts["capex"].keys()),
                               "Montant (M FCFA)": [round(v, 1) for v in couts["capex"].values()]}),
                 hide_index=True, width="stretch")
    g2.dataframe(pd.DataFrame({"Poste OPEX annuel": list(couts["opex"].keys()),
                               "Montant (M FCFA/an)": [round(v, 1) for v in couts["opex"].values()]}),
                 hide_index=True, width="stretch")
    st.pyplot(fig_couts(couts))
    st.info(f"CAPEX moyen par site : {couts['capex_par_site']:.1f} M FCFA — coût total par km² : "
            f"{couts['cout_par_km2']:.1f} M FCFA.")

with t5:
    st.subheader("Export du rapport")
    st.write("Téléchargez un rapport PDF contenant les paramètres et les résultats.")
    st.download_button("📥 Télécharger le rapport PDF", data=generer_pdf(p, r, nom_sc, prix),
                       file_name="rapport_dimensionnement_LTE.pdf", mime="application/pdf")
