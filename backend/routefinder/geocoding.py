"""Address geocoding providers."""

from __future__ import annotations

import hashlib
import json
import urllib.parse
import urllib.request

from .config import Settings
from .models import Coordinate, GeocodeResult, SearchError


class Geocoder:
    def geocode(self, address_text: str) -> GeocodeResult:
        raise NotImplementedError


class DemoGeocoder(Geocoder):
    """Deterministic geocoder for local use and demos."""

    _known = {
        "freedom park, charlotte, nc": Coordinate(35.1900, -80.8431),
        "little sugar creek greenway, charlotte, nc": Coordinate(35.2075, -80.8353),
        "central park, new york, ny": Coordinate(40.7829, -73.9654),
        "golden gate park, san francisco, ca": Coordinate(37.7694, -122.4862),
        "zillker park, austin, tx": Coordinate(30.2670, -97.7729),
        "grant park, chicago, il": Coordinate(41.8758, -87.6189),
    }

    def geocode(self, address_text: str) -> GeocodeResult:
        cleaned = " ".join(address_text.strip().lower().split())
        if not cleaned:
            raise SearchError("INVALID_ADDRESS", "Enter an address or place name.", 422)

        coordinate = self._known.get(cleaned)
        confidence = 0.95
        warnings: tuple[str, ...] = ()
        if coordinate is None:
            digest = hashlib.sha256(cleaned.encode("utf-8")).digest()
            lat_fraction = int.from_bytes(digest[:4], "big") / 2**32
            lng_fraction = int.from_bytes(digest[4:8], "big") / 2**32
            coordinate = Coordinate(
                latitude=25.0 + lat_fraction * 22.0,
                longitude=-124.0 + lng_fraction * 57.0,
            )
            confidence = 0.55
            warnings = (
                "Using demo geocoding. Configure a live geocoding provider for real address resolution.",
            )

        return GeocodeResult(
            address_text=address_text,
            display_name=address_text.strip(),
            coordinate=coordinate,
            confidence=confidence,
            provider="demo",
            warnings=warnings,
        )


class NominatimGeocoder(Geocoder):
    def __init__(self, user_agent: str) -> None:
        self.user_agent = user_agent

    def geocode(self, address_text: str) -> GeocodeResult:
        cleaned = address_text.strip()
        if not cleaned:
            raise SearchError("INVALID_ADDRESS", "Enter an address or place name.", 422)

        query = urllib.parse.urlencode({"q": cleaned, "format": "jsonv2", "limit": "1"})
        request = urllib.request.Request(
            f"https://nominatim.openstreetmap.org/search?{query}",
            headers={"User-Agent": self.user_agent},
        )
        try:
            with urllib.request.urlopen(request, timeout=4) as response:
                data = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            raise SearchError(
                "GEOCODING_UNAVAILABLE",
                "The geocoding service is unavailable. Try again or switch to demo geocoding.",
                503,
            ) from exc

        if not data:
            raise SearchError(
                "ADDRESS_NOT_FOUND",
                "That address could not be found. Try a more specific place name.",
                404,
            )

        item = data[0]
        return GeocodeResult(
            address_text=address_text,
            display_name=item.get("display_name", cleaned),
            coordinate=Coordinate(float(item["lat"]), float(item["lon"])),
            confidence=float(item.get("importance", 0.7) or 0.7),
            provider="nominatim",
        )


class CachedGeocoder(Geocoder):
    def __init__(self, provider: Geocoder) -> None:
        self.provider = provider
        self.cache: dict[str, GeocodeResult] = {}

    def geocode(self, address_text: str) -> GeocodeResult:
        key = " ".join(address_text.lower().split())
        if key not in self.cache:
            self.cache[key] = self.provider.geocode(address_text)
        return self.cache[key]


def build_geocoder(settings: Settings) -> Geocoder:
    if settings.geocoding_provider == "nominatim":
        return CachedGeocoder(NominatimGeocoder(settings.nominatim_user_agent))
    return CachedGeocoder(DemoGeocoder())
