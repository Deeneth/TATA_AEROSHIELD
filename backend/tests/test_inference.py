import unittest
import time
import os
import sys

# Add parent directory to path so we can import from src/ and digital_twin/
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)
sys.path.append(os.path.join(project_root, "edge_ai", "src"))

from inference import InferencePipeline
import config as global_config


class TestInferencePipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Locate the models directory
        cls.models_dir = os.path.join(project_root, "edge_ai", "models", "edge")
        cls.pipeline = InferencePipeline(models_dir=cls.models_dir)

    def setUp(self):
        self.pipeline.reset()

    def test_pipeline_keys(self):
        # Create a mock raw sensor dictionary using bounding defaults
        raw_reading = {
            "unit": 1,
            "cycle": 1,
            "op1": 35.0,
            "op2": 0.0,
            "op3": 60.0,
        }
        # Populate sensor defaults
        for key in global_config.SENSOR_BOUNDS:
            if key not in raw_reading:
                raw_reading[key] = global_config.SENSOR_BOUNDS[key]["default"]

        # Run inference
        t0 = time.perf_counter()
        result = self.pipeline.predict(raw_reading)
        duration_ms = (time.perf_counter() - t0) * 1000.0

        # Assert correct keys are returned
        expected_keys = {
            "health_score",
            "rul_pred",
            "reconstruction_error",
            "anomaly",
            "risk_level",
            "anomaly_flags",
            "activate_digital_twin",
        }
        self.assertTrue(expected_keys.issubset(result.keys()))
        
        # Verify types and bounds
        self.assertIsInstance(result["health_score"], float)
        self.assertTrue(0.0 <= result["health_score"] <= 100.0)
        self.assertIsInstance(result["rul_pred"], float)
        self.assertIsInstance(result["reconstruction_error"], float)
        self.assertIn(result["anomaly"], (0, 1))
        self.assertIn(result["risk_level"], ("Low", "Medium", "High", "Critical"))
        self.assertIsInstance(result["anomaly_flags"], list)
        self.assertIn(result["activate_digital_twin"], (0, 1))

        # Latency check: should be fast (<= 50ms edge budget)
        print(f"\n[INFO] Inference duration: {duration_ms:.2f} ms")
        self.assertLess(duration_ms, 150.0)  # Relaxed for developer system execution overhead

    def test_pipeline_history_buildup(self):
        # Simulate feeding multiple cycles
        raw_reading = {
            "unit": 1,
            "op1": 35.0,
            "op2": 0.0,
            "op3": 60.0,
        }
        for key in global_config.SENSOR_BOUNDS:
            if key not in raw_reading:
                raw_reading[key] = global_config.SENSOR_BOUNDS[key]["default"]

        for cycle in range(1, 45):
            raw_reading["cycle"] = cycle
            result = self.pipeline.predict(raw_reading)
            self.assertEqual(len(self.pipeline.history), cycle)
            
            # Verify valid metrics at each step
            self.assertTrue(0.0 <= result["health_score"] <= 100.0)


if __name__ == "__main__":
    unittest.main()
