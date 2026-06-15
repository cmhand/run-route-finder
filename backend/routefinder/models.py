"""Data contracts for route search."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class RouteType(str, Enum):
    ANY = "any"
    ONE_WAY = "one_way"
    OUT_AND_BACK = "out_and_back"
    LOOP = "loop"


class GreenwayPreference(str, Enum):
    OFF = "off"
    PREFER = "prefer"
    REQUIRE = "require"


class ElevationPreference(str, Enum):
    ANY = "any"
    FLATTER = "flatter"
    HILLS_OK = "hills_ok"


@dataclass(frozen=True)
class Coordinate:
    latitude: float
    longitude: float

    def to_public_dict(self) -> dict[str, float]:
        return {"latitude": self.latitude, "longitude": self.longitude}


@dataclass(frozen=True)
class GeocodeResult:
    address_text: str
    display_name: str
    coordinate: Coordinate
    confidence: float
    provider: str
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True)
class RouteSearchRequest:
    address_text: str
    search_radius_meters: int
    route_type: RouteType
    min_one_way_distance_meters: int
    target_total_distance_meters: int | None
    max_total_distance_meters: int | None
    greenway_preference: GreenwayPreference
    avoid_major_roads: bool
    elevation_preference: ElevationPreference
    result_limit: int


@dataclass
class ScoreBreakdown:
    distance_fit_score: float
    no_cutback_score: float
    greenway_trail_score: float
    road_safety_proxy_score: float
    simplicity_score: float
    elevation_score: float
    start_proximity_score: float
    explanation: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "distanceFitScore": round(self.distance_fit_score, 1),
            "noCutbackScore": round(self.no_cutback_score, 1),
            "greenwayTrailScore": round(self.greenway_trail_score, 1),
            "roadSafetyProxyScore": round(self.road_safety_proxy_score, 1),
            "simplicityScore": round(self.simplicity_score, 1),
            "elevationScore": round(self.elevation_score, 1),
            "startProximityScore": round(self.start_proximity_score, 1),
            "explanation": self.explanation,
        }


@dataclass
class RouteCandidate:
    id: str
    name: str
    type: RouteType
    geometry: dict[str, Any]
    start_coordinate: Coordinate
    end_coordinate: Coordinate
    edge_ids: tuple[str, ...]
    one_way_distance_meters: float
    total_distance_meters: float
    loop_distance_meters: float | None
    outbound_distance_meters: float
    return_distance_meters: float | None
    greenway_percent: float
    trail_path_percent: float
    major_road_percent: float
    elevation_gain_meters: float | None
    estimated_crossings: int | None
    repeated_edge_count: int
    cutback_penalty: float
    turn_count: int
    start_proximity_meters: float
    score: float = 0
    score_breakdown: ScoreBreakdown | None = None
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type.value,
            "geometry": self.geometry,
            "startCoordinate": self.start_coordinate.to_public_dict(),
            "endCoordinate": self.end_coordinate.to_public_dict(),
            "oneWayDistanceMeters": round(self.one_way_distance_meters),
            "totalDistanceMeters": round(self.total_distance_meters),
            "loopDistanceMeters": None if self.loop_distance_meters is None else round(self.loop_distance_meters),
            "outboundDistanceMeters": round(self.outbound_distance_meters),
            "returnDistanceMeters": None if self.return_distance_meters is None else round(self.return_distance_meters),
            "greenwayPercent": round(self.greenway_percent),
            "trailPathPercent": round(self.trail_path_percent),
            "majorRoadPercent": round(self.major_road_percent),
            "elevationGainMeters": None if self.elevation_gain_meters is None else round(self.elevation_gain_meters),
            "estimatedCrossings": self.estimated_crossings,
            "repeatedEdgeCount": self.repeated_edge_count,
            "cutbackPenalty": round(self.cutback_penalty, 1),
            "turnCount": self.turn_count,
            "startProximityMeters": round(self.start_proximity_meters),
            "score": round(self.score),
            "scoreBreakdown": None if self.score_breakdown is None else self.score_breakdown.to_dict(),
            "explanation": [] if self.score_breakdown is None else self.score_breakdown.explanation,
            "warnings": self.warnings,
        }


@dataclass(frozen=True)
class SearchError(Exception):
    code: str
    message: str
    status: int = 400
    suggestions: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
