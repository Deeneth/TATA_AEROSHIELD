import unittest
from physics.thermal import ThermalModel
from physics.pressure import PressureModel
from physics.vibration import VibrationModel
from physics.degradation import DegradationModel

class TestPhysicsModels(unittest.TestCase):
    def test_thermal_model(self):
        # Normal running heating test (using high fuel flow to ensure target temp > 600.0)
        new_temp = ThermalModel.calculate_temperature(
            current_temp=600.0,
            fuel_flow=4.0,
            Nc=12000.0,
            ambient_temp=15.0,
            cooling_efficiency=1.0
        )
        self.assertGreater(new_temp, 600.0)

        # Engine idle/cooling test (if temp is high but fuel flow & Nc are low)
        cooled_temp = ThermalModel.calculate_temperature(
            current_temp=900.0,
            fuel_flow=0.0,
            Nc=0.0,
            ambient_temp=15.0,
            cooling_efficiency=1.0
        )
        self.assertLess(cooled_temp, 900.0)
        self.assertGreaterEqual(cooled_temp, 15.0)

    def test_pressure_model(self):
        # Pressure should rise at high Nc
        p_outlet_low = PressureModel.calculate_stage_pressure(ambient_pressure=14.7, Nc=5000.0, efficiency=0.85, load_factor=0.55)
        p_outlet_high = PressureModel.calculate_stage_pressure(ambient_pressure=14.7, Nc=15000.0, efficiency=0.85, load_factor=0.55)
        self.assertGreater(p_outlet_high, p_outlet_low)

    def test_vibration_model(self):
        # Vibration increases as wear_fraction increases
        vib_healthy = VibrationModel.calculate_vibration(Nc=12000.0, bearing_temp=50.0, wear_fraction=0.0)
        vib_degraded = VibrationModel.calculate_vibration(Nc=12000.0, bearing_temp=50.0, wear_fraction=0.8)
        self.assertGreater(vib_degraded, vib_healthy)

    def test_degradation_model(self):
        # Wear increment should be positive for high temperatures and running hours
        loss = DegradationModel.calculate_wear_increment(
            T30=1600.0,
            vibration=1410.0,
            Nc=9100.0,
            Ps30=47.0,
            delta_seconds=10.0,
            wear_rate_multiplier=5.0
        )
        self.assertGreater(loss, 0.0)
        
        # Less stress should cause smaller wear increment
        loss_high_stress = DegradationModel.calculate_wear_increment(
            T30=1700.0,
            vibration=1500.0,
            Nc=9500.0,
            Ps30=47.0,
            delta_seconds=10.0,
            wear_rate_multiplier=5.0
        )
        self.assertGreater(loss_high_stress, loss)
