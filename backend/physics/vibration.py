class VibrationModel:
    @staticmethod
    def calculate_vibration(Nc: float, bearing_temp: float, wear_fraction: float) -> float:
        nominal_Nc = 15000.0
        base_vibration = 0.45
        nc_factor = 1.6 * ((Nc / nominal_Nc) ** 2)
        temp_factor = 0.0045 * max(0.0, bearing_temp - 40.0)
        wear_factor = 3.4 * (max(0.0, wear_fraction) ** 1.45)
        return max(0.05, base_vibration + nc_factor + temp_factor + wear_factor)
