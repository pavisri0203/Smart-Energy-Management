
async function loadAdvisorData() {
    try {
        const response = await fetch("/api/ai-advisor");
        const result = await response.json();

        if (!response.ok || result.status !== "success") {
            throw new Error(result.message || "Unable to load advisor data");
        }

        const data = result.data;

        const readingResponse = await fetch("/api/latest-reading");
        const readingResult = await readingResponse.json();

        if (!readingResponse.ok || readingResult.status !== "success") {
            throw new Error("Unable to load latest energy reading");
        }

        const reading = readingResult.data;

        document.getElementById("advisorStatus").textContent =
            data.overall_status;

        document.getElementById("advisorConsumption").textContent =
            reading.energy_consumption + " kWh";

        document.getElementById("advisorBattery").textContent =
            reading.battery_level + "%";

        document.getElementById("advisorFuel").textContent =
            reading.fuel_level + " L";

        document.getElementById("advisorRenewable").textContent =
            data.total_renewable + " kWh";

        document.getElementById("advisorBalance").textContent =
            data.energy_balance + " kWh";

        const priorities = document.getElementById("advisorPriorities");
        priorities.innerHTML = "";

        data.priorities.forEach(priority => {
            const item = document.createElement("li");
            item.textContent = priority;
            priorities.appendChild(item);
        });

        const recommendations = document.getElementById(
            "advisorRecommendations"
        );

        recommendations.innerHTML = "";

        data.recommendations.forEach(recommendation => {
            const item = document.createElement("li");
            item.textContent = recommendation;
            recommendations.appendChild(item);
        });

    } catch (error) {
        console.error("AI Advisor Error:", error);

        document.getElementById("advisorStatus").textContent = "Unavailable";
        document.getElementById("advisorPriorities").textContent =
            "Unable to load station priorities.";
        document.getElementById("advisorRecommendations").textContent =
            error.message;
    }
}

loadAdvisorData();

setInterval(loadAdvisorData, 10000);
