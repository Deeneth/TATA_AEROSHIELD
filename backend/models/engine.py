from datetime import datetime, timezone

from config import SENSOR_BOUNDS, TELEMETRY_COLUMNS
from models.bearings import Bearings
from models.combustion import CombustionChamber
from models.compressor import Compressor
from models.environment import Environment
from models.turbine import Turbine


class Engine:
    def __init__(self):
        self.compressor = Compressor()
        self.combustion = CombustionChamber()
        self.turbine = Turbine()
        self.bearings = Bearings()
        self.environment = Environment()

        self.running_hours = 0.0
        self.scenario_profile = "Normal Operation"

        for column in TELEMETRY_COLUMNS:
            default_value = SENSOR_BOUNDS[column]["default"]
            setattr(self, column, int(default_value) if column in {"unit", "cycle"} else float(default_value))

    def apply_telemetry(self, telemetry: dict):
        for column in TELEMETRY_COLUMNS:
            if column not in telemetry:
                continue
            value = telemetry[column]
            if column in {"unit", "cycle"}:
                setattr(self, column, int(value))
            else:
                setattr(self, column, float(value))

        if "running_hours" in telemetry:
            self.running_hours = float(telemetry["running_hours"])

    def get_state(self) -> dict:
        telemetry = {column: getattr(self, column) for column in TELEMETRY_COLUMNS}
        telemetry["timestamp"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        telemetry["running_hours"] = self.running_hours
        return telemetry

    def get_internal_state(self) -> dict:
        return {
            **self.compressor.get_state(),
            **self.combustion.get_state(),
            **self.turbine.get_state(),
            **self.bearings.get_state(),
            **self.environment.get_state(),
            "running_hours": self.running_hours,
            "scenario_profile": self.scenario_profile,
        }

    def update_running_hours(self, delta_seconds: float):
        self.running_hours += delta_seconds / 3600.0
