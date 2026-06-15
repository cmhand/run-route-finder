import os
import unittest
from unittest.mock import patch

from backend.routefinder.config import load_settings


class ConfigTests(unittest.TestCase):
    def test_defaults_are_valid(self):
        settings = load_settings()
        self.assertGreater(settings.max_search_radius_meters, 0)
        self.assertGreater(settings.score_weights.total, 0)

    def test_invalid_weight_total_fails(self):
        env = {
            "SCORE_DISTANCE_FIT_WEIGHT": "0",
            "SCORE_NO_CUTBACK_WEIGHT": "0",
            "SCORE_GREENWAY_TRAIL_WEIGHT": "0",
            "SCORE_ROAD_SAFETY_WEIGHT": "0",
            "SCORE_SIMPLICITY_WEIGHT": "0",
            "SCORE_ELEVATION_WEIGHT": "0",
            "SCORE_START_PROXIMITY_WEIGHT": "0",
        }
        with patch.dict(os.environ, env, clear=False):
            with self.assertRaises(ValueError):
                load_settings()


if __name__ == "__main__":
    unittest.main()
