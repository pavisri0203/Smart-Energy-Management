
class EmergencyManagement:

    def assess_conditions(self, wind_speed, visibility, duration_hours):

        wind_speed = float(wind_speed)
        visibility = float(visibility)
        duration_hours = float(duration_hours)

        if wind_speed < 0 or visibility < 0 or duration_hours < 0:
            return {
                "status": "Invalid",
                "severity": "Invalid",
                "warning": "Weather values cannot be negative",
                "recommendation": "Enter valid weather readings"
            }

        if wind_speed >= 50 and visibility < 1000 and duration_hours >= 3:

            if wind_speed >= 100 and visibility < 200:
                severity = "Critical"
                recommendation = (
                    "Activate emergency protocols. "
                    "Keep personnel inside and suspend outdoor activities."
                )

            elif wind_speed >= 75 and visibility < 500:
                severity = "Severe"
                recommendation = (
                    "Restrict outdoor movement and activate "
                    "station emergency precautions."
                )

            else:
                severity = "Moderate"
                recommendation = (
                    "Issue a blizzard alert and monitor weather conditions."
                )

            status = "Blizzard Detected"
            warning = "Blizzard conditions detected at the station"

        elif wind_speed >= 40 or visibility < 2000:
            status = "Weather Alert"
            severity = "Warning"
            warning = "Potentially hazardous weather conditions"
            recommendation = (
                "Monitor weather conditions and prepare emergency supplies."
            )

        else:
            status = "Normal"
            severity = "Low"
            warning = "No blizzard conditions detected"
            recommendation = (
                "Continue normal station operations and weather monitoring."
            )

        return {
            "wind_speed": wind_speed,
            "visibility": visibility,
            "duration_hours": duration_hours,
            "status": status,
            "severity": severity,
            "warning": warning,
            "recommendation": recommendation
        }


emergency_manager = EmergencyManagement()
