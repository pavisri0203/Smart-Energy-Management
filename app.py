
import os

from flask import (
    Flask, render_template, jsonify, request,
    redirect, url_for, flash
)

from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)

from modules.authentication import (
    register_user,
    authenticate_user,
    get_user_by_id
)

from modules.energy_prediction import energy_predictor
from modules.renewable_optimizer import renewable_optimizer
from modules.battery_management import battery_manager
from modules.fuel_management import fuel_manager
from modules.emergency_management import emergency_manager
from modules.ai_advisor import ai_advisor
from modules.weather_service import weather_service

from modules.database import (
    save_energy_reading,
    get_latest_energy_reading
)


app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY environment variable is required")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.session_protection = "strong"


@login_manager.user_loader
def load_user(user_id):
    return get_user_by_id(user_id)


@login_manager.unauthorized_handler
def unauthorized():

    if request.path.startswith("/api/"):
        return jsonify({
            "status": "error",
            "message": "Authentication required"
        }), 401

    return redirect(url_for("login"))


# -------------------- REGISTRATION --------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("home"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("All fields are required.", "error")

        elif len(username) > 100 or len(email) > 150:
            flash("Username or email is too long.", "error")

        elif "@" not in email:
            flash("Enter a valid email address.", "error")

        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")

        else:
            success, message = register_user(
                username, email, password
            )

            if success:
                flash(
                    "Registration successful. Please log in.",
                    "success"
                )
                return redirect(url_for("login"))

            flash(message, "error")

    return render_template("register.html")


# -------------------- LOGIN --------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("home"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = authenticate_user(email, password)

        if user:
            login_user(user)
            return redirect(url_for("home"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


# -------------------- LOGOUT --------------------

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()
    flash("You have been logged out.", "success")

    return redirect(url_for("login"))


# -------------------- WEB PAGES --------------------

@app.route("/")
@login_required
def home():
    return render_template("dashboard.html")


@app.route("/monitoring")
@login_required
def monitoring():
    return render_template("monitoring.html")


@app.route("/weather")
@login_required
def weather():
    return render_template("weather.html")


@app.route("/prediction")
@login_required
def prediction():
    return render_template("prediction.html")


@app.route("/renewable")
@login_required
def renewable():
    return render_template("renewable.html")


@app.route("/battery")
@login_required
def battery():
    return render_template("battery.html")


@app.route("/fuel")
@login_required
def fuel():
    return render_template("fuel.html")


@app.route("/emergency")
@login_required
def emergency():
    return render_template("emergency.html")


@app.route("/advisor")
@login_required
def advisor():
    return render_template("advisor.html")


# -------------------- LIVE WEATHER API --------------------

@app.route("/api/live-weather")
@login_required
def live_weather():

    try:
        weather_data = weather_service.get_current_weather()

        return jsonify({
            "status": "success",
            "data": weather_data
        })

    except RuntimeError as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 503


# -------------------- SYSTEM STATUS API --------------------

@app.route("/api/system-status")
@login_required
def system_status():

    reading = get_latest_energy_reading()

    if reading is None:
        return jsonify({
            "status": "error",
            "message": "No energy readings available"
        }), 404

    return jsonify({
        "station": "Polar Research Station",
        "temperature": float(reading["temperature"]),
        "energy_consumption": float(reading["energy_consumption"]),
        "solar_generation": float(reading["solar_generation"]),
        "wind_generation": float(reading["wind_generation"]),
        "battery_level": float(reading["battery_level"]),
        "fuel_level": float(reading["fuel_level"]),
        "status": "Operational",
        "last_updated": reading["recorded_at"].strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    })


# -------------------- LATEST READING API --------------------

@app.route("/api/latest-reading")
@login_required
def latest_reading():

    reading = get_latest_energy_reading()

    if reading is None:
        return jsonify({
            "status": "error",
            "message": "No energy readings available"
        }), 404

    reading["recorded_at"] = reading["recorded_at"].strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    return jsonify({
        "status": "success",
        "data": reading
    })


# -------------------- ENERGY PREDICTION API --------------------

@app.route("/api/energy-prediction")
@login_required
def energy_prediction():

    reading = get_latest_energy_reading()

    if reading is None:
        return jsonify({
            "status": "error",
            "message": "No energy readings available"
        }), 404

    predicted_demand = energy_predictor.predict_demand(
        temperature=float(reading["temperature"]),
        current_demand=float(reading["energy_consumption"]),
        solar_generation=float(reading["solar_generation"]),
        wind_generation=float(reading["wind_generation"]),
        battery_level=float(reading["battery_level"]),
        fuel_level=float(reading["fuel_level"])
    )

    return jsonify({
        "status": "success",
        "predicted_demand": predicted_demand,
        "unit": "kWh",
        "model": "Random Forest Regression",
        "data_source": (
            "MySQL historical readings"
            if energy_predictor.is_trained
            else "Latest recorded demand fallback"
        ),
        "training_status": energy_predictor.model_status,
        "training_samples": energy_predictor.training_samples,
        "prediction_note": (
            "Model prediction based on historical readings"
            if energy_predictor.is_trained
            else "Insufficient data for model training. "
                 "Current demand is returned as a fallback."
        )
    })


# -------------------- RENEWABLE OPTIMIZATION API --------------------

@app.route("/api/renewable-optimization")
@login_required
def renewable_optimization():

    reading = get_latest_energy_reading()

    if reading is None:
        return jsonify({
            "status": "error",
            "message": "No energy readings available"
        }), 404

    try:
        result = renewable_optimizer.optimize_energy(
            solar=float(reading["solar_generation"]),
            wind=float(reading["wind_generation"]),
            demand=float(reading["energy_consumption"]),
            battery_level=float(reading["battery_level"])
        )

        return jsonify({
            "status": "success",
            "data": result
        })

    except (TypeError, ValueError) as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400


# -------------------- BATTERY MANAGEMENT API --------------------

@app.route("/api/battery-status")
@login_required
def battery_status():

    reading = get_latest_energy_reading()

    if reading is None:
        return jsonify({
            "status": "error",
            "message": "No battery readings available"
        }), 404

    result = battery_manager.analyze_battery(
        float(reading["battery_level"])
    )

    return jsonify({
        "status": "success",
        "data": result
    })


# -------------------- FUEL MANAGEMENT API --------------------

@app.route("/api/fuel-status")
@login_required
def fuel_status():

    reading = get_latest_energy_reading()

    if reading is None:
        return jsonify({
            "status": "error",
            "message": "No fuel readings available"
        }), 404

    result = fuel_manager.analyze_fuel(
        float(reading["fuel_level"])
    )

    return jsonify({
        "status": "success",
        "data": result
    })


# -------------------- EMERGENCY MANAGEMENT API --------------------

@app.route("/api/emergency-status", methods=["GET", "POST"])
@login_required
def emergency_status():

    if request.method == "POST":

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "status": "error",
                "message": "Valid JSON data is required"
            }), 400

    else:
        data = request.args

    required_fields = [
        "wind_speed",
        "visibility",
        "duration_hours"
    ]

    try:
        for field in required_fields:
            data_value = float(data[field])

            if data_value < 0:
                raise ValueError

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "status": "error",
            "message": "Enter valid non-negative weather values"
        }), 400

    result = emergency_manager.assess_conditions(
        wind_speed=float(data["wind_speed"]),
        visibility=float(data["visibility"]),
        duration_hours=float(data["duration_hours"])
    )

    if result["status"] == "Invalid":
        return jsonify({
            "status": "error",
            "data": result
        }), 400

    return jsonify({
        "status": "success",
        "data": result
    })


