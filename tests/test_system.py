"""
Automated Test Suite for AgriBot Agro-DSS System
Verifies agronomic rules, weather processing, crop profiles, and advisory outputs.
"""

import sys
import unittest
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.services.weather import get_mock_weather_dataset
from backend.services.agronomy import evaluate_agro_advisory, CROPS_DATABASE


class TestAgriBotSystem(unittest.TestCase):

    def setUp(self):
        self.mock_weather = get_mock_weather_dataset("Vinukonda")

    def test_weather_dataset_structure(self):
        self.assertIn("current", self.mock_weather)
        self.assertIn("daily_forecast", self.mock_weather)
        self.assertEqual(len(self.mock_weather["daily_forecast"]), 7)
        curr = self.mock_weather["current"]
        self.assertEqual(curr["name"], "Vinukonda")
        self.assertGreater(curr["humidity"], 0)

    def test_agronomy_rule_evaluation_screenshot_8_match(self):
        """Verify the output strictly matches Screenshot 8 requirements."""
        advisory = evaluate_agro_advisory(
            crop_name="Rice",
            stage="Tillering",
            soil_type="Clay Loam",
            weather_summary=self.mock_weather["current"],
            forecast_list=self.mock_weather["raw_forecast"]
        )

        risk = advisory["weather_risk_assessment"]
        self.assertEqual(risk["title"], "Rainfall expected")
        self.assertEqual(risk["badge"], "Illustrative forecast condition")
        self.assertEqual(risk["icon"], "🌧️")

        bullets = advisory["agribot_advisory"]
        self.assertEqual(len(bullets), 3)
        self.assertEqual(bullets[0], "Review the irrigation schedule.")
        self.assertEqual(bullets[1], "Check field drainage.")
        self.assertEqual(bullets[2], "Avoid scheduling weather-sensitive activities during unsuitable conditions.")

        # Check submodules
        mods = advisory["advisory_modules"]
        self.assertEqual(mods["irrigation"]["status"], "Postpone Irrigation")
        self.assertIn("fertilizer", mods)
        self.assertIn("spraying", mods)
        self.assertIn("sowing", mods)

    def test_crops_database_completeness(self):
        essential_crops = ["Rice", "Wheat", "Cotton", "Maize", "Mustard", "Bajra"]
        for crop in essential_crops:
            self.assertIn(crop, CROPS_DATABASE)
            info = CROPS_DATABASE[crop]
            self.assertIn("fertilizer_plan", info)
            self.assertIn("sowing_temp_range", info)


if __name__ == "__main__":
    unittest.main()
