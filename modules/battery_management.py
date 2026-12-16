
class BatteryManagement:

    def analyze_battery(self, battery_level):

        battery_level = float(battery_level)

        if not 0 <= battery_level <= 100:
            return {
                "status": "Invalid",
                "health": "Invalid",
                "warning": "Battery level must be between 0 and 100",
                "recommendation": "Enter a valid battery percentage"
            }

        if battery_level <= 15:
            status = "Critical"
            health = "Poor"
            warning = "Critical battery level!"
            recommendation = "Activate backup diesel power immediately"

        elif battery_level <= 30:
            status = "Low"
            health = "Needs Attention"
            warning = "Battery level is low"
            recommendation = "Reduce non-essential energy consumption"

        elif battery_level <= 60:
            status = "Moderate"
            health = "Fair"
            warning = "Battery level is moderate"
            recommendation = "Monitor battery usage and charging"

        else:
            status = "Normal"
            health = "Good"
            warning = "Battery level is stable"
            recommendation = "Continue normal battery monitoring"

        return {
            "battery_level": battery_level,
            "status": status,
            "health": health,
            "warning": warning,
            "recommendation": recommendation
        }


battery_manager = BatteryManagement()
