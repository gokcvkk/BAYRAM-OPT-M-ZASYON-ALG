from __future__ import annotations

from typing import Sequence

import networkx as nx

from distance import haversine_km


def solve_tsp(coords: Sequence[tuple[float, float]], cycle: bool = True) -> list[int]:
    """
    Returns an order of indices that approximates a shortest route.

    If `cycle=True`, the returned route is a cycle (starts and ends at same node).
    """

    if len(coords) < 2:
        return list(range(len(coords)))

    g = nx.Graph()
    n = len(coords)
    for i in range(n):
        for j in range(i + 1, n):
            g.add_edge(i, j, weight=haversine_km(coords[i], coords[j]))

    route = nx.approximation.traveling_salesman_problem(g, cycle=cycle, weight="weight")

    # Normalize to a plain list[int]
    return [int(x) for x in route]


def route_length_km(coords: Sequence[tuple[float, float]], route: Sequence[int]) -> float:
    if len(route) < 2:
        return 0.0
    total = 0.0
    for a, b in zip(route, route[1:]):
        total += haversine_km(coords[a], coords[b])
    return float(total)

