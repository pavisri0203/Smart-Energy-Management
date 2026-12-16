
import os
from datetime import datetime, timedelta

from flask import (
    Flask, render_template, jsonify, request,
    redirect, url_for, flash
)

from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)

from flask_wtf.csrf import CSRFProtect, CSRFError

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
    get_db_connection,
    save_energy_reading,
    get_latest_energy_reading,
    get_historical_energy_readings
)


app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY environment variable is required")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)
app.config["SESSION_REFRESH_EACH_REQUEST"] = True

app.config["WTF_CSRF_ENABLED"] = True
app.config["WTF_CSRF_TIME_LIMIT"] = 3600

csrf = CSRFProtect(app)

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


@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    if request.path.startswith("/api/"):
        return jsonify({
            "status": "error",
            "message": "CSRF token validation failed"
        }), 400

    return "CSRF token validation failed", 400


# ---------------- AUTHENTICATION ----------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("register"))

        if len(username) > 100 or len(email) > 150:
            flash("Input length is too long.", "error")
            return redirect(url_for("register"))

        if "@" not in email:
            flash("Enter a valid email address.", "error")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("register"))

        result = register_user(username, email, password)

        if result:
            flash("Registration successful. Please login.", "success")
            return redirect(url_for("login"))

        flash("Email already exists or registration failed.", "error")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        user = authenticate_user(email, password)

        if user:
            login_user(user)
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ---------------- PAGE ROUTES ----------------

@app.route("/")
@login_required
def dashboard():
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


@app.route("/reports")
@login_required
def reports():
    return render_template("reports.html")


@app.route("/health")
@login_required
def health_page():
    return render_template("health.html")


@app.route("/alerts")
@login_required
def alerts_page():
    return render_template("alerts.html")


# ---------------- WEATHER API ----------------

@app.route("/api/live-weather")
@login_required
def live_weather():
    try:
        data = weather_service.get_current_weather()

        return jsonify({
            "status": "success",
            "data": data
        })

    except Exception as error:
        app.logger.exception("Live weather API failed")
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ---------------- SYSTEM STATUS ----------------

@app.route("/api/system-status")
@login_required
def system_status():
    try:
        reading = get_latest_energy_reading()

        if not reading:
            return jsonify({
                "status": "error",
                "message": "No energy readings available"
            }), 404

        return jsonify({
            "status": "success",
            "data": reading
        })

    except Exception as error:
        app.logger.exception("System status API failed")
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ---------------- LATEST READING ----------------

@app.route("/api/latest-reading")
@login_required
def latest_reading():
    try:
        reading = get_latest_energy_reading()

        if not reading:
            return jsonify({
                "status": "error",
                "message": "No readings found"
            }), 404

        return jsonify({
            "status": "success",
            "data": reading
        })

    except Exception as error:
        app.logger.exception("Latest reading API failed")
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ---------------- HISTORICAL READINGS ----------------

@app.route("/api/historical-readings")
@login_required
def historical_readings():
    try:
        limit = request.args.get("limit", 1000, type=int)
        limit = max(1, min(limit, 5000))

        readings = get_historical_energy_readings(limit)

        formatted_readings = []

        for row in readings:
            formatted_readings.append({
                "temperature": float(row["temperature"] or 0),
                "energy_consumption": float(
                    row["energy_consumption"] or 0
                ),
                "solar_generation": float(
                    row["solar_generation"] or 0
                ),
                "wind_generation": float(
                    row["wind_generation"] or 0
                ),
                "battery_level": float(row["battery_level"] or 0),
                "fuel_level": float(row["fuel_level"] or 0),
                "recorded_at": (
                    row["recorded_at"].strftime("%Y-%m-%d %H:%M:%S")
                    if row["recorded_at"] else None
                )
            })

        return jsonify({
            "status": "success",
            "total_records": len(formatted_readings),
            "data": formatted_readings
        })

    except Exception as error:
        app.logger.exception("Historical readings API failed")
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ---------------- DAILY ENERGY ANALYTICS ----------------

