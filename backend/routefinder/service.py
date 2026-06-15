"""Route search orchestration."""

from __future__ import annotations

import json
import time
import uuid
from typing import Any

from .config import Settings
from .generation import RouteGenerator
from .geocoding import Geocoder
from .models import ElevationPreference, GreenwayPreference, RouteSearchRequest, RouteType, SearchError
from .network import NetworkLoader
from .scoring import RouteScorer


class RouteSearchService:
    def __init__(self, settings: Settings, geocoder: Geocoder, network_loader: NetworkLoader) -> None:
        self.settings = settings
        self.geocoder = geocoder
        self.network_loader = network_loader
        self.generator = RouteGenerator(settings)
        self.scorer = RouteScorer(settings)

    def defaults(self) -> dict[str, Any]:
        return {
            "searchRadiusMeters": self.settings.default_search_radius_meters,
            "minOneWayDistanceMeters": self.settings.default_min_one_way_meters,
            "resultLimit": self.settings.default_result_limit,
            "routeType": RouteType.ANY.value,
            "greenwayPreference": GreenwayPreference.PREFER.value,
            "avoidMajorRoads": True,
            "elevationPreference": ElevationPreference.FLATTER.value,
        }

    def search(self, payload: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
        request_id = str(uuid.uuid4())
        started_at = time.monotonic()
        request = self._parse_request(payload)

        geocode_started = time.monotonic()
        geocode = self.geocoder.geocode(request.address_text)
        geocode_ms = self._elapsed_ms(geocode_started)

        network_started = time.monotonic()
        graph = self.network_loader.load(geocode.coordinate, request.search_radius_meters)
        network_ms = self._elapsed_ms(network_started)

        generation_started = time.monotonic()
        candidates, generation_stats = self.generator.generate(graph, request, geocode.coordinate)
        generation_ms = self._elapsed_ms(generation_started)

        scoring_started = time.monotonic()
        scored = self.scorer.score(candidates, request)
        scoring_ms = self._elapsed_ms(scoring_started)

        if not scored:
            raise SearchError(
                "NO_ROUTES_MATCHED",
                "No routes matched those filters.",
                404,
                (
                    "Reduce the minimum distance.",
                    "Expand the search radius.",
                    "Switch greenways from require to prefer.",
                    "Allow out-and-back routes.",
                ),
            )

        timings = {
            "requestId": request_id,
            "geocodingMs": geocode_ms,
            "networkLoadingMs": network_ms,
            "candidateGenerationMs": generation_ms,
            "scoringMs": scoring_ms,
            "totalMs": self._elapsed_ms(started_at),
            "graphNodes": len(graph.nodes),
            "graphEdges": len(graph.edges),
            "candidateExpansions": generation_stats.expansions,
            "candidateCount": generation_stats.generated,
            "returnedCount": len(scored),
        }

        response = {
            "requestId": request_id,
            "query": {
                "addressText": geocode.display_name,
                "latitude": round(geocode.coordinate.latitude, 7),
                "longitude": round(geocode.coordinate.longitude, 7),
                "provider": geocode.provider,
                "confidence": geocode.confidence,
            },
            "routes": [route.to_dict() for route in scored],
            "warnings": list(geocode.warnings) + graph.warnings,
            "metrics": timings,
        }
        return response, timings

    def _parse_request(self, payload: dict[str, Any]) -> RouteSearchRequest:
        if not isinstance(payload, dict):
            raise SearchError("INVALID_REQUEST", "Request body must be a JSON object.", 422)
        address_text = str(payload.get("addressText", "")).strip()
        if not address_text:
            raise SearchError("INVALID_ADDRESS", "Enter an address or place name.", 422)

        radius = self._bounded_int(
            payload,
            "searchRadiusMeters",
            self.settings.default_search_radius_meters,
            minimum=400,
            maximum=self.settings.max_search_radius_meters,
        )
        result_limit = self._bounded_int(
            payload,
            "resultLimit",
            self.settings.default_result_limit,
            minimum=1,
            maximum=self.settings.max_result_limit,
        )
        min_one_way = self._bounded_int(
            payload,
            "minOneWayDistanceMeters",
            self.settings.default_min_one_way_meters,
            minimum=200,
            maximum=max(radius * 2, self.settings.default_min_one_way_meters),
        )
        target_total = self._optional_int(payload.get("targetTotalDistanceMeters"))
        max_total = self._optional_int(payload.get("maxTotalDistanceMeters"))

        return RouteSearchRequest(
            address_text=address_text,
            search_radius_meters=radius,
            route_type=self._enum(RouteType, payload.get("routeType", RouteType.ANY.value), "routeType"),
            min_one_way_distance_meters=min_one_way,
            target_total_distance_meters=target_total,
            max_total_distance_meters=max_total,
            greenway_preference=self._enum(
                GreenwayPreference,
                payload.get("greenwayPreference", GreenwayPreference.PREFER.value),
                "greenwayPreference",
            ),
            avoid_major_roads=bool(payload.get("avoidMajorRoads", True)),
            elevation_preference=self._enum(
                ElevationPreference,
                payload.get("elevationPreference", ElevationPreference.FLATTER.value),
                "elevationPreference",
            ),
            result_limit=result_limit,
        )

    @staticmethod
    def _bounded_int(payload: dict[str, Any], field: str, default: int, minimum: int, maximum: int) -> int:
        value = payload.get(field, default)
        try:
            number = int(value)
        except (TypeError, ValueError) as exc:
            raise SearchError("INVALID_REQUEST", f"{field} must be a number.", 422) from exc
        if number < minimum or number > maximum:
            raise SearchError("INVALID_REQUEST", f"{field} must be between {minimum} and {maximum}.", 422)
        return number

    @staticmethod
    def _optional_int(value: Any) -> int | None:
        if value in (None, ""):
            return None
        try:
            parsed = int(value)
        except (TypeError, ValueError) as exc:
            raise SearchError("INVALID_REQUEST", "Distance fields must be numbers.", 422) from exc
        return parsed if parsed > 0 else None

    @staticmethod
    def _enum(enum_class: Any, value: Any, field: str) -> Any:
        try:
            return enum_class(str(value))
        except ValueError as exc:
            valid = ", ".join(item.value for item in enum_class)
            raise SearchError("INVALID_REQUEST", f"{field} must be one of: {valid}.", 422) from exc

    @staticmethod
    def _elapsed_ms(started_at: float) -> int:
        return round((time.monotonic() - started_at) * 1000)


def safe_log(event: str, fields: dict[str, Any]) -> str:
    redacted = dict(fields)
    if "latitude" in redacted:
        redacted["latitude"] = round(float(redacted["latitude"]), 2)
    if "longitude" in redacted:
        redacted["longitude"] = round(float(redacted["longitude"]), 2)
    redacted["event"] = event
    return json.dumps(redacted, sort_keys=True)
