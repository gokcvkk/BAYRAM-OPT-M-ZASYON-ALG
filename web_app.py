from __future__ import annotations

import os
from dataclasses import dataclass

from flask import Flask, render_template, request

from geocode import Geocoder
from tsp_solver import route_length_km, solve_tsp


@dataclass(frozen=True)
class Stop:
    idx: int
    address: str
    coord: tuple[float, float]


def _parse_addresses(text: str) -> list[str]:
    # One address per line; ignore empty lines.
    return [line.strip() for line in (text or "").splitlines() if line.strip()]


def _apply_context(addresses: list[str], context: str) -> list[str]:
    ctx = (context or "").strip()
    if not ctx:
        return addresses

    out: list[str] = []
    ctx_lower = ctx.casefold()
    for a in addresses:
        a_stripped = a.strip()
        if not a_stripped:
            continue
        # If user already included the context (or a part of it), don't double-append.
        if ctx_lower in a_stripped.casefold():
            out.append(a_stripped)
        else:
            out.append(f"{a_stripped}, {ctx}")
    return out


def _build_map_html(coords: list[tuple[float, float]], route: list[int]) -> str:
    # Build folium map as HTML snippet we can embed.
    import folium

    m = folium.Map(location=coords[route[0]], zoom_start=12, control_scale=True)

    for step, idx in enumerate(route):
        folium.Marker(
            coords[idx],
            popup=f"{step + 1}. durak (#{idx})",
            tooltip=f"{step + 1}. durak",
        ).add_to(m)

    folium.PolyLine([coords[i] for i in route], color="red", weight=4, opacity=0.9).add_to(m)
    folium.CircleMarker(coords[route[0]], radius=8, color="green", fill=True, fill_opacity=0.9).add_to(m)

    # _repr_html_ returns an <iframe ...> wrapper that works great in templates.
    return m._repr_html_()


def create_app() -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def index():
        default_context = "Ankara, Türkiye"
        example = "\n".join(
            [
                "Kızılay Meydanı",
                "Atatürk Bulvarı No: 12, Çankaya",
                "Fatih Cd No: 3, Keçiören",
                "Istasyon Mah. No: 8, Etimesgut",
                "Yenimahalle Belediyesi",
            ]
        )
        return render_template("index.html", addresses_text=example, context_text=default_context)

    @app.post("/optimize")
    def optimize():
        addresses_text = request.form.get("addresses", "")
        context_text = request.form.get("context", "")
        addresses = _parse_addresses(addresses_text)
        queries = _apply_context(addresses, context_text)

        if len(addresses) < 2:
            return render_template(
                "index.html",
                addresses_text=addresses_text,
                context_text=context_text,
                error="En az 2 adres girmelisin (her satır 1 adres).",
            )

        geocoder = Geocoder()
        results = geocoder.batch(queries)

        kept_addresses: list[str] = []
        coords: list[tuple[float, float]] = []
        failed: list[str] = []

        for original, r in zip(addresses, results):
            if r.coord is None:
                failed.append(original)
                continue
            kept_addresses.append(original)
            coords.append(r.coord)

        if len(coords) < 2:
            return render_template(
                "index.html",
                addresses_text=addresses_text,
                context_text=context_text,
                error="Adreslerin çoğu koordinata çevrilemedi. Daha spesifik adres yazmayı dene.",
                failed=failed,
            )

        route = solve_tsp(coords, cycle=True)
        total_km = route_length_km(coords, route)

        stops = [Stop(idx=i, address=kept_addresses[i], coord=coords[i]) for i in range(len(coords))]
        ordered_stops = [stops[i] for i in route]

        map_html = _build_map_html(coords, route)

        return render_template(
            "index.html",
            addresses_text=addresses_text,
            context_text=context_text,
            failed=failed,
            route=route,
            total_km=total_km,
            ordered_stops=ordered_stops,
            map_html=map_html,
        )

    return app


if __name__ == "__main__":
    app = create_app()
    # Windows-friendly defaults
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=True)

