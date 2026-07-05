"""Configuration constants and paths for the AeroShield project."""

# Sliding window
WINDOW_SIZE = 30

# RUL clipping
MAX_RUL = 125

# Data splits
TRAIN_SPLIT = 0.70
VAL_SPLIT = 0.15
TEST_SPLIT = 0.15

# Health & anomaly thresholds
HEALTH_THRESHOLD = 70.0
ANOMALY_RECON_THRESHOLD = 0.5

# Edge constraints
EDGE_LATENCY_BUDGET_MS = 50
BANDWIDTH_BUDGET_KBPS = 5

# Performance targets
MODEL_ACCURACY_TARGET = 0.92
F1_TARGET = 0.90
FALSE_POSITIVE_RATE_MAX = 0.05

# DATASET DEPENDENT
ENGINE_ID_COLUMN = "unit"
CYCLE_COLUMN = "cycle"
RUL_COLUMN = "RUL"
OP_MODE_COLUMN = "op1"

# DATASET DEPENDENT
SENSOR_COLUMNS = [
    "T2", "T24", "T30", "T50",
    "P2", "P15", "P30",
    "Nf", "Nc", "epr", "Ps30", "phi",
    "NRf", "NRc", "BPR", "farB", "htBleed",
    "Nf_dmd", "PCNfR_dmd", "W31", "W32"
]

# DATASET DEPENDENT
ALL_COLUMNS = [
    "unit", "cycle", "op1", "op2", "op3",
    "T2", "T24", "T30", "T50",
    "P2", "P15", "P30",
    "Nf", "Nc", "epr", "Ps30", "phi",
    "NRf", "NRc", "BPR", "farB", "htBleed",
    "Nf_dmd", "PCNfR_dmd", "W31", "W32"
]

# DATASET DEPENDENT
DEGRADATION_COLUMNS = [
    "fan_eff_mod", "fan_flow_mod",
    "LPC_eff_mod", "LPC_flow_mod",
    "HPC_eff_mod", "HPC_flow_mod",
    "HPT_eff_mod", "HPT_flow_mod",
    "LPT_eff_mod", "LPT_flow_mod"
]

NUM_SENSORS = len(SENSOR_COLUMNS)
