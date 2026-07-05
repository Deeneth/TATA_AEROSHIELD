"""Rule-based condition monitoring logic for anomaly detection."""

from datetime import datetime

from config import HEALTH_THRESHOLD


class ConditionEvaluator:

    def get_risk_level(self, health_score: float) -> str:
        if health_score >= 85:
            return "Low"
        elif health_score >= 70:
            return "Medium"
        elif health_score >= 50:
            return "High"
        return "Critical"

    def evaluate(self, health_score: float, risk_level: str,
                 anomaly_flags: list, rul_pred: float) -> bool:
        return (
            health_score < HEALTH_THRESHOLD
            or risk_level in ("High", "Critical")
            or len(anomaly_flags) > 0
            or rul_pred < 30
        )

    def build_anomaly_flags(self, sensor_errors: dict, threshold: float) -> list:
        return [sensor for sensor, error in sensor_errors.items() if error > threshold]

    def log_condition(self, engine_id, cycle, health_score, rul_pred,
                      risk_level, anomaly_flags, condition_result) -> dict:
        return {
            "timestamp": datetime.now().isoformat(),
            "engine_id": engine_id,
            "cycle": cycle,
            "health_score": health_score,
            "rul_pred": rul_pred,
            "risk_level": risk_level,
            "anomaly_flags": anomaly_flags,
            "activate_digital_twin": condition_result,
        }
