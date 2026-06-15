"""Small geospatial helpers."""

from __future__ import annotations

import math

from .models import Coordinate

EARTH_RADIUS_METERS = 6_371_000
METERS_PER_MILE = 1609.344


def meters_to_miles(meters: float) -> float:
    return meters / METERS_PER_MILE


def miles_to_meters(miles: float) -> float:
    return miles * METERS_PER_MILE


def distance_meters(a: Coordinate, b: Coordinate) -> float:
    lat1 = math.radians(a.latitude)
    lat2 = math.radians(b.latitude)
    dlat = math.radians(b.latitude - a.latitude)
    dlon = math.radians(b.longitude - a.longitude)
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_METERS * math.asin(math.sqrt(h))


def offset_coordinate(origin: Coordinate, east_meters: float, north_meters: float) -> Coordinate:
    dlat = north_meters / 111_320
    lng_scale = 111_320 * math.cos(math.radians(origin.latitude))
    if abs(lng_scale) < 1:
        lng_scale = 1
    dlng = east_meters / lng_scale
    return Coordinate(origin.latitude + dlat, origin.longitude + dlng)


def line_distance(points: list[Coordinate]) -> float:
    return sum(distance_meters(points[index - 1], points[index]) for index in range(1, len(points)))


def bearing_degrees(a: Coordinate, b: Coordinate) -> float:
    lat1 = math.radians(a.latitude)
    lat2 = math.radians(b.latitude)
    dlon = math.radians(b.longitude - a.longitude)
    y = math.sin(dlon) * math.cos(lat2)
    x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
    return (math.degrees(math.atan2(y, x)) + 360) % 360


def turn_count(points: list[Coordinate]) -> int:
    if len(points) < 3:
        return 0
    turns = 0
    previous = bearing_degrees(points[0], points[1])
    for index in range(2, len(points)):
        current = bearing_degrees(points[index - 1], points[index])
        delta = abs(current - previous)
        delta = min(delta, 360 - delta)
        if delta > 35:
            turns += 1
        previous = current
    return turns


def as_geojson_line(points: list[Coordinate]) -> dict[str, object]:
    return {
        "type": "LineString",
        "coordinates": [[round(point.longitude, 7), round(point.latitude, 7)] for point in points],
    }
