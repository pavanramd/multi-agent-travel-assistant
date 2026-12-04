
import unittest
from unittest.mock import patch

from app.services.travel_orchestrator import collect_travel_data


class TestTravelOrchestrator(unittest.TestCase):

    def setUp(self):
        self.arguments = (
            2,      # Number of travellers
            4000,   # Accommodation
            3000,   # Transport
            2000,   # Food
            1000,   # Activities
            "Mysuru",
        )

        self.budget_data = {
            "total_cost": 10000,
            "cost_per_person": 5000,
        }

        self.weather_data = {
            "location": {"name": "Mysuru"},
            "current_weather": {"temperature": 29.5},
        }

    @patch("app.services.travel_orchestrator.get_weather_forecast")
    @patch("app.services.travel_orchestrator.calculate_travel_budget")
    def test_both_tasks_succeed(self, mock_budget, mock_weather):
        mock_budget.return_value = self.budget_data
        mock_weather.return_value = self.weather_data

        result = collect_travel_data(*self.arguments)

        self.assertEqual(result["budget"]["status"], "success")
        self.assertEqual(result["weather"]["status"], "success")
        self.assertEqual(result["overall_status"], "complete")

    @patch("app.services.travel_orchestrator.get_weather_forecast")
    @patch("app.services.travel_orchestrator.calculate_travel_budget")
    def test_budget_fails_weather_succeeds(
        self, mock_budget, mock_weather
    ):
        mock_budget.side_effect = ValueError("Invalid budget input")
        mock_weather.return_value = self.weather_data

        result = collect_travel_data(*self.arguments)

        self.assertEqual(result["budget"]["status"], "failed")
        self.assertIsNone(result["budget"]["data"])
        self.assertEqual(
            result["budget"]["error"], "Invalid budget input"
        )

        self.assertEqual(result["weather"]["status"], "success")
        self.assertEqual(result["weather"]["data"], self.weather_data)
        self.assertEqual(result["overall_status"], "partial")
    @patch("app.services.travel_orchestrator.get_weather_forecast")
    @patch("app.services.travel_orchestrator.calculate_travel_budget")
    def test_weather_fails_budget_succeeds(
        self, mock_budget, mock_weather
    ):
        mock_budget.return_value = self.budget_data
        mock_weather.side_effect = RuntimeError("Weather API unavailable")

        result = collect_travel_data(*self.arguments)

        self.assertEqual(result["budget"]["status"], "success")
        self.assertEqual(result["budget"]["data"], self.budget_data)

        self.assertEqual(result["weather"]["status"], "failed")
        self.assertIsNone(result["weather"]["data"])
        self.assertEqual(
            result["weather"]["error"], "Weather API unavailable"
        )
        self.assertEqual(result["overall_status"], "partial")


    @patch("app.services.travel_orchestrator.get_weather_forecast")
    @patch("app.services.travel_orchestrator.calculate_travel_budget")
    def test_both_tasks_fail(self, mock_budget, mock_weather):
        mock_budget.side_effect = ValueError("Invalid budget input")
        mock_weather.side_effect = RuntimeError("Weather API unavailable")

        result = collect_travel_data(*self.arguments)

        self.assertEqual(result["budget"]["status"], "failed")
        self.assertEqual(result["weather"]["status"], "failed")

        self.assertIsNone(result["budget"]["data"])
        self.assertIsNone(result["weather"]["data"])
        self.assertEqual(result["overall_status"], "failed")


if __name__ == "__main__":
    unittest.main()
