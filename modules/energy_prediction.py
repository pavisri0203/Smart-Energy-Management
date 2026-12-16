
import numpy as np
from sklearn.ensemble import RandomForestRegressor

from modules.database import get_historical_energy_readings


class EnergyPrediction:

    def __init__(self):
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=5,
            random_state=42
        )

        self.is_trained = False
        self.training_samples = 0
        self.model_status = "Insufficient historical data"

        self.train_model()

    def train_model(self):

        readings = get_historical_energy_readings()

        if len(readings) < 11:
            self.is_trained = False
            self.training_samples = max(0, len(readings) - 1)
            self.model_status = (
                "Insufficient historical data. "
                "At least 11 readings are required."
            )
            return

        features = []
        targets = []

        for index in range(len(readings) - 1):

            current = readings[index]
            next_reading = readings[index + 1]

            features.append([
                float(current["temperature"]),
                float(current["energy_consumption"]),
                float(current["solar_generation"]),
                float(current["wind_generation"]),
                float(current["battery_level"]),
                float(current["fuel_level"])
            ])

            targets.append(
                float(next_reading["energy_consumption"])
            )

        X = np.array(features)
        y = np.array(targets)

        self.model.fit(X, y)

        self.is_trained = True
        self.training_samples = len(X)
        self.model_status = "Trained using MySQL historical readings"

    def predict_demand(
        self,
        temperature,
        current_demand,
        solar_generation,
        wind_generation,
        battery_level=50,
        fuel_level=500
    ):

        input_data = np.array([[
            float(temperature),
            float(current_demand),
            float(solar_generation),
            float(wind_generation),
            float(battery_level),
            float(fuel_level)
        ]])

        if self.is_trained:
            prediction = self.model.predict(input_data)[0]
            prediction = max(0, float(prediction))

            return round(prediction, 2)

        # Fallback: use latest demand when training data is insufficient.
        return round(float(current_demand), 2)


energy_predictor = EnergyPrediction()
