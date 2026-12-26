"""Génération du rapport PDF avec reportlab."""
import io
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reports.graphiques import fig_affaiblissement, fig_comparaison


def _image(fig, largeur_cm=16):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    buf.seek(0)
    w, h = fig.get_size_inches()
    return Image(buf, width=largeur_cm * cm, height=largeur_cm * cm * h / w)


def _table(lignes):
    t = Table(lignes, colWidths=[8 * cm, 4 * cm, 4 * cm][:len(lignes[0])])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#185FA5")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))
    return t


def generer_pdf(p, r, nom_scenario=""):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm)
    s = getSampleStyleSheet()
    el = [Paragraph("Rapport de dimensionnement LTE", s["Title"]),
          Paragraph(f"Date : {datetime.now():%d/%m/%Y %H:%M} &nbsp;&nbsp; Scénario : {nom_scenario}",
                    s["Normal"]), Spacer(1, 12),
          Paragraph("1. Paramètres d'entrée", s["Heading2"]),
          _table([["Paramètre", "Valeur"],
                  ["Fréquence (MHz)", f"{p['freq']:.0f}"],
                  ["Largeur de canal (MHz)", f"{p['bande_mhz']}"],
                  ["Environnement", p["env"]],
                  ["Puissance eNodeB / UE (dBm)", f"{p['p_enb']} / {p['p_ue']}"],
                  ["Hauteur eNodeB / UE (m)", f"{p['hb']} / {p['hm']}"],
                  ["Surface de la zone (km²)", f"{p['surface']}"],
                  ["Nombre d'abonnés", f"{p['abonnes']}"],
                  ["Débit par abonné heure chargée (kbit/s)", f"{p['debit_abonne']}"]]),
          Paragraph("2. Bilan de liaison", s["Heading2"]),
          _table([["Grandeur", "UL", "DL"],
                  ["PIRE (dBm)", f"{r['pire_ul']:.1f}", f"{r['pire_dl']:.1f}"],
                  ["Sensibilité (dBm)", f"{r['sens_ul']:.1f}", f"{r['sens_dl']:.1f}"],
                  ["Marges totales (dB)", f"{r['marges_ul']:.1f}", f"{r['marges_dl']:.1f}"],
                  ["MAPL (dB)", f"{r['mapl_ul']:.1f}", f"{r['mapl_dl']:.1f}"],
                  ["Rayon (km)", f"{r['r_ul']:.3f}", f"{r['r_dl']:.3f}"]]),
          Spacer(1, 8), _image(fig_affaiblissement(p, r)),
          Paragraph("3. Résultats", s["Heading2"]),
          _table([["Résultat", "Valeur"],
                  ["Rayon retenu (km)", f"{r['rayon']:.3f}"],
                  ["Surface d'un site (km²)", f"{r['surface_site']:.3f}"],
                  ["Sites (couverture)", str(r["n_couv"])],
                  ["Débit par site (Mbit/s)", f"{r['debit_site']:.1f}"],
                  ["Trafic total (Mbit/s)", f"{r['trafic']:.1f}"],
                  ["Sites (capacité)", str(r["n_cap"])],
                  ["NOMBRE DE SITES", str(r["n_sites"])],
                  ["Facteur limitant", r["facteur_limitant"]]]),
          Spacer(1, 8), _image(fig_comparaison(r), 11)]
    doc.build(el)
    return buf.getvalue()
