
let monitoringChart = null;
const REFRESH_INTERVAL = 10000;

window.loadMonitoringData = async function () {
    const connectionStatus = document.getElementById("connectionStatus");
    const indicator = document.getElementById("connectionIndicator");
    const message = document.getElementById("monitorMessage");
    const monitoringStatus = document.getElementById("monitoringStatus");

    try {
        const response = await fetch("/api/system-status", {
            method: "GET",
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("API Error: " + response.status);
        }

        const result = await response.json();
        const data = result.data;

        if (!data) {
            throw new Error("No energy data received");
        }

        const consumption = Number(data.energy_consumption);
        const solar = Number(data.solar_generation);
        const wind = Number(data.wind_generation);

        if (
            !Number.isFinite(consumption) ||
            !Number.isFinite(solar) ||
            !Number.isFinite(wind)
        ) {
            throw new Error("Invalid energy values");
        }

        document.getElementById("consumption").textContent =
            consumption.toFixed(2) + " kWh";

        document.getElementById("solar").textContent =
            solar.toFixed(2) + " kWh";

        document.getElementById("wind").textContent =
            wind.toFixed(2) + " kWh";

        connectionStatus.textContent = "Connected";
        indicator.classList.remove("disconnected");
        indicator.classList.add("connected");

        monitoringStatus.textContent = "Active";
        message.textContent = "Energy data received successfully.";

        document.getElementById("lastUpdated").textContent =
            new Date().toLocaleString();

        updateMonitoringChart({
            energy_consumption: consumption,
            solar_generation: solar,
            wind_generation: wind
        });

    } catch (error) {
        console.error("Monitoring Error:", error);

        connectionStatus.textContent = "Disconnected";
        indicator.classList.remove("connected");
        indicator.classList.add("disconnected");

        monitoringStatus.textContent = "Connection Error";
        message.textContent =
            "Unable to retrieve energy data. Retrying automatically.";
    }
};

function updateMonitoringChart(data) {
    const canvas = document.getElementById("monitoringChart");

    if (!canvas || typeof Chart === "undefined") {
        console.error("Chart.js or monitoring canvas unavailable.");
        return;
    }

    const chartData = {
        labels: [
            "Solar Generation",
            "Wind Generation",
            "Energy Consumption"
        ],
        datasets: [{
            label: "Energy (kWh)",
            data: [
                data.solar_generation,
                data.wind_generation,
                data.energy_consumption
            ],
            backgroundColor: ["#f59e0b", "#0ea5e9", "#8b5cf6"],
            borderRadius: 8
        }]
    };

    if (monitoringChart) {
        monitoringChart.data = chartData;
        monitoringChart.update();
    } else {
        monitoringChart = new Chart(canvas, {
            type: "bar",
            data: chartData,
            options: {
                responsive: true,
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: "Energy (kWh)"
                        }
                    }
                }
            }
        });
    }
}

function startMonitoring() {
    window.loadMonitoringData();
    setInterval(window.loadMonitoringData, REFRESH_INTERVAL);
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", startMonitoring);
} else {
    startMonitoring();
}
