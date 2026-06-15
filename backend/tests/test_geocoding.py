import unittest

from backend.routefinder.geocoding import DemoGeocoder
from backend.routefinder.models import SearchError


class DemoGeocoderTests(unittest.TestCase):
    def test_known_place_geocodes(self):
        result = DemoGeocoder().geocode("Freedom Park, Charlotte, NC")
        self.assertEqual(result.provider, "demo")
        self.assertGreater(result.confidence, 0.9)

    def test_empty_address_fails(self):
        with self.assertRaises(SearchError) as ctx:
            DemoGeocoder().geocode(" ")
        self.assertEqual(ctx.exception.code, "INVALID_ADDRESS")

    def test_unknown_place_is_deterministic(self):
        geocoder = DemoGeocoder()
        first = geocoder.geocode("123 Test Street")
        second = geocoder.geocode("123 Test Street")
        self.assertEqual(first.coordinate, second.coordinate)
        self.assertTrue(first.warnings)


if __name__ == "__main__":
    unittest.main()
