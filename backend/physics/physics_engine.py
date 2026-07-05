from config import SENSOR_BOUNDS
from models.engine import Engine
from physics.degradation import DegradationModel
from physics.fuel import FuelModel
from physics.pressure import PressureModel
from physics.thermal import ThermalModel
from physics.vibration import VibrationModel


def _blend(model_value: float, sensor_value: float, trust_sensor: float = 0.4) -> float:
    return (model_value * (1.0 - trust_sensor)) + (sensor_value * trust_sensor)


class PhysicsEngine:
    """Runs one deterministic physics step and updates the engine in place."""

    def step(
        self,
        engine: Engine,
        validated_sensors: dict,
        delta_seconds: float = 1.0,
        wear_multiplier: float = 1.0,
    ):
        unit = int(validated_sensors.get("unit", engine.unit))
        cycle = int(validated_sensors.get("cycle", engine.cycle + 1))
        op1 = float(validated_sensors.get("op1", engine.op1))
        op2 = float(validated_sensors.get("op2", engine.op2))
        op3 = float(validated_sensors.get("op3", engine.op3))

        T2 = float(validated_sensors.get("T2", engine.T2))
        ambient_celsius = (T2 - 491.67) * 5.0 / 9.0
        altitude = max(0.0, op1)
        humidity = 50.0 + (op2 * 40.0)
        engine.environment.update(T2, humidity, altitude)

        load_factor = max(0.5, min(1.15, op3 / 100.0))
        wear_fraction = engine.bearings.wear
        compressor_eff = max(0.65, engine.compressor.efficiency * (1.0 - wear_fraction * 0.12))
        cooling_eff = engine.combustion.cooling_efficiency

        commanded_Nc = validated_sensors.get("Nc", SENSOR_BOUNDS["Nc"]["default"])
        Nc_model = _blend(commanded_Nc, 8600.0 + load_factor * 650.0 - altitude * 0.004, 0.55)
        Nf_model = _blend(
            validated_sensors.get("Nf", SENSOR_BOUNDS["Nf"]["default"]),
            2200.0 + load_factor * 250.0,
            0.55,
        )

        derived_fuel_flow = FuelModel.calculate_fuel_flow(
            throttle=op3,
            Nc=Nc_model,
            efficiency=engine.combustion.efficiency,
            demand_factor=1.0,
        )

        T24_model = ThermalModel.calculate_temperature(
            current_temp=engine.T24,
            fuel_flow=derived_fuel_flow * 0.38,
            Nc=Nc_model,
            ambient_temp=T2,
            cooling_efficiency=cooling_eff,
        )
        T30_model = ThermalModel.calculate_temperature(
            current_temp=engine.T30,
            fuel_flow=derived_fuel_flow,
            Nc=Nc_model,
            ambient_temp=T24_model,
            cooling_efficiency=cooling_eff,
        )
        T50_model = ThermalModel.calculate_temperature(
            current_temp=engine.T50,
            fuel_flow=derived_fuel_flow * 0.58,
            Nc=Nc_model * 0.86,
            ambient_temp=T24_model,
            cooling_efficiency=min(1.0, cooling_eff + 0.08),
        )

        P2_model = engine.environment.ambient_pressure
        P15_model = PressureModel.calculate_stage_pressure(P2_model, Nc_model * 0.72, compressor_eff, load_factor * 0.48)
        P30_model = PressureModel.calculate_stage_pressure(P2_model, Nc_model, compressor_eff, load_factor)

        BPR_model = max(5.0, 8.6 - wear_fraction * 1.2 + (1.0 - load_factor) * 0.6)
        Ps30_model = PressureModel.calculate_static_pressure(P30_model, BPR_model)

        NRf_model = Nf_model * (1.0 + altitude / 200000.0)
        NRc_model = Nc_model * (0.895 + load_factor * 0.01)
        W31_model = 35.5 + derived_fuel_flow * 0.95 + load_factor * 1.8
        W32_model = 21.5 + derived_fuel_flow * 0.42 + load_factor * 0.8
        farB_model = FuelModel.calculate_far(derived_fuel_flow, W31_model + W32_model)
        phi_model = 500.0 + derived_fuel_flow * 7.8 + load_factor * 9.0 - wear_fraction * 16.0
        htBleed_model = 320.0 + load_factor * 55.0 + altitude / 2500.0
        epr_model = P30_model / max(1.0, P2_model)

        telemetry = {
            "unit": unit,
            "cycle": cycle,
            "op1": op1,
            "op2": op2,
            "op3": op3,
            "T2": T2,
            "T24": _blend(T24_model, float(validated_sensors.get("T24", T24_model)), 0.45),
            "T30": _blend(T30_model, float(validated_sensors.get("T30", T30_model)), 0.45),
            "T50": _blend(T50_model, float(validated_sensors.get("T50", T50_model)), 0.45),
            "P2": _blend(P2_model, float(validated_sensors.get("P2", P2_model)), 0.55),
            "P15": _blend(P15_model, float(validated_sensors.get("P15", P15_model)), 0.45),
            "P30": _blend(P30_model, float(validated_sensors.get("P30", P30_model)), 0.4),
            "Nf": _blend(Nf_model, float(validated_sensors.get("Nf", Nf_model)), 0.5),
            "Nc": _blend(Nc_model, float(validated_sensors.get("Nc", Nc_model)), 0.5),
            "epr": _blend(epr_model, float(validated_sensors.get("epr", epr_model)), 0.45),
            "Ps30": _blend(Ps30_model, float(validated_sensors.get("Ps30", Ps30_model)), 0.45),
            "phi": _blend(phi_model, float(validated_sensors.get("phi", phi_model)), 0.4),
            "NRf": _blend(NRf_model, float(validated_sensors.get("NRf", NRf_model)), 0.4),
            "NRc": _blend(NRc_model, float(validated_sensors.get("NRc", NRc_model)), 0.4),
            "BPR": _blend(BPR_model, float(validated_sensors.get("BPR", BPR_model)), 0.35),
            "farB": _blend(farB_model, float(validated_sensors.get("farB", farB_model)), 0.35),
            "htBleed": _blend(htBleed_model, float(validated_sensors.get("htBleed", htBleed_model)), 0.35),
            "Nf_dmd": float(validated_sensors.get("Nf_dmd", 2388.0)),
            "PCNfR_dmd": float(validated_sensors.get("PCNfR_dmd", 100.0)),
            "W31": _blend(W31_model, float(validated_sensors.get("W31", W31_model)), 0.35),
            "W32": _blend(W32_model, float(validated_sensors.get("W32", W32_model)), 0.35),
        }

        derived_oil_pressure = max(5.0, telemetry["Ps30"] * 1.18 * max(0.72, 1.0 - wear_fraction * 0.12))
        bearing_temp = max(ambient_celsius, (telemetry["T24"] - 491.67) * 5.0 / 9.0 + wear_fraction * 18.0)
        vibration = VibrationModel.calculate_vibration(telemetry["Nc"], bearing_temp, wear_fraction)
        oil_temp = ThermalModel.calculate_oil_temperature(
            turbine_temp=(telemetry["T50"] - 491.67) * 5.0 / 9.0,
            ambient_temp=ambient_celsius,
            oil_pressure=derived_oil_pressure,
        )

        wear_increment = DegradationModel.calculate_wear_increment(
            T30=telemetry["T30"],
            vibration=vibration,
            Nc=telemetry["Nc"],
            Ps30=telemetry["Ps30"],
            delta_seconds=delta_seconds,
            wear_rate_multiplier=wear_multiplier,
        )
        wear_fraction = min(1.0, wear_fraction + wear_increment)
        compressor_eff = max(0.65, compressor_eff - wear_increment * 3.5)
        combustion_eff = max(0.8, engine.combustion.efficiency - wear_increment * 1.1)
        turbine_eff = max(0.72, engine.turbine.efficiency - wear_increment * 1.3)
        cooling_eff = max(0.72, engine.combustion.cooling_efficiency - wear_increment * 0.9)
        torque = max(0.0, (telemetry["T30"] * 1.45) - (telemetry["Nc"] * 0.05))

        engine.environment.update(telemetry["T2"], humidity, altitude)
        engine.compressor.update(telemetry["Nc"], telemetry["P30"], telemetry["T24"], compressor_eff, wear_fraction)
        engine.combustion.update(
            telemetry["T30"],
            telemetry["phi"],
            derived_fuel_flow,
            combustion_eff,
            cooling_eff,
        )
        engine.turbine.update(turbine_eff, torque, telemetry["T50"])
        engine.bearings.update(vibration, bearing_temp, telemetry["Ps30"], oil_temp, wear_fraction)
        engine.apply_telemetry(telemetry)
        engine.update_running_hours(delta_seconds)
