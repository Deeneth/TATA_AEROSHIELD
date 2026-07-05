class Turbine:
    def __init__(self):
        self.efficiency = 0.9
        self.torque = 0.0
        self.T50 = 1400.0

    def update(self, efficiency: float, torque: float, T50: float):
        self.efficiency = max(0.6, min(1.02, efficiency))
        self.torque = max(0.0, torque)
        self.T50 = max(0.0, T50)

    def get_state(self) -> dict:
        return {
            "turbine_efficiency": self.efficiency,
            "turbine_torque": self.torque,
            "turbine_T50": self.T50,
        }