# -------------------- AI ADVISOR API --------------------

@app.route("/api/ai-advisor")
@login_required
def ai_advisor_status():

    reading = get_latest_energy_reading()

    if reading is None:
        return jsonify({
            "status": "error",
            "message": "No energy readings available"
        }), 404

    result = ai_advisor.generate_advice(
        temperature=float(reading["temperature"]),
        energy_consumption=float(reading["energy_consumption"]),
        solar_generation=float(reading["solar_generation"]),
        wind_generation=float(reading["wind_generation"]),
        battery_level=float(reading["battery_level"]),
        fuel_level=float(reading["fuel_level"])
    )

    return jsonify({
        "status": "success",
        "data": result
    })


# -------------------- SAVE ENERGY READINGS API --------------------

@app.route("/api/energy-readings", methods=["POST"])
@login_required
def add_energy_reading():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Valid JSON data is required"
        }), 400

    required_fields = [
        "temperature",
        "energy_consumption",
        "solar_generation",
        "wind_generation",
        "battery_level",
        "fuel_level"
    ]

    try:
        for field in required_fields:
            data[field] = float(data[field])

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "status": "error",
            "message": "All six fields must contain valid numbers"
        }), 400

    if not -100 <= data["temperature"] <= 60:
        return jsonify({
            "status": "error",
            "message": "Invalid temperature"
        }), 400

    if not 0 <= data["battery_level"] <= 100:
        return jsonify({
            "status": "error",
            "message": "Invalid battery level"
        }), 400

    if any(data[field] < 0 for field in [
        "energy_consumption",
        "solar_generation",
        "wind_generation",
        "fuel_level"
    ]):
        return jsonify({
            "status": "error",
            "message": "Energy and fuel values cannot be negative"
        }), 400

    if save_energy_reading(data):
        return jsonify({
            "status": "success",
            "message": "Energy reading saved successfully"
        }), 201

    return jsonify({
        "status": "error",
        "message": "Unable to save energy reading"
    }), 500


# -------------------- HEALTH CHECK API --------------------

@app.route("/api/health")
def health():
    return jsonify({
        "status": "success",
        "message": "Polar Energy Management System is running"
    })


# -------------------- APPLICATION START --------------------

if __name__ == "__main__":
    app.run(debug=True)
