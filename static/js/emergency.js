
async function loadStationData() {
    const message = document.getElementById("emergencyMessage");

    try {
        const [systemResponse, weatherResponse] = await Promise.all([
            fetch("/api/system-status"),
            fetch("/api/live-weather")
        ]);

        const systemResult = await systemResponse.json();
        const weatherResult = await weatherResponse.json();

        if (!systemResponse.ok || systemResult.status !== "success") {
            throw new Error("Station API failed");
        }

        if (!weatherResponse.ok || weatherResult.status !== "success") {
            throw new Error("Weather API failed");
        }

        const system = systemResult.data || systemResult;
        const weather = weatherResult.data || weatherResult;

        document.getElementById("emergencyTemperature").textContent =
            Number(weather.temperature).toFixed(1) + " °C";

        document.getElementById("emergencyBattery").textContent =
            Number(system.battery_level).toFixed(2) + "%";

        document.getElementById("windSpeed").value = weather.wind_speed;
        document.getElementById("visibility").value = weather.visibility;

        document.getElementById("emergencyWind").textContent =
            Number(weather.wind_speed).toFixed(1) + " km/h";

        document.getElementById("emergencyVisibility").textContent =
            Number(weather.visibility).toLocaleString("en-IN") + " m";

        message.textContent = "Live weather data loaded successfully.";

    } catch (error) {
        console.error(error);
        message.textContent = error.message;
    }
}

async function analyzeEmergency(event) {
    event.preventDefault();

    const windSpeed = Number(document.getElementById("windSpeed").value);
    const visibility = Number(document.getElementById("visibility").value);
    const durationHours = Number(document.getElementById("durationHours").value);

    const message = document.getElementById("emergencyMessage");
    const advice = document.getElementById("emergencyAdvice");

    if (
        !Number.isFinite(windSpeed) ||
        !Number.isFinite(visibility) ||
        !Number.isFinite(durationHours) ||
        windSpeed < 0 || visibility < 0 || durationHours <= 0
    ) {
        message.textContent = "Enter valid weather readings and duration.";
        return;
    }

    try {
        message.textContent = "Analyzing...";

        const csrfMeta = document.querySelector('meta[name="csrf-token"]');

        const response = await fetch("/api/emergency-status", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                ...(csrfMeta ? { "X-CSRFToken": csrfMeta.content } : {})
            },
            body: JSON.stringify({
                wind_speed: windSpeed,
                visibility: visibility,
                duration_hours: durationHours
            })
        });

        const result = await response.json();

        if (!response.ok || result.status !== "success") {
            throw new Error(result.message || "Analysis failed");
        }

        const emergency = result.data;

        document.getElementById("emergencyLevel").textContent = emergency.status;
        document.getElementById("emergencySeverity").textContent = emergency.severity;

        message.textContent = emergency.warning;
        advice.textContent = emergency.recommendation;

    } catch (error) {
        message.textContent = error.message;
        advice.textContent = "Please check the weather readings.";
    }
}

document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("emergencyForm").addEventListener(
        "submit",
        analyzeEmergency
    );

    loadStationData();
});
