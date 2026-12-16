
import json
import ssl
import certifi

from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from urllib.parse import urlencode


class WeatherService:

    def __init__(self):
        self.latitude = -77.846
        self.longitude = 166.668
        self.location = "McMurdo Station, Antarctica"

        self.api_url = "https://api.open-meteo.com/v1/forecast"

        self.ssl_context = ssl.create_default_context(
            cafile=certifi.where()
        )

    def get_current_weather(self):

        parameters = {
            "latitude": self.latitude,
            "longitude": self.longitude,
            "current": (
                "temperature_2m,"
                "relative_humidity_2m,"
                "wind_speed_10m,"
                "wind_direction_10m,"
                "wind_gusts_10m,"
                "weather_code,"
                "visibility"
            ),
            "wind_speed_unit": "kmh",
            "temperature_unit": "celsius",
            "timezone": "auto"
        }

        url = self.api_url + "?" + urlencode(parameters)

        request = Request(
            url,
            headers={"User-Agent": "Polar-EMS/1.0"}
        )

        try:
            with urlopen(
                request,
                timeout=15,
                context=self.ssl_context
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            current = result.get("current")

            if not current:
                raise ValueError("Weather data is unavailable")

            required_fields = [
                "temperature_2m",
                "relative_humidity_2m",
                "wind_speed_10m",
                "wind_direction_10m",
                "wind_gusts_10m",
                "weather_code",
                "visibility"
            ]

            for field in required_fields:
                if current.get(field) is None:
                    raise ValueError(
                        "Weather field unavailable: " + field
                    )

            return {
                "location": self.location,
                "latitude": self.latitude,
                "longitude": self.longitude,
                "temperature": current["temperature_2m"],
                "humidity": current["relative_humidity_2m"],
                "wind_speed": current["wind_speed_10m"],
                "wind_direction": current["wind_direction_10m"],
                "wind_gusts": current["wind_gusts_10m"],
                "visibility": current["visibility"],
                "weather_code": current["weather_code"],
                "recorded_at": current["time"],
                "data_source": "Open-Meteo Weather API",
                "data_type": "Weather model estimate"
            }

        except (HTTPError, URLError, TimeoutError, ValueError) as error:
            raise RuntimeError(
                "Unable to retrieve live weather data: " + str(error)
            ) from error


weather_service = WeatherService()
