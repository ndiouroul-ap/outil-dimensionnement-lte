"""Outil de dimensionnement LTE - Interface Streamlit.
Lancement : streamlit run app.py
"""
import pandas as pd
import streamlit as st

from models.bilan_liaison import PRB_PAR_BANDE
from models.propagation import ENVIRONNEMENTS
from models.scenarios import SCENARIOS
from models.dimensionnement import dimensionner
from reports.graphiques import fig_affaiblissement, fig_comparaison, fig_evolution, fig_grille
from reports.generateur_pdf import generer_pdf
from reports.carte import carte_sites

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
p["lat"] = sb.number_input("Latitude du centre de la zone", value=d["lat"], format="%.4f", step=0.01)
p["lon"] = sb.number_input("Longitude du centre de la zone", value=d["lon"], format="%.4f", step=0.01)

sb.header("4. Trafic et capacité")
p["abonnes"] = sb.number_input("Nombre d'abonnés", value=d["abonnes"], step=1000)
p["debit_abonne"] = sb.number_input("Débit moyen par abonné à l'heure chargée (kbit/s)", value=d["debit_abonne"])
p["eff_spectrale"] = sb.number_input("Efficacité spectrale moyenne (bit/s/Hz)", value=d["eff_spectrale"])
p["nb_secteurs"] = sb.number_input("Secteurs par site", value=d["nb_secteurs"], step=1)
p["charge_max"] = sb.number_input("Taux de charge maximal (0 à 1)", value=d["charge_max"], step=0.05)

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
t1, t2, t3, t4, t6, t5 = st.tabs(["📶 Bilan de liaison", "📐 Couverture", "👥 Capacité",
                                  "✅ Résultat final", "🗺️ Carte", "📄 Rapport"])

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

with t4:
    st.subheader("Résultat final")
    c1, c2, c3 = st.columns(3)
    c1.metric("Sites couverture", r["n_couv"])
    c2.metric("Sites capacité", r["n_cap"])
    c3.metric("SITES NÉCESSAIRES", r["n_sites"])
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

with t5:
    st.subheader("Export du rapport")
    st.write("Téléchargez un rapport PDF contenant les paramètres et les résultats.")
    st.download_button("📥 Télécharger le rapport PDF", data=generer_pdf(p, r, nom_sc),
                       file_name="rapport_dimensionnement_LTE.pdf", mime="application/pdf")
