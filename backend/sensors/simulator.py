import math
import random

from sensors.scenario_generator import ScenarioGenerator


class SensorSimulator:
    def __init__(self):
        self.time_elapsed = 0.0
        self.throttle = 60.0
        self.scenario_generator = ScenarioGenerator()
        self.scenario_profile = "Normal Operation"
        self.current_scenario = self.scenario_generator.build_named_scenario(self.scenario_profile, throttle=self.throttle)

    def set_anomaly_mode(self, mode: str):
        # Backward-compatible alias used by the existing UI; now maps to physics scenarios.
        alias_map = {
            "none": "Normal Operation",
            "overheat": "Combustion Chamber Overheat",
            "oil_leak": "Lubrication Oil Leak",
            "high_vibration": "Bearing Wear",
            "sensor_failure": "Sensor Failure",
        }
        self.set_scenario_profile(alias_map.get(mode, mode))

    def set_scenario_profile(self, profile_name: str):
        self.scenario_profile = profile_name
        self.current_scenario = self.scenario_generator.build_named_scenario(
            profile_name,
            throttle=self.throttle,
        )

    def set_throttle(self, throttle: float):
        self.throttle = max(0.0, min(100.0, throttle))
        self.current_scenario = self.scenario_generator.build_named_scenario(
            self.scenario_profile,
            throttle=self.throttle,
        )

    def get_available_scenarios(self) -> list[str]:
        return self.scenario_generator.profile_names

    def generate_scenario_catalog(self, limit: int = 8000):
        return self.scenario_generator.generate_scenarios(limit=limit)

    def get_raw_readings(self, running_hours: float) -> dict:
        self.time_elapsed += 1.0
        cycle = int(self.time_elapsed)
        scenario = self.current_scenario
        load_factor = scenario.engine_load
        altitude = scenario.altitude
        humidity = scenario.humidity
        ambient_celsius = scenario.ambient_temperature
        ambient_rankine = (ambient_celsius * 9.0 / 5.0) + 491.67

        wear_drift = min(0.35, running_hours * 0.0008) + scenario.bearing_wear * 0.35
        compressor_eff = max(0.68, scenario.compressor_efficiency - wear_drift * 0.08)
        cooling_eff = scenario.cooling_efficiency
        fuel_bias = scenario.fuel_flow_factor
        oil_factor = scenario.oil_pressure_factor

        op1 = altitude
        op2 = (humidity - 50.0) / 40.0
        op3 = self.throttle

        P2 = max(5.0, 14.696 * (1.0 - 6.8756e-6 * altitude) ** 5.25588)
        P15 = P2 * (1.32 + compressor_eff * 0.22 + load_factor * 0.16)
        P30 = P2 * (20.8 + compressor_eff * 15.0 + load_factor * 1.4 - wear_drift * 2.6)

        Nf = 2200.0 + load_factor * 210.0 - altitude * 0.002
        Nc = 8500.0 + load_factor * 620.0 - altitude * 0.0045 - wear_drift * 120.0
        fuel_proxy = (2.6 + load_factor * 1.6) * fuel_bias

        T24 = ambient_rankine + 115.0 + load_factor * 34.0 + (1.0 - compressor_eff) * 32.0
        T30 = T24 + 890.0 + fuel_proxy * 26.0 - (cooling_eff - 0.8) * 36.0
        T50 = T30 - (175.0 + compressor_eff * 18.0) + wear_drift * 20.0

        if self.scenario_profile == "Combustion Chamber Overheat":
            T30 += 55.0 + (cycle % 45) * 1.2
            T50 += 40.0 + (cycle % 45) * 0.9
        elif self.scenario_profile == "Lubrication Oil Leak":
            P30 -= 8.0 + (cycle % 50) * 0.35
        elif self.scenario_profile == "Bearing Wear":
            Nc += 90.0 * math.sin(self.time_elapsed / 3.0)
            Nf += 30.0 * math.sin(self.time_elapsed / 3.0)
        elif self.scenario_profile == "Compressor Degradation":
            P30 -= 14.0
            T24 += 9.0
        elif self.scenario_profile == "Sensor Failure":
            T30 *= 1.0 + scenario.sensor_failure_bias * math.sin(self.time_elapsed / 5.0)
            P30 *= 1.0 - scenario.sensor_failure_bias * 0.6

        epr = P30 / max(P2, 1.0)
        Ps30 = P30 * (0.082 + load_factor * 0.003)
        phi = 505.0 + fuel_proxy * 7.0 + load_factor * 11.0 - wear_drift * 9.0
        NRf = Nf * (1.0 + altitude / 200000.0)
        NRc = Nc * 0.897
        BPR = 8.55 - wear_drift * 0.75 + (1.0 - load_factor) * 0.5
        farB = max(0.015, min(0.075, 0.024 + fuel_proxy * 0.0038))
        htBleed = 320.0 + load_factor * 48.0 + altitude / 3000.0
        Nf_dmd = 2388.0
        PCNfR_dmd = 100.0
        W31 = 35.5 + fuel_proxy * 1.25 + load_factor * 1.6
        W32 = 21.0 + fuel_proxy * 0.52 + load_factor * 0.8

        return {
            "unit": 1,
            "cycle": cycle,
            "op1": op1 + random.gauss(0.0, 25.0),
            "op2": op2 + random.gauss(0.0, 0.005),
            "op3": op3,
            "T2": ambient_rankine + random.gauss(0.0, 0.12),
            "T24": T24 + random.gauss(0.0, 0.55),
            "T30": T30 + random.gauss(0.0, 2.5),
            "T50": T50 + random.gauss(0.0, 1.8),
            "P2": P2 + random.gauss(0.0, 0.05),
            "P15": P15 + random.gauss(0.0, 0.08),
            "P30": P30 + random.gauss(0.0, 1.25),
            "Nf": Nf + random.gauss(0.0, 0.6),
            "Nc": Nc + random.gauss(0.0, 6.0),
            "epr": epr + random.gauss(0.0, 0.006),
            "Ps30": (Ps30 * oil_factor) + random.gauss(0.0, 0.18),
            "phi": phi + random.gauss(0.0, 0.9),
            "NRf": NRf + random.gauss(0.0, 0.6),
            "NRc": NRc + random.gauss(0.0, 5.0),
            "BPR": BPR + random.gauss(0.0, 0.025),
            "farB": farB + random.gauss(0.0, 0.0009),
            "htBleed": htBleed + float(random.randint(-1, 1)),
            "Nf_dmd": Nf_dmd,
            "PCNfR_dmd": PCNfR_dmd,
            "W31": W31 + random.gauss(0.0, 0.12),
            "W32": W32 + random.gauss(0.0, 0.1),
        }

    def reset(self):
        self.time_elapsed = 0.0
        self.throttle = 60.0
        self.scenario_profile = "Normal Operation"
        self.current_scenario = self.scenario_generator.build_named_scenario(self.scenario_profile, throttle=self.throttle)
