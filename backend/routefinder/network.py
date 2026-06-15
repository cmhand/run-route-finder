"""Runnable network loading and generated graph provider."""

from __future__ import annotations

import hashlib
import json
import urllib.parse
import urllib.request
from dataclasses import dataclass, field

from .config import Settings
from .geo import distance_meters, offset_coordinate
from .models import Coordinate, SearchError


@dataclass(frozen=True)
class GraphNode:
    id: str
    coordinate: Coordinate


@dataclass(frozen=True)
class GraphEdge:
    id: str
    a: str
    b: str
    distance_meters: float
    road_class: str
    is_trail_path: bool
    is_greenway: bool
    is_major_road: bool
    is_private: bool
    estimated_crossings: int
    elevation_gain_meters: float | None
    name: str
    geometry: tuple[Coordinate, ...]


@dataclass
class RunnableGraph:
    center: Coordinate
    radius_meters: int
    nodes: dict[str, GraphNode]
    edges: dict[str, GraphEdge]
    adjacency: dict[str, list[GraphEdge]] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    source: str = "generated_demo_network"

    def __post_init__(self) -> None:
        if not self.adjacency:
            self.adjacency = {node_id: [] for node_id in self.nodes}
            for edge in self.edges.values():
                self.adjacency.setdefault(edge.a, []).append(edge)
                self.adjacency.setdefault(edge.b, []).append(edge)

    def other_node(self, edge: GraphEdge, node_id: str) -> str:
        return edge.b if edge.a == node_id else edge.a

    def nearest_nodes(self, coordinate: Coordinate, limit: int = 5, max_distance_meters: float = 700) -> list[tuple[str, float]]:
        scored = [
            (node_id, distance_meters(coordinate, node.coordinate))
            for node_id, node in self.nodes.items()
        ]
        scored.sort(key=lambda item: item[1])
        return [item for item in scored[:limit] if item[1] <= max_distance_meters]


class NetworkLoader:
    def load(self, center: Coordinate, radius_meters: int) -> RunnableGraph:
        raise NotImplementedError


