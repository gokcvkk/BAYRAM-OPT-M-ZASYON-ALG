from __future__ import annotations

from typing import Sequence

import folium


def create_map(
    coords: Sequence[tuple[float, float]],
    route: Sequence[int],
    output_html: str = "route.html",
    start_zoom: int = 12,
) -> str:
    if not coords:
        raise ValueError("coords is empty")
    if not route:
        raise ValueError("route is empty")

    m = folium.Map(location=coords[route[0]], zoom_start=start_zoom, control_scale=True)

    for step, idx in enumerate(route):
        lat, lon = coords[idx]
        folium.Marker(
            (lat, lon),
            popup=f"{step + 1}. durak (#{idx})",
            tooltip=f"{step + 1}. durak",
        ).add_to(m)

    route_coords = [coords[i] for i in route]
    folium.PolyLine(route_coords, color="red", weight=4, opacity=0.9).add_to(m)

    # Emphasize start
    folium.CircleMarker(coords[route[0]], radius=8, color="green", fill=True, fill_opacity=0.9).add_to(m)

    m.save(output_html)
    return output_html

