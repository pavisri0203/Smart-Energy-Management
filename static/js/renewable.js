
let renewableChart = null;

async function loadRenewableData() {
    try {
        const response = await fetch("/api/renewable-optimization");

        if (!response.ok) {
            throw new Error("Unable to load renewable data");
        }

        const result = await response.json();

        if (result.status !== "success") {
            throw new Error(result.message || "Renewable analysis failed");
        }

        const data = result.data;

        document.getElementById("solarGeneration").textContent =
            Number(data.solar_generation).toFixed(2) + " kWh";

        document.getElementById("windGeneration").textContent =
            Number(data.wind_generation).toFixed(2) + " kWh";

        document.getElementById("totalRenewable").textContent =
            Number(data.total_renewable).toFixed(2) + " kWh";

        document.getElementById("energyDemand").textContent =
            Number(data.energy_demand).toFixed(2) + " kWh";

        document.getElementById("energyShortage").textContent =
            Number(data.energy_shortage).toFixed(2) + " kWh";

        document.getElementById("renewablePercentage").textContent =
            Number(data.renewable_percentage).toFixed(2) + "%";

        document.getElementById("renewableBattery").textContent =
            Number(data.battery_level).toFixed(2) + "%";

        document.getElementById("batteryAction").textContent =
            data.battery_action;

        document.getElementById("renewableStatus").textContent =
            data.status;

        document.getElementById("renewableAdvice").textContent =
            data.recommendation;

        document.getElementById("energySurplus").textContent =
            Number(data.energy_surplus).toFixed(2) + " kWh";

        document.getElementById("renewableSource").textContent =
            "Data source: Latest MySQL energy reading";

        updateRenewableChart(data);

    } catch (error) {
        console.error("Renewable Energy Error:", error);

        document.getElementById("renewableAdvice").textContent =
            "Unable to load renewable energy analysis.";

        document.getElementById("renewableStatus").textContent =
            "Unavailable";
    }
}


function updateRenewableChart(data) {

    const canvas = document.getElementById("renewableChart");

    if (!canvas || typeof Chart === "undefined") {
        console.error("Chart.js or renewable chart canvas unavailable");
        return;
    }

    const chartData = {
        labels: ["Solar", "Wind", "Energy Demand"],

        datasets: [{
            label: "Energy (kWh)",

            data: [
                data.solar_generation,
                data.wind_generation,
                data.energy_demand
            ],

            backgroundColor: [
                "#f59e0b",
                "#0ea5e9",
                "#8b5cf6"
            ],

            borderRadius: 8
        }]
    };

    if (renewableChart) {

        renewableChart.data = chartData;
        renewableChart.update();

    } else {

        renewableChart = new Chart(canvas, {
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


document.addEventListener("DOMContentLoaded", () => {
    loadRenewableData();
    setInterval(loadRenewableData, 10000);
});
