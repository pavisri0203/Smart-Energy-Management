
let fuelChart = null;

async function loadFuelData() {

    try {

        const response = await fetch("/api/fuel-status");

        if (!response.ok) {
            throw new Error("Unable to fetch fuel data");
        }

        const result = await response.json();
        const fuel = result.data;

        // Update fuel information

        document.getElementById("fuelLevel").textContent =
            fuel.fuel_level + " L";

        document.getElementById("dailyConsumption").textContent =
            fuel.daily_consumption + " L";

        document.getElementById("remainingDays").textContent =
            fuel.remaining_days + " Days";

        document.getElementById("fuelStatus").textContent =
            fuel.status;

        document.getElementById("fuelWarning").textContent =
            fuel.warning;

        document.getElementById("fuelAdvice").textContent =
            fuel.recommendation;

        // Update fuel chart

        updateFuelChart(fuel.fuel_level);

    } catch (error) {

        console.error("Fuel loading error:", error);

        document.getElementById("fuelWarning").textContent =
            "Unable to load fuel data. Please check the server.";

        document.getElementById("fuelAdvice").textContent =
            "Fuel recommendations are currently unavailable.";
    }
}


function updateFuelChart(fuelLevel) {

    const canvas = document.getElementById("fuelChart");

    if (!canvas || typeof Chart === "undefined") {
        console.error("Chart.js is not available");
        return;
    }

    const reserveCapacity = Math.max(1000, fuelLevel);

    const remainingCapacity = reserveCapacity - fuelLevel;

    if (fuelChart) {

        fuelChart.data.datasets[0].data = [
            fuelLevel,
            remainingCapacity
        ];

        fuelChart.update();

    } else {

        fuelChart = new Chart(canvas, {

            type: "doughnut",

            data: {

                labels: [
                    "Available Diesel",
                    "Unused Reserve Capacity"
                ],

                datasets: [{

                    data: [
                        fuelLevel,
                        remainingCapacity
                    ],

                    backgroundColor: [
                        "#f59e0b",
                        "#334155"
                    ],

                    borderWidth: 0
                }]
            },

            options: {

                responsive: true,

                plugins: {

                    legend: {
                        position: "bottom"
                    },

                    title: {
                        display: true,
                        text: "Diesel Fuel Reserve"
                    }
                }
            }
        });
    }
}


// Initial fuel data loading

loadFuelData();


// Refresh fuel information every 10 seconds

setInterval(loadFuelData, 10000);
