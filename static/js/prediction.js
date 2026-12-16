
let predictionChart = null;

async function loadPredictionData() {
    try {
        const response = await fetch("/api/energy-prediction");

        if (!response.ok) {
            throw new Error("Unable to load prediction data");
        }

        const result = await response.json();

        if (result.status !== "success" || !result.data) {
            throw new Error(result.message || "Prediction data unavailable");
        }

        const prediction = result.data;

        const currentDemand = Number(prediction.current_demand);
        const predictedDemand = Number(prediction.predicted_demand);
        const solar = Number(prediction.solar_generation);
        const wind = Number(prediction.wind_generation);

        document.getElementById("currentDemand").textContent =
            currentDemand.toFixed(2) + " kWh";

        document.getElementById("predictedDemand").textContent =
            predictedDemand.toFixed(2) + " kWh";

        document.getElementById("solarPrediction").textContent =
            solar.toFixed(2) + " kWh";

        document.getElementById("windPrediction").textContent =
            wind.toFixed(2) + " kWh";

        document.getElementById("trainingSamples").textContent =
            prediction.training_samples ?? 0;

        const isTrained = prediction.is_trained === true;

        document.getElementById("modelStatus").textContent =
            isTrained ? "Trained" : "Insufficient Data";

        document.getElementById("predictionResult").textContent =
            isTrained
                ? "AI model predicts energy demand of " + predictedDemand.toFixed(2) + " kWh."
                : "Historical data is insufficient to train the AI model. Current demand is shown as a fallback estimate: " + predictedDemand.toFixed(2) + " kWh.";

        document.getElementById("predictionSource").textContent =
            "Data Source: Historical MySQL energy readings.";

        document.getElementById("predictionNote").textContent =
            prediction.model_status || "Model status unavailable.";

        updatePredictionChart(currentDemand, predictedDemand);

    } catch (error) {
        console.error("Prediction Error:", error);

        document.getElementById("modelStatus").textContent = "Unavailable";
        document.getElementById("predictionResult").textContent = error.message;
        document.getElementById("predictionSource").textContent = "";
        document.getElementById("predictionNote").textContent = "";
    }
}

function updatePredictionChart(currentDemand, predictedDemand) {
    const canvas = document.getElementById("predictionChart");

    if (!canvas || typeof Chart === "undefined") {
        console.error("Chart.js or prediction chart canvas unavailable");
        return;
    }

    if (predictionChart) {
        predictionChart.destroy();
    }

    predictionChart = new Chart(canvas, {
        type: "bar",
        data: {
            labels: ["Current Demand", "Estimated Demand"],
            datasets: [{
                label: "Energy Demand (kWh)",
                data: [currentDemand, predictedDemand],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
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

loadPredictionData();
setInterval(loadPredictionData, 10000);
