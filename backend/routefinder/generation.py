"""Candidate route generation."""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass

from .config import Settings
from .geo import as_geojson_line, distance_meters, turn_count
from .models import Coordinate, RouteCandidate, RouteSearchRequest, RouteType, SearchError
from .network import GraphEdge, RunnableGraph


@dataclass
class GenerationStats:
    expansions: int = 0
    generated: int = 0
    returned: int = 0


class RouteGenerator:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def generate(self, graph: RunnableGraph, request: RouteSearchRequest, query_coordinate: Coordinate) -> tuple[list[RouteCandidate], GenerationStats]:
        starts = graph.nearest_nodes(query_coordinate, limit=6)
        if not starts:
            raise SearchError(
                "NO_RUNNABLE_NETWORK",
                "No runnable streets or paths were found near that location.",
                404,
                ("Try expanding the search radius.",),
            )

        stats = GenerationStats()
        started_at = time.monotonic()
        one_way = self._generate_one_way(graph, request, starts, stats, started_at)
        candidates: list[RouteCandidate] = []

        if request.route_type in {RouteType.ANY, RouteType.ONE_WAY}:
            candidates.extend(one_way)
        if request.route_type in {RouteType.ANY, RouteType.OUT_AND_BACK}:
            candidates.extend(self._as_out_and_back(one_way))
        if request.route_type in {RouteType.ANY, RouteType.LOOP}:
            candidates.extend(self._generate_loops(graph, request, starts, stats, started_at))

        deduped = self._dedupe(candidates)
        stats.returned = len(deduped)
        return deduped, stats

    def _generate_one_way(
        self,
        graph: RunnableGraph,
        request: RouteSearchRequest,
        starts: list[tuple[str, float]],
        stats: GenerationStats,
        started_at: float,
    ) -> list[RouteCandidate]:
        max_outbound = min(
            request.max_total_distance_meters or request.target_total_distance_meters or request.search_radius_meters,
            request.search_radius_meters * 1.3,
        )
        max_outbound = max(max_outbound, request.min_one_way_distance_meters * 1.15)
        candidates: list[RouteCandidate] = []

        for start_id, start_distance in starts:
            stack: list[tuple[str, tuple[str, ...], float, list[Coordinate]]] = [
                (start_id, tuple(), 0, [graph.nodes[start_id].coordinate])
            ]
            while stack:
                self._guard(stats, candidates, started_at)
                node_id, edge_ids, current_distance, points = stack.pop()
                stats.expansions += 1

                if current_distance >= request.min_one_way_distance_meters:
                    candidates.append(
                        self._build_candidate(
                            graph=graph,
                            route_type=RouteType.ONE_WAY,
                            edge_ids=edge_ids,
                            points=points,
                            one_way_distance=current_distance,
                            total_distance=current_distance,
                            start_proximity=start_distance,
                        )
                    )
                    stats.generated += 1
                    if len(candidates) >= self.settings.max_candidates:
                        return candidates

                for edge in sorted(graph.adjacency.get(node_id, []), key=self._edge_sort_key):
                    if edge.id in edge_ids:
                        continue
                    if edge.is_private:
                        continue
                    if request.avoid_major_roads and edge.is_major_road:
                        continue
                    next_distance = current_distance + edge.distance_meters
                    if next_distance > max_outbound:
                        continue
                    next_node = graph.other_node(edge, node_id)
                    next_point = graph.nodes[next_node].coordinate
                    stack.append((next_node, edge_ids + (edge.id,), next_distance, points + [next_point]))

        return candidates

    def _as_out_and_back(self, one_way: list[RouteCandidate]) -> list[RouteCandidate]:
        routes: list[RouteCandidate] = []
        for route in one_way:
            route_id = self._route_id(RouteType.OUT_AND_BACK, route.edge_ids)
            routes.append(
                RouteCandidate(
                    id=route_id,
                    name=route.name.replace("One-Way Segment", "Out-and-Back"),
                    type=RouteType.OUT_AND_BACK,
                    geometry=route.geometry,
                    start_coordinate=route.start_coordinate,
                    end_coordinate=route.end_coordinate,
                    edge_ids=route.edge_ids,
                    one_way_distance_meters=route.one_way_distance_meters,
                    total_distance_meters=route.one_way_distance_meters * 2,
                    loop_distance_meters=None,
                    outbound_distance_meters=route.outbound_distance_meters,
                    return_distance_meters=route.outbound_distance_meters,
                    greenway_percent=route.greenway_percent,
                    trail_path_percent=route.trail_path_percent,
                    major_road_percent=route.major_road_percent,
                    elevation_gain_meters=None if route.elevation_gain_meters is None else route.elevation_gain_meters * 2,
                    estimated_crossings=None if route.estimated_crossings is None else route.estimated_crossings * 2,
                    repeated_edge_count=0,
                    cutback_penalty=0,
                    turn_count=route.turn_count,
                    start_proximity_meters=route.start_proximity_meters,
                    warnings=list(route.warnings),
                )
            )
        return routes

    def _generate_loops(
        self,
        graph: RunnableGraph,
        request: RouteSearchRequest,
        starts: list[tuple[str, float]],
        stats: GenerationStats,
        started_at: float,
    ) -> list[RouteCandidate]:
        target = request.target_total_distance_meters or max(request.min_one_way_distance_meters * 2, 3200)
        max_total = request.max_total_distance_meters or target * 1.35
        min_total = max(900, target * 0.65)
        candidates: list[RouteCandidate] = []

        for start_id, start_distance in starts[:3]:
            stack: list[tuple[str, tuple[str, ...], float, list[Coordinate]]] = [
                (start_id, tuple(), 0, [graph.nodes[start_id].coordinate])
            ]
            while stack:
                self._guard(stats, candidates, started_at)
                node_id, edge_ids, current_distance, points = stack.pop()
                stats.expansions += 1
                if current_distance > max_total:
                    continue

                for edge in sorted(graph.adjacency.get(node_id, []), key=self._edge_sort_key):
                    if edge.id in edge_ids or edge.is_private or (request.avoid_major_roads and edge.is_major_road):
                        continue
                    next_node = graph.other_node(edge, node_id)
                    next_distance = current_distance + edge.distance_meters
                    next_point = graph.nodes[next_node].coordinate
                    if next_node == start_id and len(edge_ids) >= 4 and min_total <= next_distance <= max_total:
                        loop_points = points + [next_point]
                        candidates.append(
                            self._build_candidate(
                                graph=graph,
                                route_type=RouteType.LOOP,
                                edge_ids=edge_ids + (edge.id,),
                                points=loop_points,
                                one_way_distance=next_distance / 2,
                                total_distance=next_distance,
                                start_proximity=start_distance,
                            )
                        )
                        stats.generated += 1
                        if len(candidates) >= max(12, self.settings.max_candidates // 4):
                            return candidates
                    elif next_node not in {start_id} and next_distance < max_total:
                        stack.append((next_node, edge_ids + (edge.id,), next_distance, points + [next_point]))

        return candidates

    def _build_candidate(
        self,
        graph: RunnableGraph,
        route_type: RouteType,
        edge_ids: tuple[str, ...],
        points: list[Coordinate],
        one_way_distance: float,
        total_distance: float,
        start_proximity: float,
    ) -> RouteCandidate:
        edges = [graph.edges[edge_id] for edge_id in edge_ids]
        repeated = len(edge_ids) - len(set(edge_ids))
        trail_distance = sum(edge.distance_meters for edge in edges if edge.is_trail_path)
        greenway_distance = sum(edge.distance_meters for edge in edges if edge.is_greenway)
        major_distance = sum(edge.distance_meters for edge in edges if edge.is_major_road)
        known_elevation = [edge.elevation_gain_meters for edge in edges if edge.elevation_gain_meters is not None]
        elevation_gain = None if len(known_elevation) < max(1, len(edges) // 2) else sum(known_elevation)
        crossings = sum(edge.estimated_crossings for edge in edges)
        candidate_id = self._route_id(route_type, edge_ids)
        name = self._name(route_type, edges, total_distance)
        warnings = []
        if elevation_gain is None:
            warnings.append("Elevation is estimated from incomplete data.")

        return RouteCandidate(
            id=candidate_id,
            name=name,
            type=route_type,
            geometry=as_geojson_line(points),
            start_coordinate=points[0],
            end_coordinate=points[-1],
            edge_ids=edge_ids,
            one_way_distance_meters=one_way_distance,
            total_distance_meters=total_distance,
            loop_distance_meters=total_distance if route_type == RouteType.LOOP else None,
            outbound_distance_meters=one_way_distance,
            return_distance_meters=one_way_distance if route_type == RouteType.OUT_AND_BACK else None,
            greenway_percent=0 if total_distance <= 0 else greenway_distance / total_distance * 100,
            trail_path_percent=0 if total_distance <= 0 else trail_distance / total_distance * 100,
            major_road_percent=0 if total_distance <= 0 else major_distance / total_distance * 100,
            elevation_gain_meters=elevation_gain,
            estimated_crossings=crossings,
            repeated_edge_count=repeated,
            cutback_penalty=repeated * 25,
            turn_count=turn_count(points),
            start_proximity_meters=start_proximity,
            warnings=warnings,
        )

    def _dedupe(self, candidates: list[RouteCandidate]) -> list[RouteCandidate]:
        kept: list[RouteCandidate] = []
        for candidate in sorted(candidates, key=lambda route: (route.type.value, -route.greenway_percent, route.total_distance_meters)):
            edge_set = set(candidate.edge_ids)
            duplicate = False
            for existing in kept:
                existing_set = set(existing.edge_ids)
                overlap = len(edge_set & existing_set) / max(1, min(len(edge_set), len(existing_set)))
                endpoints_close = distance_meters(candidate.end_coordinate, existing.end_coordinate) < 160
                if overlap > 0.78 and endpoints_close and candidate.type == existing.type:
                    duplicate = True
                    break
            if not duplicate:
                kept.append(candidate)
        return kept

    def _guard(self, stats: GenerationStats, candidates: list[RouteCandidate], started_at: float) -> None:
        if stats.expansions > self.settings.max_route_expansions:
            raise SearchError(
                "ROUTE_GENERATION_TIMEOUT",
                "Route generation hit its search limit. Try a smaller radius or less restrictive filters.",
                504,
            )
        if len(candidates) > self.settings.max_candidates:
            raise SearchError(
                "ROUTE_GENERATION_CAPPED",
                "Route generation produced too many candidates. Try a smaller radius.",
                422,
            )
        if time.monotonic() - started_at > self.settings.max_request_seconds:
            raise SearchError(
                "ROUTE_GENERATION_TIMEOUT",
                "Route generation took too long. Try a smaller radius or simpler route type.",
                504,
            )

    @staticmethod
    def _edge_sort_key(edge: GraphEdge) -> tuple[int, int, float]:
        return (1 if edge.is_greenway else 0, 1 if edge.is_trail_path else 0, edge.distance_meters)

    @staticmethod
    def _route_id(route_type: RouteType, edge_ids: tuple[str, ...]) -> str:
        digest = hashlib.sha1(("|".join(edge_ids) + route_type.value).encode("utf-8")).hexdigest()[:10]
        return f"route_{digest}"

    @staticmethod
    def _name(route_type: RouteType, edges: list[GraphEdge], total_distance: float) -> str:
        if not edges:
            return "Nearby Route"
        greenway_names = [edge.name for edge in edges if edge.is_greenway]
        park_names = [edge.name for edge in edges if edge.road_class == "park_path"]
        base = greenway_names[0] if greenway_names else park_names[0] if park_names else edges[0].name
        suffix = {
            RouteType.ONE_WAY: "One-Way Segment",
            RouteType.OUT_AND_BACK: "Out-and-Back",
            RouteType.LOOP: "Loop",
            RouteType.ANY: "Route",
        }[route_type]
        miles = total_distance / 1609.344
        return f"{base} {miles:.1f} Mile {suffix}"
