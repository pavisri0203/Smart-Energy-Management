
async function loadWeatherData() {

    const connection = document.getElementById("weatherConnection");
    const warning = document.getElementById("weatherWarning");

    try {
        const response = await fetch("/api/live-weather");

        const result = await response.json();

        if (!response.ok || result.status !== "success") {
            throw new Error(
                result.message || "Weather API unavailable"
            );
        }

        const data = result.data;

        document.getElementById("temperature").textContent =
            data.temperature + " °C";

        document.getElementById("humidity").textContent =
            data.humidity + " %";

        document.getElementById("windSpeed").textContent =
            data.wind_speed + " km/h";

        document.getElementById("windGusts").textContent =
            data.wind_gusts + " km/h";

        document.getElementById("visibility").textContent =
            (data.visibility / 1000).toFixed(2) + " km";

        document.getElementById("windDirection").textContent =
            data.wind_direction + "°";

        document.getElementById("weatherCode").textContent =
            data.weather_code;

        document.getElementById("weatherCondition").textContent =
            getWeatherCondition(data.weather_code);

        document.getElementById("weatherLocation").textContent =
            data.location;

        document.getElementById("weatherSource").textContent =
            data.data_source;

        document.getElementById("weatherUpdated").textContent =
            data.recorded_at;

        connection.textContent = "Connected";
        connection.style.color = "#15803d";

        if (data.temperature <= -35) {

            warning.textContent =
                "CRITICAL: Extremely low temperature. Activate cold-weather safety precautions.";

            warning.style.color = "#dc2626";

        } else if (data.temperature <= -20) {

            warning.textContent =
                "WARNING: Severe cold conditions. Monitor heating and battery performance.";

            warning.style.color = "#d97706";

        } else {

            warning.textContent =
                "Temperature is within the configured software alert range.";

            warning.style.color = "#15803d";
        }

    } catch (error) {

        console.error("Weather Monitoring Error:", error);

        connection.textContent = "Disconnected";
        connection.style.color = "#dc2626";

        warning.textContent =
            "Unable to retrieve live weather data. Check API connection.";

        warning.style.color = "#dc2626";
    }
}


function getWeatherCondition(code) {

    if (code === 0) return "Clear Sky";
    if ([1, 2, 3].includes(code)) return "Partly Cloudy / Overcast";
    if ([45, 48].includes(code)) return "Fog";

    if ([51, 53, 55, 56, 57].includes(code)) {
        return "Drizzle";
    }

    if ([61, 63, 65, 66, 67, 80, 81, 82].includes(code)) {
        return "Rain";
    }

    if ([71, 73, 75, 77, 85, 86].includes(code)) {
        return "Snow";
    }

    if ([95, 96, 99].includes(code)) {
        return "Thunderstorm";
    }

    return "Unknown Weather Condition";
}


document.addEventListener("DOMContentLoaded", () => {

    loadWeatherData();

    setInterval(loadWeatherData, 30000);

});
