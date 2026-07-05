class PressureModel:
    @staticmethod
    def calculate_stage_pressure(ambient_pressure: float, Nc: float, efficiency: float, load_factor: float) -> float:
        nominal_Nc = 15000.0
        pressure_ratio = 1.0 + efficiency * load_factor * ((Nc / nominal_Nc) ** 1.55) * 2.45
        outlet_pressure = ambient_pressure * pressure_ratio
        return max(ambient_pressure, outlet_pressure)

    @staticmethod
    def calculate_static_pressure(total_pressure: float, bypass_ratio: float) -> float:
        static_fraction = 0.082 + (bypass_ratio - 8.0) * 0.002
        return max(0.1, total_pressure * max(0.05, static_fraction))
