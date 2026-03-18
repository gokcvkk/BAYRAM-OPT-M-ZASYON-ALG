from __future__ import annotations

import argparse

from geocode import Geocoder
from map_visualization import create_map
from tsp_solver import route_length_km, solve_tsp


def _prompt_addresses() -> list[str]:
    print("Adresleri girin (bitirmek için boş bırakıp Enter).")
    addresses: list[str] = []
    while True:
        addr = input(f"Adres {len(addresses) + 1}: ").strip()
        if not addr:
            break
        addresses.append(addr)
    return addresses


def main() -> None:
    # Eğer interaktif girmek istemezsen, aşağıdaki listeyi doldurup çalıştırabilirsin.
    default_addresses = [
        "Ankara Kızılay",
        "Ankara Çankaya",
        "Ankara Keçiören",
        "Ankara Etimesgut",
        "Ankara Yenimahalle",
    ]

    parser = argparse.ArgumentParser(description="Bayram ziyaret rotası (TSP) optimizer")
    parser.add_argument(
        "--prompt",
        action="store_true",
        help="Adresleri interaktif olarak sor (varsayılan: kapalı, örnek liste kullanılır).",
    )
    args = parser.parse_args()

    addresses = _prompt_addresses() if args.prompt else default_addresses

    geocoder = Geocoder()
    results = geocoder.batch(addresses)

    kept_addresses: list[str] = []
    coords: list[tuple[float, float]] = []
    for r in results:
        if r.coord is None:
            print(f"[GEOCODE FAIL] {r.address}")
            continue
        kept_addresses.append(r.address)
        coords.append(r.coord)

    if len(coords) < 2:
        raise SystemExit("En az 2 adres başarıyla geocode edilmelidir.")

    route = solve_tsp(coords, cycle=True)
    total_km = route_length_km(coords, route)

    print("\nAdresler (kullanılanlar):")
    for i, addr in enumerate(kept_addresses):
        print(f"  #{i}: {addr} -> {coords[i]}")

    print("\nEn iyi rota (indeks):", route)
    print(f"Toplam mesafe (yaklaşık): {total_km:.2f} km")

    out = create_map(coords, route, output_html="route.html")
    print(f"\nHarita oluşturuldu: {out}")


if __name__ == "__main__":
    main()

