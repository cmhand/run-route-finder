"""Route filtering, scoring, and explanations."""

from __future__ import annotations

from .config import Settings
from .geo import meters_to_miles
from .models import GreenwayPreference, RouteCandidate, RouteSearchRequest, RouteType, ScoreBreakdown


class RouteScorer:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def score(self, candidates: list[RouteCandidate], request: RouteSearchRequest) -> list[RouteCandidate]:
        scored: list[RouteCandidate] = []
        for candidate in candidates:
            if not self._passes_hard_filters(candidate, request):
                continue
            breakdown = self._breakdown(candidate, request)
            candidate.score_breakdown = breakdown
            candidate.score = self._weighted_total(breakdown)
            scored.append(candidate)
        scored.sort(key=lambda route: route.score, reverse=True)
        return scored[: request.result_limit]

    def _passes_hard_filters(self, candidate: RouteCandidate, request: RouteSearchRequest) -> bool:
        if request.route_type != RouteType.ANY and candidate.type != request.route_type:
            return False
        if candidate.type != RouteType.LOOP and candidate.one_way_distance_meters < request.min_one_way_distance_meters:
            return False
        if candidate.type == RouteType.LOOP and candidate.total_distance_meters < request.min_one_way_distance_meters:
            return False
        if request.max_total_distance_meters and candidate.total_distance_meters > request.max_total_distance_meters:
            return False
        if request.greenway_preference == GreenwayPreference.REQUIRE and max(candidate.greenway_percent, candidate.trail_path_percent) < 50:
            return False
        if request.avoid_major_roads and candidate.major_road_percent > 8:
            return False
        return True

    def _breakdown(self, candidate: RouteCandidate, request: RouteSearchRequest) -> ScoreBreakdown:
        target = request.target_total_distance_meters or (
            request.min_one_way_distance_meters * 2 if candidate.type == RouteType.OUT_AND_BACK else request.min_one_way_distance_meters
        )
        distance_gap = abs(candidate.total_distance_meters - target)
        distance_fit = max(0, 100 - (distance_gap / max(target, 1) * 100))
        no_cutback = max(0, 100 - candidate.cutback_penalty - candidate.repeated_edge_count * 20)
        greenway_base = max(candidate.greenway_percent, candidate.trail_path_percent)
        if request.greenway_preference == GreenwayPreference.OFF:
            greenway = 70 + min(30, greenway_base * 0.3)
        else:
            greenway = min(100, greenway_base * 1.25)
        road_safety = max(0, 100 - candidate.major_road_percent * 5)
        simplicity = max(0, 100 - candidate.turn_count * 8)
        if candidate.elevation_gain_meters is None:
            elevation = 65
        elif request.elevation_preference.value == "flatter":
            elevation = max(0, 100 - candidate.elevation_gain_meters * 2.2)
        else:
            elevation = 85
        start_proximity = max(0, 100 - candidate.start_proximity_meters / 6)

        explanation = self._explain(candidate, request)
        return ScoreBreakdown(
            distance_fit_score=distance_fit,
            no_cutback_score=no_cutback,
            greenway_trail_score=greenway,
            road_safety_proxy_score=road_safety,
            simplicity_score=simplicity,
            elevation_score=elevation,
            start_proximity_score=start_proximity,
            explanation=explanation,
        )

    def _weighted_total(self, breakdown: ScoreBreakdown) -> float:
        weights = self.settings.score_weights
        total = (
            breakdown.distance_fit_score * weights.distance_fit
            + breakdown.no_cutback_score * weights.no_cutback
            + breakdown.greenway_trail_score * weights.greenway_trail
            + breakdown.road_safety_proxy_score * weights.road_safety
            + breakdown.simplicity_score * weights.simplicity
            + breakdown.elevation_score * weights.elevation
            + breakdown.start_proximity_score * weights.start_proximity
        )
        return total / weights.total

    @staticmethod
    def _explain(candidate: RouteCandidate, request: RouteSearchRequest) -> list[str]:
        explanation = [
            f"{meters_to_miles(candidate.outbound_distance_meters):.1f} mi outbound without repeated segments.",
        ]
        if candidate.type == RouteType.OUT_AND_BACK:
            explanation.append(f"{meters_to_miles(candidate.total_distance_meters):.1f} mi there-and-back.")
        elif candidate.type == RouteType.LOOP:
            explanation.append(f"{meters_to_miles(candidate.total_distance_meters):.1f} mi loop.")
        if max(candidate.greenway_percent, candidate.trail_path_percent) >= 20:
            explanation.append(f"{round(max(candidate.greenway_percent, candidate.trail_path_percent))}% greenway/path.")
        if candidate.major_road_percent <= 1:
            explanation.append("Avoids major roads.")
        elif not request.avoid_major_roads:
            explanation.append(f"{round(candidate.major_road_percent)}% major-road exposure.")
        if candidate.elevation_gain_meters is not None and candidate.elevation_gain_meters < 30:
            explanation.append("Low elevation gain.")
        if candidate.start_proximity_meters <= 400:
            explanation.append(f"Starts {meters_to_miles(candidate.start_proximity_meters):.1f} mi from the searched location.")
        return explanation[:5]
