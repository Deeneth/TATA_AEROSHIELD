class Environment:
    def __init__(self, T2: float = 518.67, humidity: float = 50.0, altitude: float = 0.0):
        self.T2 = T2
        self.humidity = humidity
        self.altitude = altitude

    @property
    def ambient_pressure(self) -> float:
        altitude = max(0.0, min(self.altitude, 80000.0))
        ambient = 14.696 * (1.0 - 6.8756e-6 * altitude) ** 5.25588
        return max(0.1, ambient)

    @property
    def ambient_celsius(self) -> float:
        return (self.T2 - 491.67) * 5.0 / 9.0

    def update(self, T2: float, humidity: float, altitude: float):
        self.T2 = T2
        self.humidity = max(0.0, min(100.0, humidity))
        self.altitude = max(0.0, altitude)

    def update_from_celsius(self, ambient_celsius: float, humidity: float, altitude: float):
        T2 = (ambient_celsius * 9.0 / 5.0) + 491.67
        self.update(T2, humidity, altitude)

    def get_state(self) -> dict:
        return {
            "T2": self.T2,
            "ambient_temp": self.ambient_celsius,
            "humidity": self.humidity,
            "altitude": self.altitude,
            "ambient_pressure": self.ambient_pressure,
        }
