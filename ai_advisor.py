
class AIAdvisor:

    def generate_advice(
        self,
        temperature,
        energy_consumption,
        solar_generation,
        wind_generation,
        battery_level,
        fuel_level
    ):

        recommendations = []
        priorities = []

        total_renewable = solar_generation + wind_generation

        if battery_level <= 15:
            priorities.append("Critical Battery")
            recommendations.append(
                "Activate backup power and reduce non-essential energy usage."
            )

        elif battery_level <= 30:
            priorities.append("Low Battery")
            recommendations.append(
                "Reduce unnecessary energy consumption and monitor charging."
            )

        if fuel_level <= 150:
            priorities.append("Critical Fuel")
            recommendations.append(
                "Arrange emergency diesel supply immediately."
            )

        elif fuel_level <= 350:
            priorities.append("Low Fuel")
            recommendations.append(
                "Plan diesel replenishment for station operations."
            )

        if energy_consumption > total_renewable:
            priorities.append("Energy Shortage")
            recommendations.append(
                "Use stored battery energy and backup generation "
                "to meet energy demand."
            )

        elif total_renewable > energy_consumption:
            recommendations.append(
                "Store excess renewable energy in the battery."
            )

        if temperature <= -40:
            priorities.append("Extreme Temperature")
            recommendations.append(
                "Prioritize heating and essential life-support systems."
            )

        if not recommendations:
            priorities.append("Normal")
            recommendations.append(
                "Energy resources are currently stable. "
                "Continue regular station monitoring."
            )

        if "Critical Battery" in priorities or "Critical Fuel" in priorities:
            overall_status = "Critical"

        elif any(priority in priorities for priority in [
            "Low Battery",
            "Low Fuel",
            "Energy Shortage",
            "Extreme Temperature"
        ]):
            overall_status = "Warning"

        else:
            overall_status = "Normal"

        return {
            "overall_status": overall_status,
            "priorities": priorities,
            "recommendations": recommendations,
            "total_renewable": round(total_renewable, 2),
            "energy_balance": round(
                total_renewable - energy_consumption, 2
            )
        }


ai_advisor = AIAdvisor()
