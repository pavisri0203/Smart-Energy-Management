# ❄️ Polar EMS
## AI-Driven Smart Energy Management System for Polar Research Stations

Polar EMS is a web-based energy management system designed to monitor, analyze, and optimize energy resources in polar research stations.

The system provides energy monitoring, AI-based demand prediction, renewable energy optimization, battery and fuel management, weather monitoring, and emergency decision support.

## 🚀 Key Features

- **Dashboard:** Overview of energy consumption and system status.
- **Energy Monitoring:** Monitor and manage energy readings.
- **Weather Monitoring:** View weather information for McMurdo Station, Antarctica.
- **AI Energy Prediction:** Estimate future energy demand using machine learning.
- **Renewable Energy Optimization:** Analyze solar and wind energy availability.
- **Battery Management:** Monitor battery level and status.
- **Fuel Management:** Track fuel availability and estimated usage.
- **Emergency Mode:** Evaluate emergency conditions.
- **AI Advisor:** Provide energy management recommendations.
- **Energy Reports:** View historical readings and energy analytics.
- **System Health:** Check application and service status.
- **System Alerts:** Identify critical conditions and warnings.

## 🛠️ Technologies Used

- Python
- Flask
- MySQL
- HTML
- CSS
- JavaScript
- Scikit-learn
- Open-Meteo Weather API

## 📂 Project Structure

```text
Smart-Energy-Management/
│
├── app.py
├── modules/
├── static/
│   ├── css/
│   └── js/
├── templates/
├── README.md
└── LICENSE
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/pavisri0203/Smart-Energy-Management.git
cd Smart-Energy-Management
```

### 2. Install dependencies

Install the required Python packages used by the project.

### 3. Configure environment variables

Set the required environment variables:

- `SECRET_KEY`
- `MYSQL_PASSWORD`

Do not publish passwords or secret keys in the repository.

### 4. Configure MySQL

Create and configure the MySQL database according to the application's database configuration.

### 5. Run the application

```bash
python3 app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## 🌍 Weather Data

Weather information is retrieved from the Open-Meteo API for McMurdo Station, Antarctica. These are weather-model estimates, not readings from physical station sensors.

## 🔐 Security

The application includes user authentication and protected pages. Environment secrets and database credentials should be configured locally and must not be committed to GitHub.

## 👩‍💻 Developer

**Pavisri P**

Information Technology Student

---

⭐ If you find this project interesting, feel free to explore the repository!
