from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class Scenario:
    name: str
    engine_load: float
    altitude: float
    ambient_temperature: float
    bearing_wear: float
    oil_pressure_factor: float
    cooling_efficiency: float
    fuel_flow_factor: float
    compressor_efficiency: float
    humidity: float
    throttle: float
    sensor_failure_bias: float = 0.0


class ScenarioGenerator:
    """Builds deterministic physics-based scenarios from realistic operating ranges."""

    PROFILE_DEFAULTS = {
        "Normal Operation": {
            "bearing_wear": 0.15,
            "oil_pressure_factor": 1.0,
            "cooling_efficiency": 1.0,
            "fuel_flow_factor": 1.0,
            "compressor_efficiency": 0.92,
            "sensor_failure_bias": 0.0,
        },
        "Combustion Chamber Overheat": {
            "bearing_wear": 0.25,
            "oil_pressure_factor": 0.95,
            "cooling_efficiency": 0.82,
            "fuel_flow_factor": 1.12,
            "compressor_efficiency": 0.9,
            "sensor_failure_bias": 0.0,
        },
        "Lubrication Oil Leak": {
            "bearing_wear": 0.35,
            "oil_pressure_factor": 0.72,
            "cooling_efficiency": 0.96,
            "fuel_flow_factor": 1.0,
            "compressor_efficiency": 0.9,
            "sensor_failure_bias": 0.0,
        },
        "Bearing Wear": {
            "bearing_wear": 0.7,
            "oil_pressure_factor": 0.88,
            "cooling_efficiency": 0.94,
            "fuel_flow_factor": 1.03,
            "compressor_efficiency": 0.87,
            "sensor_failure_bias": 0.0,
        },
        "Compressor Degradation": {
            "bearing_wear": 0.45,
            "oil_pressure_factor": 0.92,
            "cooling_efficiency": 0.9,
            "fuel_flow_factor": 1.06,
            "compressor_efficiency": 0.72,
            "sensor_failure_bias": 0.0,
        },
        "Sensor Failure": {
            "bearing_wear": 0.3,
            "oil_pressure_factor": 0.95,
            "cooling_efficiency": 0.98,
            "fuel_flow_factor": 1.0,
            "compressor_efficiency": 0.9,
            "sensor_failure_bias": 0.12,
        },
    }

    def __init__(self):
        self._axes = {
            "engine_load": [0.55, 0.7, 0.85, 1.0, 1.1],
            "altitude": [0.0, 5000.0, 10000.0, 20000.0, 30000.0],
            "ambient_temperature": [-10.0, 0.0, 15.0, 30.0],
            "bearing_wear": [0.1, 0.3, 0.55, 0.8],
            "oil_pressure_factor": [0.78, 0.92, 1.0],
            "cooling_efficiency": [0.82, 0.92, 1.0],
            "fuel_flow_factor": [0.92, 1.0, 1.08],
            "compressor_efficiency": [0.72, 0.84, 0.92],
            "humidity": [20.0, 50.0, 80.0],
            "throttle": [45.0, 60.0, 75.0, 90.0],
        }

    @property
    def profile_names(self) -> list[str]:
        return list(self.PROFILE_DEFAULTS.keys())

    def build_named_scenario(
        self,
        profile_name: str,
        *,
        throttle: float = 60.0,
        altitude: float = 0.0,
        ambient_temperature: float = 15.0,
        humidity: float = 50.0,
    ) -> Scenario:
        defaults = self.PROFILE_DEFAULTS.get(
            profile_name,
            self.PROFILE_DEFAULTS["Normal Operation"],
        )
        return Scenario(
            name=profile_name,
            engine_load=throttle / 100.0,
            altitude=altitude,
            ambient_temperature=ambient_temperature,
            bearing_wear=defaults["bearing_wear"],
            oil_pressure_factor=defaults["oil_pressure_factor"],
            cooling_efficiency=defaults["cooling_efficiency"],
            fuel_flow_factor=defaults["fuel_flow_factor"],
            compressor_efficiency=defaults["compressor_efficiency"],
            humidity=humidity,
            throttle=throttle,
            sensor_failure_bias=defaults["sensor_failure_bias"],
        )

    def generate_scenarios(self, limit: int = 8000) -> list[Scenario]:
        """Returns an evenly sampled deterministic scenario catalog."""
        profiles = self.profile_names
        full_space = list(
            product(
                profiles,
                self._axes["engine_load"],
                self._axes["altitude"],
                self._axes["ambient_temperature"],
                self._axes["bearing_wear"],
                self._axes["oil_pressure_factor"],
                self._axes["cooling_efficiency"],
                self._axes["fuel_flow_factor"],
                self._axes["compressor_efficiency"],
                self._axes["humidity"],
                self._axes["throttle"],
            )
        )
        if limit >= len(full_space):
            selected = full_space
        else:
            step = len(full_space) / float(limit)
            selected = [full_space[int(index * step)] for index in range(limit)]

        scenarios = []
        for idx, row in enumerate(selected, start=1):
            (
                profile_name,
                engine_load,
                altitude,
                ambient_temperature,
                bearing_wear,
                oil_pressure_factor,
                cooling_efficiency,
                fuel_flow_factor,
                compressor_efficiency,
                humidity,
                throttle,
            ) = row
            profile_defaults = self.PROFILE_DEFAULTS[profile_name]
            scenarios.append(
                Scenario(
                    name=f"{profile_name} #{idx}",
                    engine_load=engine_load,
                    altitude=altitude,
                    ambient_temperature=ambient_temperature,
                    bearing_wear=max(bearing_wear, profile_defaults["bearing_wear"]),
                    oil_pressure_factor=min(oil_pressure_factor, profile_defaults["oil_pressure_factor"]),
                    cooling_efficiency=min(cooling_efficiency, profile_defaults["cooling_efficiency"]),
                    fuel_flow_factor=max(fuel_flow_factor, profile_defaults["fuel_flow_factor"]),
                    compressor_efficiency=min(compressor_efficiency, profile_defaults["compressor_efficiency"]),
                    humidity=humidity,
                    throttle=throttle,
                    sensor_failure_bias=profile_defaults["sensor_failure_bias"],
                )
            )
        return scenarios
