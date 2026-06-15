import unittest

from backend.routefinder.config import load_settings
from backend.routefinder.generation import RouteGenerator
from backend.routefinder.geocoding import DemoGeocoder
from backend.routefinder.models import GreenwayPreference, RouteSearchRequest, RouteType, ElevationPreference
from backend.routefinder.network import DemoNetworkLoader
from backend.routefinder.scoring import RouteScorer


class ScoringTests(unittest.TestCase):
    def test_scoring_adds_explanations(self):
        settings = load_settings()
        geocode = DemoGeocoder().geocode("Freedom Park, Charlotte, NC")
        graph = DemoNetworkLoader(settings).load(geocode.coordinate, 3200)
        request = RouteSearchRequest(
            address_text="Freedom Park, Charlotte, NC",
            search_radius_meters=3200,
            route_type=RouteType.ANY,
            min_one_way_distance_meters=900,
            target_total_distance_meters=2600,
            max_total_distance_meters=None,
            greenway_preference=GreenwayPreference.PREFER,
            avoid_major_roads=True,
            elevation_preference=ElevationPreference.FLATTER,
            result_limit=5,
        )
        candidates, _ = RouteGenerator(settings).generate(graph, request, geocode.coordinate)
        scored = RouteScorer(settings).score(candidates, request)
        self.assertTrue(scored)
        self.assertGreater(scored[0].score, 0)
        self.assertTrue(scored[0].score_breakdown.explanation)


if __name__ == "__main__":
    unittest.main()
