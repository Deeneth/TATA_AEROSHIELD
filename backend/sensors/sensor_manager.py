from config import SENSOR_BOUNDS

class SensorManager:
    def __init__(self, window_size: int = 5):
        """
        Manages raw sensor collection, validation against physical boundaries,
        outlier mitigation, and data smoothing.
        """
        self.window_size = window_size
        self.history = {key: [] for key in SENSOR_BOUNDS.keys()}
        self.last_valid = {key: SENSOR_BOUNDS[key]["default"] for key in SENSOR_BOUNDS.keys()}

    def validate_and_smooth(self, raw_readings: dict) -> dict:
        """
        Takes raw readings, validates ranges, substitutes outliers with previous valid values,
        and returns a smoothed (moving average) output.
        """
        validated_readings = {}

        for key, value in raw_readings.items():
            if key not in SENSOR_BOUNDS:
                # Bypass validation for unconfigured keys
                validated_readings[key] = value
                continue

            bounds = SENSOR_BOUNDS[key]
            
            # Check range boundaries (Phase 2 validation)
            if bounds["min"] <= value <= bounds["max"]:
                # Valid sensor reading
                valid_value = value
                self.last_valid[key] = value
            else:
                # Outlier / Impossible value detected! Fall back to last known good reading
                valid_value = self.last_valid[key]

            # Update historical buffer for moving average smoothing
            self.history[key].append(valid_value)
            if len(self.history[key]) > self.window_size:
                self.history[key].pop(0)

            # Calculate smoothed value (moving average)
            smoothed_value = sum(self.history[key]) / len(self.history[key])
            validated_readings[key] = smoothed_value

        return validated_readings

    def reset(self):
        self.history = {key: [] for key in SENSOR_BOUNDS.keys()}
        self.last_valid = {key: SENSOR_BOUNDS[key]["default"] for key in SENSOR_BOUNDS.keys()}
