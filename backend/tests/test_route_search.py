import unittest

from backend.routefinder.config import load_settings
from backend.routefinder.geocoding import build_geocoder
from backend.routefinder.models import SearchError
from backend.routefinder.network import build_network_loader
from backend.routefinder.service import RouteSearchService


class RouteSearchTests(unittest.TestCase):
    def setUp(self):
        settings = load_settings()
        self.service = RouteSearchService(settings, build_geocoder(settings), build_network_loader(settings))

    def test_search_returns_ranked_routes(self):
        response, timings = self.service.search(
            {
                "addressText": "Freedom Park, Charlotte, NC",
                "searchRadiusMeters": 3200,
                "routeType": "any",
                "minOneWayDistanceMeters": 1200,
                "targetTotalDistanceMeters": 4200,
                "greenwayPreference": "prefer",
                "avoidMajorRoads": True,
                "elevationPreference": "flatter",
                "resultLimit": 5,
            }
        )
        self.assertGreaterEqual(len(response["routes"]), 1)
        self.assertLessEqual(len(response["routes"]), 5)
        self.assertIn("geometry", response["routes"][0])
        self.assertIn("scoreBreakdown", response["routes"][0])
        self.assertGreater(timings["candidateCount"], 0)

    def test_invalid_route_type_fails(self):
        with self.assertRaises(SearchError) as ctx:
            self.service.search({"addressText": "Freedom Park", "routeType": "sideways"})
        self.assertEqual(ctx.exception.code, "INVALID_REQUEST")

    def test_strict_greenway_can_still_find_route(self):
        response, _ = self.service.search(
            {
                "addressText": "Little Sugar Creek Greenway, Charlotte, NC",
                "routeType": "out_and_back",
                "minOneWayDistanceMeters": 800,
                "targetTotalDistanceMeters": 2500,
                "greenwayPreference": "require",
                "avoidMajorRoads": True,
                "resultLimit": 3,
            }
        )
        self.assertTrue(all(route["greenwayPercent"] >= 50 or route["trailPathPercent"] >= 50 for route in response["routes"]))


if __name__ == "__main__":
    unittest.main()
