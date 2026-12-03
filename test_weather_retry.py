
import json
import unittest
from unittest.mock import Mock, patch
# from urllib.error import HTTPError
from urllib.error import HTTPError, URLError
from app.tools.weather import make_api_request


class TestWeatherRetry(unittest.TestCase):

    @patch("app.tools.weather.time.sleep")
    @patch("app.tools.weather.urlopen")
    def test_retries_after_temporary_server_error(
        self, mock_urlopen, mock_sleep
    ):
        # Simulate a successful API response.
        successful_response = Mock()
        successful_response.__enter__ = Mock(return_value=successful_response)
        successful_response.__exit__ = Mock(return_value=False)
        successful_response.read.return_value = json.dumps({
            "status": "success"
        }).encode("utf-8")

        # First request fails with HTTP 503.
        temporary_error = HTTPError(
            url="https://example.com/weather",
            code=503,
            msg="Service Unavailable",
            hdrs=None,
            fp=None,
        )

        # First call fails; second call succeeds.
        mock_urlopen.side_effect = [
            temporary_error,
            successful_response,
        ]

        result = make_api_request("https://example.com/weather")

        self.assertEqual(result, {"status": "success"})
        self.assertEqual(mock_urlopen.call_count, 2)
        mock_sleep.assert_called_once_with(1)

    @patch("app.tools.weather.time.sleep")
    @patch("app.tools.weather.urlopen")
    def test_does_not_retry_permanent_http_error(
        self, mock_urlopen, mock_sleep
    ):
        # Simulate invalid credentials.
        mock_urlopen.side_effect = HTTPError(
            url="https://example.com/weather",
            code=401,
            msg="Unauthorized",
            hdrs=None,
            fp=None,
        )

        with self.assertRaisesRegex(
            RuntimeError, "HTTP error 401"
        ):
            make_api_request("https://example.com/weather")

        # A permanent error should not trigger retries.
        self.assertEqual(mock_urlopen.call_count, 1)
        mock_sleep.assert_not_called()

    @patch("app.tools.weather.time.sleep")
    @patch("app.tools.weather.urlopen")
    def test_retries_after_network_error(
        self, mock_urlopen, mock_sleep
    ):
        successful_response = Mock()
        successful_response.__enter__ = Mock(return_value=successful_response)
        successful_response.__exit__ = Mock(return_value=False)
        successful_response.read.return_value = json.dumps({
            "status": "success"
        }).encode("utf-8")

        mock_urlopen.side_effect = [
            URLError("Connection timed out"),
            successful_response,
        ]

        result = make_api_request("https://example.com/weather")

        self.assertEqual(result, {"status": "success"})
        self.assertEqual(mock_urlopen.call_count, 2)
        mock_sleep.assert_called_once_with(1)

    @patch("app.tools.weather.time.sleep")
    @patch("app.tools.weather.urlopen")
    def test_stops_after_all_retry_attempts_fail(
        self, mock_urlopen, mock_sleep
    ):
        mock_urlopen.side_effect = URLError("Connection timed out")

        with self.assertRaisesRegex(
            RuntimeError, "network error"
        ):
            make_api_request("https://example.com/weather")

        self.assertEqual(mock_urlopen.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)
        mock_sleep.assert_any_call(1)
        mock_sleep.assert_any_call(2)


if __name__ == "__main__":
    unittest.main()
