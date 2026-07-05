import unittest
from sensors.sensor_manager import SensorManager

class TestSensorManager(unittest.TestCase):
    def test_validation_and_outlier_filtering(self):
        mgr = SensorManager(window_size=3)

        # 1. Normal values should pass through
        raw_1 = {"Nc": 9050.0, "T30": 1590.0, "P30": 550.0}
        smooth_1 = mgr.validate_and_smooth(raw_1)
        self.assertAlmostEqual(smooth_1["Nc"], 9050.0)

        # 2. Impossible Nc value (e.g. 999999.0) should be blocked and replaced by previous valid value
        raw_2 = {"Nc": 999999.0, "T30": 1590.0, "P30": 550.0}
        smooth_2 = mgr.validate_and_smooth(raw_2)
        self.assertLess(smooth_2["Nc"], 9500.0)

        # 3. Test smoothing buffer operation
        raw_3 = {"Nc": 9150.0, "T30": 1590.0, "P30": 550.0}
        smooth_3 = mgr.validate_and_smooth(raw_3)
        # History contains [9050.0, 9050.0, 9150.0]. Moving average = 9083.33
        self.assertAlmostEqual(smooth_3["Nc"], 9083.333333333334)
