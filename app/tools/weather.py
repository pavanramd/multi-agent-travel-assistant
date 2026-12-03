
import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from strands import tool



def make_api_request(url: str) -> dict:
    """Make an API request with limited retries and exponential backoff."""

    max_attempts = 3

    for attempt in range(max_attempts):
        try:
            request = Request(
                url,
                headers={"User-Agent": "MultiAgentTravelAssistant/1.0"}
            )

            with urlopen(request, timeout=15) as response:
                return json.loads(response.read().decode("utf-8"))

        except HTTPError as error:
            # Retry only temporary HTTP errors.
            retryable = error.code in (408, 429, 500, 502, 503, 504)

            if not retryable or attempt == max_attempts - 1:
                raise RuntimeError(
                    f"Weather API HTTP error {error.code}: {error.reason}"
                ) from error

        except (URLError, TimeoutError) as error:
            if attempt == max_attempts - 1:
                raise RuntimeError(
                    f"Weather API network error: {error}"
                ) from error

        except json.JSONDecodeError as error:
            raise RuntimeError(
                "Weather API returned invalid JSON."
            ) from error

        # Exponential backoff: 1 second, then 2 seconds.
        wait_seconds = 2 ** attempt
        print(
            f"Weather API request failed. "
            f"Retrying in {wait_seconds} seconds..."
        )
        time.sleep(wait_seconds)

    raise RuntimeError("Weather API request failed after all retries.")
    """Send an HTTP GET request and return JSON data."""

    request = Request(
        url,
        headers={"User-Agent": "MultiAgentTravelAssistant/1.0"},
    )

    try:
        with urlopen(request, timeout=15) as response:
            return json.loads(response.read().decode("utf-8"))

    except HTTPError as exc:
        raise RuntimeError(
            f"Weather API returned HTTP {exc.code}"
        ) from exc

    except URLError as exc:
        raise RuntimeError(
            f"Unable to connect to weather service: {exc.reason}"
        ) from exc

    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "Weather service returned invalid JSON."
        ) from exc

def get_weather_description(weather_code: int) -> str:
    """Convert WMO weather codes into readable descriptions."""

    weather_conditions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        56: "Light freezing drizzle",
        57: "Dense freezing drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        66: "Light freezing rain",
        67: "Heavy freezing rain",
        71: "Slight snowfall",
        73: "Moderate snowfall",
        75: "Heavy snowfall",
        77: "Snow grains",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }

    return weather_conditions.get(
        weather_code,
        "Unknown weather condition"
    )


@tool
def get_weather_forecast(location: str) -> dict:
    """
    Retrieve current weather and a three-day forecast for a location.

    Args:
        location: City or destination name, for example Bengaluru or Mysuru.

    Returns:
        Current weather conditions and daily weather forecasts.
    """

    if not location or not location.strip():
        raise ValueError("Location cannot be empty.")

    # Step 1: Find the geographical coordinates.
    geocoding_params = urlencode({
        "name": location.strip(),
        "count": 1,
        "language": "en",
        "format": "json",
    })

    geocoding_url = (
        "https://geocoding-api.open-meteo.com/v1/search?"
        + geocoding_params
    )

    geo_data = make_api_request(geocoding_url)

    results = geo_data.get("results", [])

    if not results:
        raise ValueError(f"Location not found: {location}")

    place = results[0]

    latitude = place["latitude"]
    longitude = place["longitude"]

    # Step 2: Retrieve the weather forecast.
    forecast_params = urlencode({
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "precipitation,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "daily": (
            "weather_code,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_probability_max"
        ),
        "timezone": "auto",
        "forecast_days": 3,
    })

    forecast_url = (
        "https://api.open-meteo.com/v1/forecast?"
        + forecast_params
    )

    forecast_data = make_api_request(forecast_url)

    
    current = forecast_data["current"]
    daily = forecast_data["daily"]

    current_weather = {
        "time": current["time"],
        "temperature": current["temperature_2m"],
        "feels_like": current["apparent_temperature"],
        "humidity": current["relative_humidity_2m"],
        "precipitation": current["precipitation"],
        "wind_speed": current["wind_speed_10m"],
        "condition": get_weather_description(
            current["weather_code"]
        ),
    }

    daily_forecast = []

    for index, date in enumerate(daily["time"]):
        daily_forecast.append({
            "date": date,
            "condition": get_weather_description(
                daily["weather_code"][index]
            ),
            "maximum_temperature": daily["temperature_2m_max"][index],
            "minimum_temperature": daily["temperature_2m_min"][index],
            "rain_probability": daily[
                "precipitation_probability_max"
            ][index],
        })

    return {
        "location": {
            "name": place.get("name"),
            "country": place.get("country"),
            "latitude": latitude,
            "longitude": longitude,
        },
        "timezone": forecast_data.get("timezone"),
        "current_weather": current_weather,
        "daily_forecast": daily_forecast,
        "source": "Open-Meteo",
    }