@app.route("/api/energy-analytics")
@login_required
def energy_analytics():
    try:
        start_date = request.args.get("start_date")
        end_date = request.args.get("end_date")

        start = None
        end = None

        if start_date:
            try:
                start = datetime.strptime(
                    start_date, "%Y-%m-%d"
                ).date()
            except ValueError:
                return jsonify({
                    "status": "error",
                    "message": "Invalid start_date. Use YYYY-MM-DD."
                }), 400

        if end_date:
            try:
                end = datetime.strptime(
                    end_date, "%Y-%m-%d"
                ).date()
            except ValueError:
                return jsonify({
                    "status": "error",
                    "message": "Invalid end_date. Use YYYY-MM-DD."
                }), 400

        if start and end and start > end:
            return jsonify({
                "status": "error",
                "message": "Start date cannot be after end date."
            }), 400

        readings = get_historical_energy_readings(5000)

        daily_data = {}

        for row in readings:
            recorded_at = row["recorded_at"]

            if not recorded_at:
                continue

            reading_date = recorded_at.date()

            if start and reading_date < start:
                continue

            if end and reading_date > end:
                continue

            date_key = reading_date.strftime("%Y-%m-%d")

            if date_key not in daily_data:
                daily_data[date_key] = {
                    "reading_count": 0,
                    "consumption": 0,
                    "solar": 0,
                    "wind": 0,
                    "battery": 0
                }

            daily_data[date_key]["reading_count"] += 1
            daily_data[date_key]["consumption"] += float(
                row["energy_consumption"] or 0
            )
            daily_data[date_key]["solar"] += float(
                row["solar_generation"] or 0
            )
            daily_data[date_key]["wind"] += float(
                row["wind_generation"] or 0
            )
            daily_data[date_key]["battery"] += float(
                row["battery_level"] or 0
            )

        result = []

        for date_key in sorted(daily_data):
            item = daily_data[date_key]
            count = item["reading_count"]

            result.append({
                "date": date_key,
                "reading_count": count,
                "average_consumption": round(
                    item["consumption"] / count, 2
                ),
                "average_solar_generation": round(
                    item["solar"] / count, 2
                ),
                "average_wind_generation": round(
                    item["wind"] / count, 2
                ),
                "average_battery_level": round(
                    item["battery"] / count, 2
                )
            })

        return jsonify({
            "status": "success",
            "total_days": len(result),
            "data": result
        })

    except Exception as error:
        app.logger.exception("Energy analytics API failed")
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ---------------- ENERGY PREDICTION ----------------

@app.route("/api/energy-prediction")
@login_required
def energy_prediction():
    try:
        reading = get_latest_energy_reading()

        if not reading:
            return jsonify({
                "status": "error",
                "message": "No energy readings available"
            }), 404

        predicted_demand = energy_predictor.predict_demand(
            temperature=float(reading["temperature"] or 0),
            current_demand=float(reading["energy_consumption"] or 0),
            solar_generation=float(reading["solar_generation"] or 0),
            wind_generation=float(reading["wind_generation"] or 0),
            battery_level=float(reading["battery_level"] or 0),
            fuel_level=float(reading["fuel_level"] or 0)
        )

        return jsonify({
            "status": "success",
            "data": {
                "current_demand": round(
                    float(reading["energy_consumption"] or 0), 2
                ),
                "predicted_demand": round(float(predicted_demand), 2),
                "solar_generation": round(
                    float(reading["solar_generation"] or 0), 2
                ),
                "wind_generation": round(
                    float(reading["wind_generation"] or 0), 2
                ),
                "training_samples": energy_predictor.training_samples,
                "model_status": energy_predictor.model_status,
                "is_trained": energy_predictor.is_trained
            }
        }), 200

    except (TypeError, ValueError, KeyError) as error:
        return jsonify({
            "status": "error",
            "message": f"Invalid energy reading: {str(error)}"
        }), 400

    except Exception as error:
        app.logger.exception("Energy prediction API failed")
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ---------------- RENEWABLE OPTIMIZATION ----------------

