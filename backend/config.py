import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database configurations
DB_FILE = os.path.join(BASE_DIR, "digital_twin.db")

# Canonical telemetry schema shared with the AeroShield data pipeline.
# RUL is intentionally excluded because it is a downstream label, not live telemetry.
TELEMETRY_COLUMNS = [
    "unit",
    "cycle",
    "op1",
    "op2",
    "op3",
    "T2",
    "T24",
    "T30",
    "T50",
    "P2",
    "P15",
    "P30",
    "Nf",
    "Nc",
    "epr",
    "Ps30",
    "phi",
    "NRf",
    "NRc",
    "BPR",
    "farB",
    "htBleed",
    "Nf_dmd",
    "PCNfR_dmd",
    "W31",
    "W32",
]

DEFAULT_DATASET_FILE = os.path.join("edge_ai", "data", "processed", "test_FD001.csv")

# Simulation defaults
DEFAULT_SYNC_INTERVAL = 1.0
DEFAULT_RUNTIME_STATE = {
    "running": 0,
    "source_type": "Simulated Core",
    "simulation_speed": 1.0,
    "wear_multiplier": 1.0,
    "dataset_position": 0,
    "scenario_profile": "Normal Operation",
    "throttle": 60.0,
}

# Sensor range bounds for validation
SENSOR_BOUNDS = {
    "unit": {"min": 1.0, "max": 1000.0, "default": 1.0},
    "cycle": {"min": 1.0, "max": 100000.0, "default": 1.0},
    "op1": {"min": 0.0, "max": 45000.0, "default": 0.0},
    "op2": {"min": -1.0, "max": 1.0, "default": 0.0},
    "op3": {"min": 0.0, "max": 100.0, "default": 100.0},
    "T2": {"min": 450.0, "max": 650.0, "default": 518.67},
    "T24": {"min": 500.0, "max": 800.0, "default": 642.0},
    "T30": {"min": 1200.0, "max": 2000.0, "default": 1590.0},
    "T50": {"min": 1000.0, "max": 1800.0, "default": 1400.0},
    "P2": {"min": 5.0, "max": 20.0, "default": 14.62},
    "P15": {"min": 10.0, "max": 40.0, "default": 21.61},
    "P30": {"min": 350.0, "max": 700.0, "default": 550.0},
    "Nf": {"min": 1500.0, "max": 4000.0, "default": 2388.0},
    "Nc": {"min": 7500.0, "max": 10500.0, "default": 9050.0},
    "epr": {"min": 0.8, "max": 2.0, "default": 1.02},
    "Ps30": {"min": 25.0, "max": 60.0, "default": 47.0},
    "phi": {"min": 450.0, "max": 600.0, "default": 520.0},
    "NRf": {"min": 1500.0, "max": 4000.0, "default": 2388.0},
    "NRc": {"min": 7000.0, "max": 9000.0, "default": 8100.0},
    "BPR": {"min": 5.0, "max": 12.0, "default": 8.4},
    "farB": {"min": 0.01, "max": 0.08, "default": 0.03},
    "htBleed": {"min": 250.0, "max": 450.0, "default": 330.0},
    "Nf_dmd": {"min": 2000.0, "max": 3000.0, "default": 2388.0},
    "PCNfR_dmd": {"min": 50.0, "max": 150.0, "default": 100.0},
    "W31": {"min": 30.0, "max": 50.0, "default": 38.5},
    "W32": {"min": 15.0, "max": 30.0, "default": 23.0},
}

# Physical event thresholds for dashboard alerts
THRESHOLDS = {
    "T30_high": 1612.0,
    "T50_high": 1435.0,
    "P30_low": 549.5,
    "oil_pressure_low": 35.0,
    "vibration_high": 4.2,
    "compressor_efficiency_low": 0.7,
}

# Nominal limits used for wear and normalization
NOMINAL_LIMITS = {
    "Nc": 9050.0,
    "T30": 1590.0,
    "T50": 1400.0,
    "Ps30": 47.0,
    "vibration": 1.0,
}
