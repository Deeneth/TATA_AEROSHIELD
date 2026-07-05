# Aerospace Digital Twin

This project is a multi-subsystem Digital Twin Simulator for aerospace turbofan engines. It implements a complete end-to-end pipeline: synthetic and dataset-driven telemetry simulation, an anomaly-filtering sensor manager, a physics engine modeling thermal, pressure, fuel flow, bearing vibration, and degradation processes, database persistence, and a live Streamlit/Plotly dashboard for performance visualization.

## Architecture Diagram

```
Digital Twin Architecture
                +-----------------------+
                |  Sensor Input         |
                | (NASA Dataset/Random) |
                +----------+------------+
                           |
                           v
                 +-------------------+
                 | Sensor Manager    |
                 +---------+---------+
                           |
                           v
               +----------------------+
               | Physics Engine       |
               | Thermodynamics       |
               | Pressure Model       |
               | Fuel Consumption     |
               | Wear Calculation     |
               +----------+-----------+
                          |
                          v
                +----------------------+
                | Digital Twin State   |
                | Virtual Engine       |
                +----------+-----------+
                          |
        +-----------------+--------------------+
        |                 |                    |
        v                 v                    v
 Dashboard          Database/API         Edge AI Team
                                         (reads state)
```

## Features

1. **Multi-Subsystem Engine Modeling**: Fully separates parameters into Compressor, Combustion Chamber, Turbine, Bearings, Lubrication, and Environment systems.
2. **Robust Sensor Validation**: Detects and eliminates physical anomalies, sensor errors, and negative limits.
3. **Deep Physics Simulation**: Implements formulas for heat generation/dissipation, pressure calculation based on RPM and altitude, fuel rates, bearing wear, and oil degradation.
4. **State Differential Synchronization**: Track change deltas every second and maintain state consistency.
5. **SQLite Historic Storage**: Automatically saves all telemetry history and alert events for analysis by the Edge AI team.
6. **Streamlit Interactive Dashboard**: Real-time gauges, trend plots, alert notification banners, and failure injection toggles.

## Project Structure

```
DigitalTwinEngine/
├── main.py                     # Main synchronization loop & controller
├── config.py                   # Central parameters and thresholds
├── requirements.txt            # Package dependencies
│
├── models/                     # Subsystem state representations
│     ├── __init__.py
│     ├── engine.py             # Unified Engine object
│     ├── compressor.py         # Compressor metrics (RPM, Pressure)
│     ├── turbine.py            # Turbine metrics (Efficiency, Torque)
│     ├── combustion.py         # Combustion metrics (Temperature, Fuel Flow)
│     ├── environment.py        # Ambient conditions (Alt, Humidity, Temp)
│     └── bearings.py           # Bearings & lubrication metrics
│
├── physics/                    # Physical models & engine equations
│     ├── thermal.py            # Energy equations (Heat generation vs loss)
│     ├── pressure.py           # Compressor pressure rise scaling
│     ├── fuel.py               # Fuel flow rate model
│     ├── vibration.py          # Dynamic mechanical vibration calculations
│     ├── degradation.py        # Multi-factor bearing wear calculation
│     └── physics_engine.py     # Physics step orchestrator
│
├── sensors/                    # Input and data collection
│     ├── simulator.py          # Simulated telemetry generator with noise
│     ├── dataset_reader.py     # Replay handler for NASA engine datasets
│     └── sensor_manager.py     # Validation, outlier removal, smoothing
│
├── digital_twin/               # Virtual state management
│     ├── twin.py               # Digital Twin engine object wrapper
│     ├── synchronization.py    # Main synchronization tick handler
│     └── state_manager.py      # Tracks deltas and processes states
│
├── storage/                    # Database storage
│     ├── database.py           # SQLite connection & telemetry logging
│     └── logger.py             # Logging event handler
│
├── visualization/              # Streamlit Presentation Layer
│     ├── dashboard.py          # Web Dashboard main entry
│     ├── gauges.py             # Live gauge components
│     └── graphs.py             # Performance chart components
│
└── tests/                      # Verification testing suite
      ├── test_physics.py
      └── test_sensors.py
```

## Getting Started

### Prerequisites
- Python 3.12+ (suggested)
- `pip` package manager

### Installation

1. Install project dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the main simulator controller:
   ```bash
   py main.py
   ```

3. Launch the Streamlit dashboard:
   ```bash
   py -m streamlit run visualization/dashboard.py
   ```

## Edge AI Interface

For integration with the Edge AI and diagnostic teams, the virtual twin exposes a simple state API. You can read the engine state without knowing its internal implementation details:

```python
from digital_twin.twin import DigitalTwin

# Initialize Digital Twin
twin = DigitalTwin()

# Query the exact current state
state = twin.get_state()
print(state)
```

**Expected Return Format:**
```json
{
  "timestamp": "2026-07-01 19:26:00",
  "rpm": 12200.0,
  "temperature": 782.5,
  "pressure": 32.4,
  "fuel_flow": 2.8,
  "oil_pressure": 58.1,
  "vibration": 1.45,
  "health": 98.4,
  "running_hours": 12.5,
  "prediction": "Normal"
}
```

## Contributing
Please refer to the issue tracker to report bugs or submit feature proposals.
