class Compressor:
    def __init__(self):
        self.Nc = 9050.0
        self.P30 = 550.0
        self.T24 = 642.0
        self.efficiency = 0.92
        self.wear = 0.0

    def update(
        self,
        Nc: float,
        P30: float,
        T24: float,
        efficiency: float,
        wear: float,
    ):
        self.Nc = max(0.0, Nc)
        self.P30 = max(0.1, P30)
        self.T24 = max(0.0, T24)
        self.efficiency = max(0.5, min(1.05, efficiency))
        self.wear = max(0.0, min(1.0, wear))

    def get_state(self) -> dict:
        return {
            "compressor_Nc": self.Nc,
            "compressor_P30": self.P30,
            "compressor_T24": self.T24,
            "compressor_efficiency": self.efficiency,
            "compressor_wear": self.wear,
        }
