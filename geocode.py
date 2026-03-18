from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional, Tuple

from geopy.extra.rate_limiter import RateLimiter
from geopy.geocoders import Nominatim


LatLon = Tuple[float, float]


@dataclass(frozen=True)
class GeocodeResult:
    address: str
    coord: Optional[LatLon]
    raw: Optional[object] = None


class Geocoder:
    """
    Thin wrapper around Nominatim with rate limiting.

    Notes:
    - Nominatim has usage limits; we apply a 1s minimum delay.
    - For production, consider a paid provider / API key.
    """

    def __init__(self, user_agent: str = "bayram-ziyaret-optimizer", timeout: int = 10):
        geolocator = Nominatim(user_agent=user_agent, timeout=timeout)
        self._geocode = RateLimiter(
            geolocator.geocode,
            min_delay_seconds=1.0,
            swallow_exceptions=True,
        )

    def get_coordinates(self, address: str) -> Optional[LatLon]:
        location = self._geocode(address)
        if not location:
            return None
        return (float(location.latitude), float(location.longitude))

    def batch(self, addresses: Iterable[str]) -> list[GeocodeResult]:
        results: list[GeocodeResult] = []
        for addr in addresses:
            location = self._geocode(addr)
            coord = None if not location else (float(location.latitude), float(location.longitude))
            results.append(GeocodeResult(address=addr, coord=coord, raw=location))
        return results


def get_coordinates(address: str) -> Optional[LatLon]:
    """
    Convenience function (keeps your original API shape).
    Creates a short-lived geocoder; prefer `Geocoder` for multiple requests.
    """

    return Geocoder().get_coordinates(address)

