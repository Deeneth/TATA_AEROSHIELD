class CombustionChamber:
    def __init__(self):
        self.T30 = 1590.0
        self.phi = 521.0
        self.fuel_flow = 3.0
        self.efficiency = 0.98
        self.cooling_efficiency = 1.0

    def update(
        self,
        T30: float,
        phi: float,
        fuel_flow: float,
        efficiency: float,
        cooling_efficiency: float,
    ):
        self.T30 = max(0.0, T30)
        self.phi = max(0.0, phi)
        self.fuel_flow = max(0.0, fuel_flow)
        self.efficiency = max(0.7, min(1.05, efficiency))
        self.cooling_efficiency = max(0.5, min(1.1, cooling_efficiency))

    def get_state(self) -> dict:
        return {
            "combustion_T30": self.T30,
            "combustion_phi": self.phi,
            "combustion_fuel_flow": self.fuel_flow,
            "combustion_efficiency": self.efficiency,
            "cooling_efficiency": self.cooling_efficiency,
        }
