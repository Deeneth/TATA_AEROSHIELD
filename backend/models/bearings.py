class Bearings:
    def __init__(self):
        self.vibration = 1.0
        self.temperature = 40.0
        self.Ps30 = 47.0
        self.oil_temperature = 45.0
        self.wear = 0.0

    def update(
        self,
        vibration: float,
        temperature: float,
        Ps30: float,
        oil_temperature: float,
        wear: float,
    ):
        self.vibration = max(0.0, vibration)
        self.temperature = max(-50.0, temperature)
        self.Ps30 = max(0.0, Ps30)
        self.oil_temperature = max(-50.0, oil_temperature)
        self.wear = max(0.0, min(1.0, wear))

    @property
    def oil_pressure(self) -> float:
        return max(5.0, self.Ps30 * 1.18)

    def get_state(self) -> dict:
        return {
            "bearing_vibration": self.vibration,
            "bearing_temp": self.temperature,
            "Ps30": self.Ps30,
            "oil_pressure": self.oil_pressure,
            "oil_temp": self.oil_temperature,
            "bearing_wear": self.wear,
        }