class DemoNetworkLoader(NetworkLoader):
    """Creates a deterministic runnable grid with greenway, trail, park, and road edges."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.cache: dict[tuple[float, float, int], RunnableGraph] = {}

    def load(self, center: Coordinate, radius_meters: int) -> RunnableGraph:
        if radius_meters > self.settings.max_search_radius_meters:
            raise SearchError(
                "SEARCH_RADIUS_TOO_LARGE",
                f"Search radius must be {self.settings.max_search_radius_meters} meters or less.",
                422,
            )

        key = (round(center.latitude, 3), round(center.longitude, 3), radius_meters)
        if key not in self.cache:
            self.cache[key] = self._build_graph(center, radius_meters)
        return self.cache[key]

    def _build_graph(self, center: Coordinate, radius_meters: int) -> RunnableGraph:
        digest = hashlib.sha256(f"{center.latitude:.4f},{center.longitude:.4f}".encode("utf-8")).digest()
        spacing = 185
        half_grid = 5 if radius_meters >= 2500 else 4
        nodes: dict[str, GraphNode] = {}

        for x in range(-half_grid, half_grid + 1):
            for y in range(-half_grid, half_grid + 1):
                node_id = f"n{x}_{y}"
                jitter_east = ((digest[(x + half_grid) % len(digest)] % 9) - 4) * 3
                jitter_north = ((digest[(y + half_grid + 7) % len(digest)] % 9) - 4) * 3
                nodes[node_id] = GraphNode(
                    id=node_id,
                    coordinate=offset_coordinate(center, x * spacing + jitter_east, y * spacing + jitter_north),
                )

        edges: dict[str, GraphEdge] = {}

        def add_edge(a: str, b: str, road_class: str, name: str, crossings: int = 0) -> None:
            coord_a = nodes[a].coordinate
            coord_b = nodes[b].coordinate
            distance = distance_meters(coord_a, coord_b)
            is_greenway = road_class == "greenway"
            is_trail_path = road_class in {"greenway", "trail", "path", "park_path"}
            is_major = road_class in {"primary", "trunk"}
            edge_id = f"e{len(edges):03d}"
            pseudo_gain = None if len(edges) % 11 == 0 else round((len(edges) % 5) * 1.7 + (distance % 8), 1)
            edges[edge_id] = GraphEdge(
                id=edge_id,
                a=a,
                b=b,
                distance_meters=distance,
                road_class=road_class,
                is_trail_path=is_trail_path,
                is_greenway=is_greenway,
                is_major_road=is_major,
                is_private=False,
                estimated_crossings=crossings,
                elevation_gain_meters=pseudo_gain,
                name=name,
                geometry=(coord_a, coord_b),
            )

        for x in range(-half_grid, half_grid + 1):
            for y in range(-half_grid, half_grid + 1):
                node = f"n{x}_{y}"
                if x < half_grid:
                    road_class = "greenway" if y == 0 else "residential"
                    if abs(y) == 3:
                        road_class = "primary"
                    add_edge(node, f"n{x + 1}_{y}", road_class, "Creek Greenway" if road_class == "greenway" else "Neighborhood Street", 0 if road_class == "greenway" else 1)
                if y < half_grid:
                    road_class = "path" if x == -2 else "residential"
                    if abs(x) == 4:
                        road_class = "primary"
                    add_edge(node, f"n{x}_{y + 1}", road_class, "Park Connector" if road_class == "path" else "Residential Connector", 0 if road_class == "path" else 1)

        park_nodes = ["n1_1", "n2_1", "n2_2", "n1_2"]
        for index, node in enumerate(park_nodes):
            add_edge(node, park_nodes[(index + 1) % len(park_nodes)], "park_path", "Park Path Loop", 0)

        if len(nodes) > self.settings.max_graph_nodes or len(edges) > self.settings.max_graph_edges:
            raise SearchError(
                "NETWORK_TOO_LARGE",
                "The nearby network is too large for the current search limits. Try a smaller radius.",
                422,
            )

        return RunnableGraph(
            center=center,
            radius_meters=radius_meters,
            nodes=nodes,
            edges=edges,
            warnings=[
                "Using generated runnable network data. Connect live OSM loading before relying on real-world route quality."
            ],
        )


def build_network_loader(settings: Settings) -> NetworkLoader:
    if settings.network_provider == "overpass":
        return OverpassNetworkLoader(settings)
    return DemoNetworkLoader(settings)


class OverpassNetworkLoader(NetworkLoader):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.cache: dict[tuple[float, float, int], RunnableGraph] = {}

    def load(self, center: Coordinate, radius_meters: int) -> RunnableGraph:
        if radius_meters > self.settings.max_search_radius_meters:
            raise SearchError(
                "SEARCH_RADIUS_TOO_LARGE",
                f"Search radius must be {self.settings.max_search_radius_meters} meters or less.",
                422,
            )
        key = (round(center.latitude, 3), round(center.longitude, 3), radius_meters)
        if key not in self.cache:
            self.cache[key] = self._fetch_graph(center, radius_meters)
        return self.cache[key]

    def _fetch_graph(self, center: Coordinate, radius_meters: int) -> RunnableGraph:
        query = self._query(center, radius_meters)
        data = urllib.parse.urlencode({"data": query}).encode("utf-8")
        request = urllib.request.Request(
            self.settings.overpass_url,
            data=data,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": self.settings.nominatim_user_agent,
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=min(8, self.settings.max_request_seconds)) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            raise SearchError(
                "NETWORK_LOADING_FAILED",
                "OpenStreetMap network loading is unavailable. Try again later or switch NETWORK_PROVIDER to demo.",
                503,
            ) from exc
        return self._parse(center, radius_meters, payload)

    def _parse(self, center: Coordinate, radius_meters: int, payload: dict[str, object]) -> RunnableGraph:
        raw_elements = payload.get("elements", [])
        if not isinstance(raw_elements, list):
            raise SearchError("NETWORK_LOADING_FAILED", "OpenStreetMap returned an unexpected response.", 503)

        node_coords: dict[int, Coordinate] = {}
        ways: list[dict[str, object]] = []
        for element in raw_elements:
            if not isinstance(element, dict):
                continue
            if element.get("type") == "node":
                node_coords[int(element["id"])] = Coordinate(float(element["lat"]), float(element["lon"]))
            elif element.get("type") == "way":
                ways.append(element)

        nodes: dict[str, GraphNode] = {}
        edges: dict[str, GraphEdge] = {}

        def ensure_node(osm_node_id: int) -> str:
            node_id = f"osm_{osm_node_id}"
            if node_id not in nodes:
                nodes[node_id] = GraphNode(node_id, node_coords[osm_node_id])
            return node_id

        for way in ways:
            tags = way.get("tags", {})
            way_nodes = way.get("nodes", [])
            if not isinstance(tags, dict) or not isinstance(way_nodes, list):
                continue
            road_class = str(tags.get("highway", "path"))
            if self._is_restricted(tags) or road_class in {"motorway", "motorway_link"}:
                continue
            for first, second in zip(way_nodes, way_nodes[1:]):
                if first not in node_coords or second not in node_coords:
                    continue
                a = ensure_node(int(first))
                b = ensure_node(int(second))
                distance = distance_meters(nodes[a].coordinate, nodes[b].coordinate)
                if distance <= 0:
                    continue
                name = str(tags.get("name") or tags.get("ref") or road_class.replace("_", " ").title())
                edge_id = f"osm_e{len(edges):05d}"
                is_greenway = "greenway" in name.lower() or tags.get("route") in {"greenway", "hiking"}
                is_trail_path = road_class in {"footway", "path", "cycleway", "pedestrian", "track", "steps"} or is_greenway
                is_major = road_class in {"trunk", "primary", "secondary"}
                edges[edge_id] = GraphEdge(
                    id=edge_id,
                    a=a,
                    b=b,
                    distance_meters=distance,
                    road_class=road_class,
                    is_trail_path=is_trail_path,
                    is_greenway=is_greenway,
                    is_major_road=is_major,
                    is_private=False,
                    estimated_crossings=1 if is_major else 0,
                    elevation_gain_meters=None,
                    name=name,
                    geometry=(nodes[a].coordinate, nodes[b].coordinate),
                )
                if len(edges) > self.settings.max_graph_edges:
                    raise SearchError(
                        "NETWORK_TOO_LARGE",
                        "The OSM network is too large for the current search limits. Try a smaller radius.",
                        422,
                    )
            if len(nodes) > self.settings.max_graph_nodes:
                raise SearchError(
                    "NETWORK_TOO_LARGE",
                    "The OSM network is too large for the current search limits. Try a smaller radius.",
                    422,
                )

        if not nodes or not edges:
            raise SearchError(
                "NO_RUNNABLE_NETWORK",
                "No runnable OSM streets or paths were found near that location.",
                404,
                ("Try expanding the search radius.", "Try a nearby park, trail, or landmark."),
            )

        return RunnableGraph(
            center=center,
            radius_meters=radius_meters,
            nodes=nodes,
            edges=edges,
            warnings=[
                "Using live OpenStreetMap way data. Sidewalk, crossing, and elevation attributes may be incomplete."
            ],
            source="overpass_osm",
        )

    @staticmethod
    def _is_restricted(tags: dict[str, object]) -> bool:
        restricted_values = {"private", "no", "customers", "permit"}
        return str(tags.get("access", "")).lower() in restricted_values or str(tags.get("foot", "")).lower() in restricted_values

    @staticmethod
    def _query(center: Coordinate, radius_meters: int) -> str:
        return f"""
        [out:json][timeout:8];
        (
          way(around:{radius_meters},{center.latitude},{center.longitude})["highway"~"footway|path|cycleway|pedestrian|residential|living_street|service|track|tertiary|unclassified|steps|secondary|primary"];
        );
        out body;
        >;
        out skel qt;
        """
