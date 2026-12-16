
class RenewableEnergyOptimizer:

    def optimize_energy(self, solar, wind, demand, battery_level=50):

        solar = float(solar)
        wind = float(wind)
        demand = float(demand)
        battery_level = float(battery_level)

        if solar < 0 or wind < 0 or demand < 0:
            raise ValueError("Energy values cannot be negative")

        if not 0 <= battery_level <= 100:
            raise ValueError("Battery level must be between 0 and 100")

        total_renewable = solar + wind

        renewable_percentage = (
            (total_renewable / demand) * 100
            if demand > 0 else 0
        )

        energy_shortage = max(0, demand - total_renewable)
        energy_surplus = max(0, total_renewable - demand)

        if energy_shortage > 0:

            status = "Energy Shortage"

            if battery_level > 30:
                battery_action = "Use battery reserves"
                recommendation = (
                    "Renewable energy is insufficient. "
                    "Use available battery reserves to meet the shortage."
                )

            else:
                battery_action = "Activate backup power"
                recommendation = (
                    "Renewable energy and battery reserves are insufficient. "
                    "Consider activating backup diesel generation."
                )

        elif energy_surplus > 0:

            status = "Energy Surplus"

            if battery_level < 90:
                battery_action = "Charge battery"
                recommendation = (
                    "Renewable generation exceeds demand. "
                    "Store surplus energy in the battery."
                )

            else:
                battery_action = "Battery near full"
                recommendation = (
                    "Renewable generation exceeds demand and the battery "
                    "is nearly full. Manage excess generation safely."
                )

        else:

            status = "Balanced"
            battery_action = "Maintain battery level"
            recommendation = (
                "Renewable generation matches energy demand. "
                "Continue normal energy monitoring."
            )

        return {
            "solar_generation": round(solar, 2),
            "wind_generation": round(wind, 2),
            "total_renewable": round(total_renewable, 2),
            "energy_demand": round(demand, 2),
            "renewable_percentage": round(renewable_percentage, 2),
            "energy_shortage": round(energy_shortage, 2),
            "energy_surplus": round(energy_surplus, 2),
            "battery_level": round(battery_level, 2),
            "battery_action": battery_action,
            "status": status,
            "recommendation": recommendation
        }


renewable_optimizer = RenewableEnergyOptimizer()
