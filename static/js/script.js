
let energyChart = null;

async function loadStationData() {
    try {
        const response = await fetch("/api/system-status");

        if (!response.ok) {
            throw new Error("Unable to fetch station data");
        }

        const result = await response.json();

        // Support both direct and nested API response formats
        const data = result.data || result;

        const temperature = Number(data.temperature);
        const consumption = Number(data.energy_consumption);
        const solar = Number(data.solar_generation);
        const wind = Number(data.wind_generation);
        const battery = Number(data.battery_level);
        const fuel = Number(data.fuel_level);

        if (![temperature, consumption, solar, wind, battery, fuel].every(Number.isFinite)) {
            console.error("Invalid dashboard API response:", result);
            throw new Error("Some station values are missing from the API response.");
        }

        document.getElementById("temperature").textContent =
            temperature.toFixed(1) + " °C";

        document.getElementById("consumption").textContent =
            consumption.toFixed(2) + " kWh";

        document.getElementById("solar").textContent =
            solar.toFixed(2) + " kWh";

        document.getElementById("wind").textContent =
            wind.toFixed(2) + " kWh";

        document.getElementById("battery").textContent =
            battery.toFixed(2) + "%";

        document.getElementById("fuel").textContent =
            fuel.toFixed(2) + " L";

        document.getElementById("weatherTemp").textContent =
            temperature.toFixed(1) + " °C";

        document.getElementById("batteryStatus").textContent =
            battery.toFixed(2) + "%";

        document.getElementById("fuelStatus").textContent =
            fuel.toFixed(2) + " L";

        updateEmergencyStatus(temperature, battery);
        updateAdvisor(battery, fuel);
        updatePredictionText(consumption);
        updateEnergyChart(solar, wind, consumption);

    } catch (error) {
        console.error("Dashboard Error:", error);

        document.getElementById("emergencyStatus").textContent =
            "Unable to retrieve station conditions.";

        document.getElementById("advisorText").textContent =
            "Station data is currently unavailable.";
    }
}

function updateEmergencyStatus(temperature, battery) {
    const emergency = document.getElementById("emergencyStatus");

    if (temperature <= -35 || battery < 20) {
        emergency.textContent =
            "WARNING: Critical conditions detected. Activate emergency energy-saving mode.";
    } else {
        emergency.textContent =
            "Normal conditions. Station energy supply is stable.";
    }
}

function updateAdvisor(battery, fuel) {
    const advisor = document.getElementById("advisorText");

    if (battery < 30) {
        advisor.textContent =
            "AI Recommendation: Reduce non-essential energy usage and protect battery reserves.";
    } else if (fuel < 200) {
        advisor.textContent =
            "AI Recommendation: Diesel reserves are low. Prioritize renewable energy.";
    } else {
        advisor.textContent =
            "AI Recommendation: Energy levels are stable. Continue monitoring solar, wind and battery performance.";
    }
}

function updatePredictionText(consumption) {
    document.getElementById("predictionText").textContent =
        "Current energy demand: " + consumption.toFixed(2) +
        " kWh. Visit AI Energy Prediction for the historical-data-based forecast and model status.";
}

function updateEnergyChart(solar, wind, consumption) {
    const canvas = document.getElementById("energyChart");

    if (!canvas || typeof Chart === "undefined") {
        console.error("Chart.js or energy chart canvas unavailable");
        return;
    }

    const chartData = {
        labels: ["Solar", "Wind", "Consumption"],
        datasets: [{
            label: "Energy (kWh)",
            data: [solar, wind, consumption],
            backgroundColor: ["#f59e0b", "#0ea5e9", "#8b5cf6"],
            borderRadius: 8
        }]
    };

    if (energyChart) {
        energyChart.data = chartData;
        energyChart.update();
    } else {
        energyChart = new Chart(canvas, {
            type: "bar",
            data: chartData,
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        display: false
                    }
                },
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

document.addEventListener("DOMContentLoaded", () => {
    loadStationData();
    setInterval(loadStationData, 10000);
});