@app.route("/api/renewable-optimization")
@login_required
def renewable_optimization():
    try:
        reading = get_latest_energy_reading()

        if not reading:
            return jsonify({
                "status": "error",
                "message": "No energy readings available"
            }), 404

        result = renewable_optimizer.optimize_energy(
            solar=float(reading["solar_generation"] or 0),
            wind=float(reading["wind_generation"] or 0),
            demand=float(reading["energy_consumption"] or 0),
            battery_level=float(reading["battery_level"] or 0)
        )

        return jsonify({
            "status": "success",
            "data": result
        })

    except Exception as error:
        app.logger.exception("Renewable optimization API failed")
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ---------------- BATTERY MANAGEMENT ----------------

@app.route("/api/battery-status")
@login_required
def battery_status():
    try:
        reading = get_latest_energy_reading()

        if not reading:
            return jsonify({
                "status": "error",
                "message": "No energy readings available"
            }), 404

        battery_level = float(reading["battery_level"] or 0)
        temperature = float(reading["temperature"] or 0)

        # Correct method name: analyze_battery()
        result = battery_manager.analyze_battery(battery_level)

        result["temperature"] = temperature

        return jsonify({
            "status": "success",
            "data": result
        }), 200

    except Exception as error:
        app.logger.exception("Battery status API failed")
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ---------------- FUEL MANAGEMENT ----------------

@app.route("/api/fuel-status")
@login_required
def fuel_status():
    try:
        reading = get_latest_energy_reading()

        if not reading:
            return jsonify({
                "status": "error",
                "message": "No energy readings available"
            }), 404

        fuel_level = float(reading["fuel_level"] or 0)

        result = fuel_manager.analyze_fuel(fuel_level)

        return jsonify({
            "status": "success",
            "data": result
        }), 200

    except Exception as error:
        app.logger.exception("Fuel status API failed")
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500



# ---------------- EMERGENCY MANAGEMENT ----------------


@app.route("/api/emergency-status", methods=["GET", "POST"])
@login_required
def emergency_status():
    try:
        if request.method == "POST":
            data = request.get_json(silent=True) or {}

            wind_speed = data.get(
                "wind_speed", request.form.get("wind_speed", 0)
            )
            visibility = data.get(
                "visibility", request.form.get("visibility", 0)
            )
            duration = data.get(
                "duration_hours",
                data.get("duration", request.form.get("duration", 0))
            )
        else:
            wind_speed = request.args.get("wind_speed", 0)
            visibility = request.args.get("visibility", 0)
            duration = request.args.get(
                "duration_hours",
                request.args.get("duration", 0)
            )

        result = emergency_manager.assess_conditions(
            wind_speed,
            visibility,
            duration
        )

        if result.get("severity") == "Invalid":
            return jsonify({
                "status": "error",
                "message": result["warning"],
                "data": result
            }), 400

        return jsonify({
            "status": "success",
            "data": result
        }), 200

    except (TypeError, ValueError) as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

    except Exception as error:
        app.logger.exception("Emergency status API failed")
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500

# ---------------- AI ADVISOR ----------------

@app.route("/api/ai-advisor")
@login_required
def ai_advisor_api():
    try:
        reading = get_latest_energy_reading()

        if not reading:
            return jsonify({
                "status": "error",
                "message": "No energy readings available"
            }), 404

        temperature = float(reading.get("temperature", 0))
        energy_consumption = float(reading.get("consumption", 0))
        solar_generation = float(reading.get("solar_generation", reading.get("solar", 0)))
        wind_generation = float(reading.get("wind_generation", reading.get("wind", 0)))
        battery_level = float(reading.get("battery_level", reading.get("battery", 0)))
        fuel_level = float(reading.get("fuel_level", reading.get("fuel", 0)))

        result = ai_advisor.generate_advice(
            temperature,
            energy_consumption,
            solar_generation,
            wind_generation,
            battery_level,
            fuel_level
        )

        return jsonify({
            "status": "success",
            "data": result
        }), 200

    except Exception as error:
        app.logger.exception("AI advisor API failed")
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500

