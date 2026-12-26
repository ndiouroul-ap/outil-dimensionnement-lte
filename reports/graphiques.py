"""Graphiques matplotlib utilisés par l'interface et le rapport PDF."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from models.propagation import affaiblissement
from models.capacite import trafic_total, nb_sites_capacite


def fig_affaiblissement(p, r):
    d = np.linspace(0.05, max(3 * r["rayon"], 1), 300)
    L = [affaiblissement(x, p["freq"], p["hb"], p["hm"], p["env"]) for x in d]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.plot(d, L, color="#185FA5", label=f"Affaiblissement ({r['modele']})")
    ax.axhline(r["mapl_ul"], color="#D85A30", ls="--", label=f"MAPL UL = {r['mapl_ul']:.1f} dB")
    ax.axhline(r["mapl_dl"], color="#1D9E75", ls=":", label=f"MAPL DL = {r['mapl_dl']:.1f} dB")
    ax.axvline(r["rayon"], color="gray", lw=0.8)
    ax.annotate(f"R = {r['rayon']:.2f} km", (r["rayon"], min(L)), xytext=(5, 5),
                textcoords="offset points")
    ax.set_xlabel("Distance (km)"); ax.set_ylabel("Affaiblissement (dB)")
    ax.grid(alpha=0.3); ax.legend(fontsize=8); fig.tight_layout()
    return fig


def fig_comparaison(r):
    fig, ax = plt.subplots(figsize=(5, 3.4))
    barres = ax.bar(["Couverture", "Capacité"], [r["n_couv"], r["n_cap"]],
                    color=["#7F77DD", "#1D9E75"])
    ax.bar_label(barres)
    ax.set_ylabel("Nombre de sites"); ax.set_title(f"Résultat : {r['n_sites']} sites")
    ax.grid(axis="y", alpha=0.3); fig.tight_layout()
    return fig


def fig_evolution(p, r):
    abonnes = np.linspace(max(p["abonnes"] * 0.1, 100), p["abonnes"] * 3, 50)
    n_cap = [nb_sites_capacite(trafic_total(a, p["debit_abonne"]), r["debit_site"],
                               p["charge_max"]) for a in abonnes]
    n_tot = [max(r["n_couv"], n) for n in n_cap]
    fig, ax = plt.subplots(figsize=(7, 3.4))
    ax.plot(abonnes, n_cap, color="#1D9E75", label="Sites capacité")
    ax.axhline(r["n_couv"], color="#7F77DD", ls="--", label="Sites couverture")
    ax.plot(abonnes, n_tot, color="black", lw=2, alpha=0.6, label="Sites nécessaires")
    ax.axvline(p["abonnes"], color="gray", lw=0.8)
    ax.set_xlabel("Nombre d'abonnés"); ax.set_ylabel("Nombre de sites")
    ax.grid(alpha=0.3); ax.legend(fontsize=8); fig.tight_layout()
    return fig


def fig_grille(r, nb_max=60):
    """Représentation schématique des sites en grille hexagonale."""
    n = min(r["n_sites"], nb_max)
    R = r["rayon"]; dx = 1.5 * R * np.sqrt(3); dy = 1.5 * R
    cols = int(np.ceil(np.sqrt(n)))
    fig, ax = plt.subplots(figsize=(5, 5))
    k = 0
    for i in range(cols):
        for j in range(cols):
            if k >= n:
                break
            x = j * dx + (dx / 2 if i % 2 else 0); y = i * dy
            ax.add_patch(plt.Circle((x, y), R * 1.2, color="#378ADD", alpha=0.15))
            ax.plot(x, y, "^", color="#0C447C")
            k += 1
    ax.set_aspect("equal"); ax.autoscale()
    ax.set_xlabel("km"); ax.set_ylabel("km")
    titre = f"{n} sites" + (f" (sur {r['n_sites']})" if r["n_sites"] > nb_max else "")
    ax.set_title(f"Déploiement schématique : {titre}")
    fig.tight_layout()
    return fig
