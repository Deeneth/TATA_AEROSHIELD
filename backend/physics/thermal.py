class ThermalModel:
    @staticmethod
    def calculate_temperature(
        current_temp: float,
        fuel_flow: float,
        Nc: float,
        ambient_temp: float,
        cooling_efficiency: float = 1.0,
    ) -> float:
        heat_produced = 12.0 * fuel_flow + 0.000006 * (Nc ** 1.32)
        cooling_gain = max(0.35, cooling_efficiency) * (current_temp - ambient_temp) * 0.055
        target_temp = ambient_temp + heat_produced / max(0.04, 0.08 * cooling_efficiency)
        new_temp = current_temp + 0.08 * (target_temp - current_temp) - cooling_gain * 0.03
        return max(ambient_temp, new_temp)

    @staticmethod
    def calculate_oil_temperature(turbine_temp: float, ambient_temp: float, oil_pressure: float) -> float:
        pressure_cooling = max(0.4, oil_pressure / 60.0)
        return ambient_temp + (turbine_temp - ambient_temp) * (0.28 / pressure_cooling)
