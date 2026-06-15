"""Runtime configuration for the route finder."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer") from exc


def _float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    try:
        return float(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be a number") from exc


@dataclass(frozen=True)
class ScoreWeights:
    distance_fit: float
    no_cutback: float
    greenway_trail: float
    road_safety: float
    simplicity: float
    elevation: float
    start_proximity: float

    @property
    def total(self) -> float:
        return (
            self.distance_fit
            + self.no_cutback
            + self.greenway_trail
            + self.road_safety
            + self.simplicity
            + self.elevation
            + self.start_proximity
        )


@dataclass(frozen=True)
class Settings:
    app_env: str
    app_version: str
    port: int
    allowed_origins: tuple[str, ...]
    geocoding_provider: str
    nominatim_user_agent: str
    network_provider: str
    overpass_url: str
    default_search_radius_meters: int
    max_search_radius_meters: int
    default_min_one_way_meters: int
    default_result_limit: int
    max_result_limit: int
    max_graph_nodes: int
    max_graph_edges: int
    max_route_expansions: int
    max_candidates: int
    max_request_seconds: float
    score_weights: ScoreWeights

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"


def load_settings() -> Settings:
    weights = ScoreWeights(
        distance_fit=_float("SCORE_DISTANCE_FIT_WEIGHT", 25),
        no_cutback=_float("SCORE_NO_CUTBACK_WEIGHT", 20),
        greenway_trail=_float("SCORE_GREENWAY_TRAIL_WEIGHT", 20),
        road_safety=_float("SCORE_ROAD_SAFETY_WEIGHT", 15),
        simplicity=_float("SCORE_SIMPLICITY_WEIGHT", 10),
        elevation=_float("SCORE_ELEVATION_WEIGHT", 5),
        start_proximity=_float("SCORE_START_PROXIMITY_WEIGHT", 5),
    )
    if weights.total <= 0:
        raise ValueError("scoring weights must have a positive total")

    allowed_origins = tuple(
        origin.strip()
        for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:8000").split(",")
        if origin.strip()
    )

    settings = Settings(
        app_env=os.getenv("APP_ENV", "development"),
        app_version=os.getenv("APP_VERSION", "0.1.0"),
        port=_int("PORT", 8000),
        allowed_origins=allowed_origins,
        geocoding_provider=os.getenv("GEOCODING_PROVIDER", "demo").lower(),
        nominatim_user_agent=os.getenv("NOMINATIM_USER_AGENT", "running-route-finder/0.1.0"),
        network_provider=os.getenv("NETWORK_PROVIDER", "demo").lower(),
        overpass_url=os.getenv("OVERPASS_URL", "https://overpass-api.de/api/interpreter"),
        default_search_radius_meters=_int("DEFAULT_SEARCH_RADIUS_METERS", 3200),
        max_search_radius_meters=_int("MAX_SEARCH_RADIUS_METERS", 8000),
        default_min_one_way_meters=_int("DEFAULT_MIN_ONE_WAY_METERS", 1609),
        default_result_limit=_int("DEFAULT_RESULT_LIMIT", 10),
        max_result_limit=_int("MAX_RESULT_LIMIT", 20),
        max_graph_nodes=_int("MAX_GRAPH_NODES", 225),
        max_graph_edges=_int("MAX_GRAPH_EDGES", 520),
        max_route_expansions=_int("MAX_ROUTE_EXPANSIONS", 5500),
        max_candidates=_int("MAX_CANDIDATES", 160),
        max_request_seconds=_float("MAX_REQUEST_SECONDS", 9),
        score_weights=weights,
    )

    if settings.default_result_limit > settings.max_result_limit:
        raise ValueError("DEFAULT_RESULT_LIMIT cannot exceed MAX_RESULT_LIMIT")
    if settings.default_search_radius_meters > settings.max_search_radius_meters:
        raise ValueError("DEFAULT_SEARCH_RADIUS_METERS cannot exceed MAX_SEARCH_RADIUS_METERS")
    return settings
