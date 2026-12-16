
class FuelManagement:

    def __init__(self):
        self.daily_consumption = 50.0

    def analyze_fuel(self, fuel_level):

        fuel_level = float(fuel_level)

        if fuel_level < 0:
            return {
                "status": "Invalid",
                "warning": "Fuel level cannot be negative",
                "recommendation": "Enter a valid fuel level"
            }

        if self.daily_consumption <= 0:
            return {
                "status": "Invalid",
                "warning": "Daily fuel consumption must be positive",
                "recommendation": "Configure a valid consumption rate"
            }

        remaining_days = fuel_level / self.daily_consumption

        if remaining_days <= 3:
            status = "Critical"
            warning = "Critical diesel fuel shortage!"
            recommendation = "Arrange emergency fuel supply immediately"

        elif remaining_days <= 7:
            status = "Low"
            warning = "Diesel fuel level is low"
            recommendation = "Arrange diesel fuel replenishment"

        else:
            status = "Normal"
            warning = "Diesel fuel supply is stable"
            recommendation = "Continue regular fuel monitoring"

        return {
            "fuel_level": round(fuel_level, 2),
            "daily_consumption": self.daily_consumption,
            "remaining_days": round(remaining_days, 2),
            "status": status,
            "warning": warning,
            "recommendation": recommendation
        }


fuel_manager = FuelManagement()
