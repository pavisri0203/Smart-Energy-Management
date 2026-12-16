
let batteryChart = null;

async function loadBatteryData() {

    try {

        const [batteryResponse, systemResponse] = await Promise.all([
            fetch("/api/battery-status"),
            fetch("/api/system-status")
        ]);

        if (!batteryResponse.ok || !systemResponse.ok) {
            throw new Error("Unable to fetch battery data");
        }

        const batteryResult = await batteryResponse.json();
        const systemResult = await systemResponse.json();

        const battery = batteryResult.data;

        // Update battery information

        document.getElementById("batteryLevel").textContent =
            battery.battery_level + "%";

        document.getElementById("batteryTemperature").textContent =
systemResult.data.temperature + " °C";
        document.getElementById("batteryHealth").textContent =
            battery.health;

        document.getElementById("batteryStatus").textContent =
            battery.status;

        document.getElementById("batteryWarning").textContent =
            battery.warning;

        document.getElementById("batteryAdvice").textContent =
            battery.recommendation;

        // Update battery chart

        updateBatteryChart(battery.battery_level);

    } catch (error) {

        console.error("Battery loading error:", error);

        document.getElementById("batteryWarning").textContent =
            "Unable to load battery data. Please check the server.";

        document.getElementById("batteryAdvice").textContent =
            "Battery recommendations are currently unavailable.";
    }
}


function updateBatteryChart(level) {

    const canvas = document.getElementById("batteryChart");

    if (!canvas || typeof Chart === "undefined") {
        console.error("Chart.js is not available");
        return;
    }

    if (batteryChart) {

        batteryChart.data.datasets[0].data = [
            level,
            100 - level
        ];

        batteryChart.update();

    } else {

        batteryChart = new Chart(canvas, {
            type: "doughnut",

            data: {
                labels: [
                    "Battery Charge",
                    "Remaining Capacity"
                ],

                datasets: [{
                    data: [
                        level,
                        100 - level
                    ],
                    backgroundColor: [
                        "#22c55e",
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
                        text: "Current Battery Charge Level"
                    }
                }
            }
        });
    }
}


// Initial data loading

loadBatteryData();


// Refresh battery information every 10 seconds

setInterval(loadBatteryData, 10000);
