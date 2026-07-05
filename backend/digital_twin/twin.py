from models.engine import Engine
from physics.physics_engine import PhysicsEngine


class DigitalTwin:
    def __init__(self):
        self.engine = Engine()
        self.physics = PhysicsEngine()

    def load_state(self, state: dict):
        if state:
            self.engine.apply_telemetry(state)

    def update(self, validated_sensors: dict, delta_seconds: float = 1.0, wear_multiplier: float = 1.0):
        self.physics.step(
            engine=self.engine,
            validated_sensors=validated_sensors,
            delta_seconds=delta_seconds,
            wear_multiplier=wear_multiplier,
        )

    def get_state(self) -> dict:
        return self.engine.get_state()

    def get_internal_metrics(self) -> dict:
        return self.engine.get_internal_state()

    def inject_maintenance(self):
        self.engine.compressor.wear = 0.0
        self.engine.compressor.efficiency = 0.92
        self.engine.combustion.efficiency = 0.98
        self.engine.combustion.cooling_efficiency = 1.0
        self.engine.turbine.efficiency = 0.9
        self.engine.bearings.wear = 0.0
        self.engine.bearings.Ps30 = 47.0
        self.engine.bearings.vibration = 1.0
