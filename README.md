# AeroShield - Turbofan Digital Twin & Real-Time Dashboard

This project is a multi-subsystem Digital Twin Simulator for aerospace turbofan engines, paired with a React real-time telemetry dashboard.

## Project Structure

```text
AeroShield-DigitalTwin/
│
├── README.md                          # Top-level: how to run backend + frontend
├── pyrefly.toml
│
├── backend/                            # ── DIGITAL TWIN + API ──
│   ├── main.py                         # Standalone CLI sim loop (optional, not used in demo)
│   ├── config.py                       # Central thresholds/params
│   ├── migrate_db.py
│   ├── requirements.txt
│   ├── README.md
│   │
│   ├── api/
│   │   └── server.py                   # FastAPI bridge: REST + WebSocket for frontend
│   │
│   ├── digital_twin/                   # Virtual engine state + sync loop
│   │   ├── __init__.py
│   │   ├── twin.py
│   │   ├── synchronization.py          # Ties sensors -> Edge AI -> physics -> DB
│   │   └── state_manager.py
│   │
│   ├── physics/                        # Thermodynamics / physical equations
│   │   ├── __init__.py
│   │   ├── physics_engine.py
│   │   ├── thermal.py
│   │   ├── pressure.py
│   │   ├── fuel.py
│   │   ├── vibration.py
│   │   └── degradation.py
│   │
│   ├── models/                         # Subsystem state objects
│   │   ├── __init__.py
│   │   ├── engine.py
│   │   ├── compressor.py
│   │   ├── turbine.py
│   │   ├── combustion.py
│   │   ├── bearings.py
│   │   └── environment.py
│   │
│   ├── sensors/                        # Telemetry input (simulated/dataset replay)
│   │   ├── __init__.py
│   │   ├── simulator.py
│   │   ├── dataset_reader.py
│   │   ├── scenario_generator.py
│   │   └── sensor_manager.py
│   │
│   ├── storage/                        # SQLite persistence
│   │   ├── __init__.py
│   │   ├── database.py
│   │   └── logger.py
│   │
│   ├── visualization/                  # (Legacy) Streamlit dashboard — internal debug only
│   │   ├── __init__.py
│   │   ├── dashboard.py
│   │   ├── gauges.py
│   │   └── graphs.py
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_physics.py
│   │   ├── test_sensors.py
│   │   └── test_inference.py
│   │
│   └── edge_ai/                        # ── EDGE AI (renamed from "AeroShield - 2") ──
│       ├── README.md
│       ├── requirements.txt
│       │
│       ├── data/
│       │   ├── raw/                    # NASA C-MAPPS raw .txt files
│       │   └── processed/              # Cleaned/feature-engineered CSVs
│       │
│       ├── models/
│       │   └── edge/
│       │       ├── cnn_lstm.pt         # Doctor 1: RUL predictor
│       │       ├── autoencoder.pt      # Doctor 2: Anomaly detector
│       │       ├── scaler.pkl
│       │       └── anomaly_threshold.txt
│       │
│       ├── src/
│       │   ├── config.py
│       │   ├── data_loader.py
│       │   ├── data_pipeline.py
│       │   ├── feature_engineering.py
│       │   ├── train_health_model.py
│       │   ├── train_classifier.py
│       │   ├── condition_logic.py      # Condition Gate logic
│       │   ├── inference.py            # InferencePipeline
│       │   └── run_training.py
│       │
│       └── tests/
│           └── test_pipeline.py
│
└── frontend/                            # ── React Telemetry Dashboard ──
    ├── README.md
    ├── package.json
    ├── package-lock.json
    ├── vite.config.js
    ├── index.html
    │
    ├── public/
    │   ├── favicon.svg
    │   └── icons.svg
    │
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── App.css
        ├── index.css
        │
        ├── assets/
        ├── context/
        │   └── ThemeContext.jsx
        │
        ├── services/
        │   └── api.js                  # Backend API + WebSocket client
        │
        ├── hooks/
        │   └── useTelemetry.js         # Live data hook
        │
        ├── data/
        │   └── mockData.js             # Fallback data
        │
        ├── components/
        │   ├── Navbar.jsx
        │   ├── Sidebar.jsx
        │   ├── SensorCard.jsx
        │   ├── StatsCard.jsx
        │   ├── EngineHealthChart.jsx
        │   ├── SensorTrendsChart.jsx
        │   ├── RecentAlerts.jsx
        │   └── MaintenanceTable.jsx
        │
        └── pages/
            ├── DashboardPage.jsx        # LIVE
            ├── SensorsPage.jsx          # LIVE
            ├── AlertsPage.jsx           # LIVE
            ├── DigitalTwinPage.jsx      # LIVE
            ├── AnalyticsPage.jsx        # mock
            ├── MaintenancePage.jsx      # mock
            ├── SettingsPage.jsx         # mock
            └── TodoPage.jsx             # mock
```


## How to Run

### Prerequisite
* Ensure Python 3.11+ is installed.
* Ensure Node.js (v18+) is installed.

---

### Step 1: Run the Backend (FastAPI Server)

1. Open a terminal and navigate to the `backend` folder:
   ```bash
   cd backend
   ```
2. Install the python dependencies (if not already installed):
   ```bash
   py -m pip install fastapi uvicorn websockets pandas numpy torch scikit-learn joblib
   ```
3. Run the API server:
   ```bash
   py api/server.py
   ```
   *The server will start at: `http://localhost:8000`*

4. (Optional) Run the main standalone sync-loop simulator:
   ```bash
   py main.py
   ```

---

### Step 2: Run the Frontend (React Vite Dashboard)

1. Open a new terminal and navigate to the `frontend` folder:
   ```bash
   cd frontend
   ```
2. Install node dependencies (if not already installed):
   ```bash
   npm install
   ```
3. Run the frontend development server:
   ```bash
   npm run dev
   ```
   *The dashboard will be available at: `http://localhost:5173/`*