# ---------------- SAVE ENERGY READING ----------------

@app.route("/api/energy-readings", methods=["POST"])
@login_required
def energy_readings():
    try:
        data = request.get_json(silent=True) or {}

        required_fields = [
            "temperature",
            "energy_consumption",
            "solar_generation",
            "wind_generation",
            "battery_level",
            "fuel_level"
        ]

        for field in required_fields:
            if field not in data:
                return jsonify({
                    "status": "error",
                    "message": f"Missing field: {field}"
                }), 400

        try:
            temperature = float(data["temperature"])
            consumption = float(data["energy_consumption"])
            solar = float(data["solar_generation"])
            wind = float(data["wind_generation"])
            battery = float(data["battery_level"])
            fuel = float(data["fuel_level"])

        except (ValueError, TypeError):
            return jsonify({
                "status": "error",
                "message": "All readings must be numeric"
            }), 400

        values = [
            temperature,
            consumption,
            solar,
            wind,
            battery,
            fuel
        ]

        if not all(
            map(
                lambda value: (
                    value == value and abs(value) != float("inf")
                ),
                values
            )
        ):
            return jsonify({
                "status": "error",
                "message": "Invalid numeric values"
            }), 400

        if not -100 <= temperature <= 60:
            return jsonify({
                "status": "error",
                "message": "Temperature must be between -100 and 60"
            }), 400

        if min(consumption, solar, wind, fuel) < 0:
            return jsonify({
                "status": "error",
                "message": "Energy and fuel values cannot be negative"
            }), 400

        if not 0 <= battery <= 100:
            return jsonify({
                "status": "error",
                "message": "Battery level must be between 0 and 100"
            }), 400

        saved = save_energy_reading({
            "temperature": temperature,
            "energy_consumption": consumption,
            "solar_generation": solar,
            "wind_generation": wind,
            "battery_level": battery,
            "fuel_level": fuel
        })

        if not saved:
            return jsonify({
                "status": "error",
                "message": "Unable to save energy reading"
            }), 500

        return jsonify({
            "status": "success",
            "message": "Energy reading saved successfully"
        })

    except Exception as error:
        app.logger.exception("Save energy reading failed")
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


# ---------------- SYSTEM HEALTH CHECK ----------------

@app.route("/api/health")
@login_required
def health():

    health_status = {
        "application": {
            "status": "healthy",
            "message": "Polar EMS Flask application is running"
        },
        "database": {
            "status": "unhealthy",
            "message": "Database connection failed"
        },
        "weather_api": {
            "status": "unhealthy",
            "message": "Weather API unavailable"
        }
    }

    connection = None

    try:
        connection = get_db_connection()

        if connection and connection.is_connected():
            health_status["database"] = {
                "status": "healthy",
                "message": "MySQL database connected successfully"
            }

    except Exception as error:
        health_status["database"]["message"] = str(error)

    finally:
        if connection:
            connection.close()

    try:
        weather = weather_service.get_current_weather()

        if weather:
            health_status["weather_api"] = {
                "status": "healthy",
                "message": "Open-Meteo API connected successfully",
                "location": weather["location"],
                "data_type": weather["data_type"]
            }

    except Exception as error:
        health_status["weather_api"]["message"] = str(error)

    component_statuses = [
        health_status["application"]["status"],
        health_status["database"]["status"],
        health_status["weather_api"]["status"]
    ]

    if all(status == "healthy" for status in component_statuses):
        overall_status = "healthy"
    elif "healthy" in component_statuses:
        overall_status = "degraded"
    else:
        overall_status = "unhealthy"

    return jsonify({
        "status": overall_status,
        "application": "Polar EMS",
        "checked_at": datetime.now().isoformat(),
        "components": health_status
    })


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    app.run(debug=True)
