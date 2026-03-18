from __future__ import annotations

import numpy as np


def haversine_km(coord1: tuple[float, float], coord2: tuple[float, float]) -> float:
    """
    Great-circle distance between two (lat, lon) points in kilometers.
    """

    lat1, lon1 = coord1
    lat2, lon2 = coord2

    r = 6371.0088  # mean Earth radius (km)
    phi1 = np.radians(lat1)
    phi2 = np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)

    a = np.sin(dphi / 2) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlambda / 2) ** 2
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))
    return float(r * c)


def distance(coord1: tuple[float, float], coord2: tuple[float, float]) -> float:
    """
    Backwards-compatible name: returns haversine distance in kilometers.
    """

    return haversine_km(coord1, coord2)

