"""Carte des sites : zone d'étude carrée et sites disposés en maillage hexagonal."""
import math
import pydeck as pdk

KM_PAR_DEG_LAT = 110.574


def _km_vers_deg(lat, dx_km, dy_km):
    dlat = dy_km / KM_PAR_DEG_LAT
    dlon = dx_km / (111.320 * math.cos(math.radians(lat)))
    return dlon, dlat


def positions_sites(n_sites, surface_km2):
    """Positions (x, y) en km, centrées sur la zone, en maillage hexagonal.
    L'espacement est choisi pour que chaque site couvre S_zone / N_sites."""
    cote = math.sqrt(surface_km2)
    D = math.sqrt(2 * surface_km2 / (math.sqrt(3) * n_sites))  # distance entre sites
    for _ in range(200):
        pts = []
        dy = D * math.sqrt(3) / 2
        j = 0
        y = -cote / 2 + dy / 2
        while y <= cote / 2:
            x = -cote / 2 + (D / 2 if j % 2 else D / 4)
            while x <= cote / 2:
                pts.append((x, y))
                x += D
            y += dy
            j += 1
        if len(pts) >= n_sites:
            pts.sort(key=lambda p: p[0] ** 2 + p[1] ** 2)
            return pts[:n_sites], cote
        D *= 0.97
    return pts, cote


def carte_sites(r, p):
    lat0, lon0 = p["lat"], p["lon"]
    pts, cote = positions_sites(r["n_sites"], p["surface"])
    h = cote / 2
    coins = [(-h, -h), (h, -h), (h, h), (-h, h)]
    zone = [[lon0 + _km_vers_deg(lat0, x, y)[0], lat0 + _km_vers_deg(lat0, x, y)[1]] for x, y in coins]
    sites = []
    for i, (x, y) in enumerate(pts, 1):
        dlon, dlat = _km_vers_deg(lat0, x, y)
        sites.append({"lon": lon0 + dlon, "lat": lat0 + dlat, "nom": f"Site {i}",
                      "rayon_m": r["rayon"] * 1000})

    couches = [
        pdk.Layer("PolygonLayer", [{"contour": zone, "nom": "Zone d'étude"}], get_polygon="contour",
                  get_fill_color=[255, 140, 0, 25], get_line_color=[220, 90, 0, 220],
                  line_width_min_pixels=2, pickable=False),
        pdk.Layer("ScatterplotLayer", sites, get_position=["lon", "lat"], get_radius="rayon_m",
                  get_fill_color=[24, 95, 165, 45], get_line_color=[24, 95, 165, 160],
                  stroked=True, line_width_min_pixels=1, pickable=False),
        pdk.Layer("ScatterplotLayer", sites, get_position=["lon", "lat"], get_radius=40,
                  radius_min_pixels=4, radius_max_pixels=8, get_fill_color=[180, 20, 20, 230],
                  pickable=True),
    ]
    zoom = max(6, min(15, 13.5 - math.log2(max(cote, 0.5))))
    vue = pdk.ViewState(latitude=lat0, longitude=lon0, zoom=zoom)
    return pdk.Deck(layers=couches, initial_view_state=vue, map_style=None,
                    tooltip={"text": "{nom}"}), sites
