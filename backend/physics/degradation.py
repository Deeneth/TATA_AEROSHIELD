from config import NOMINAL_LIMITS


class DegradationModel:
    @staticmethod
    def calculate_wear_increment(
        T30: float,
        vibration: float,
        Nc: float,
        Ps30: float,
        delta_seconds: float,
        wear_rate_multiplier: float = 1.0,
    ) -> float:
        temp_factor = max(0.0, T30 / NOMINAL_LIMITS["T30"])
        vibration_factor = max(0.0, vibration / 4.5)
        nc_factor = max(0.0, Nc / NOMINAL_LIMITS["Nc"])
        ps30_penalty = max(0.0, (NOMINAL_LIMITS["Ps30"] - Ps30) / NOMINAL_LIMITS["Ps30"])

        weighted_stress = (
            0.34 * temp_factor
            + 0.28 * vibration_factor
            + 0.2 * nc_factor
            + 0.18 * ps30_penalty
        )

        base_rate_per_second = (0.00018 / 3600.0) * wear_rate_multiplier
        return max(0.0, weighted_stress * base_rate_per_second * delta_seconds)
